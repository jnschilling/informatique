"""
Dessine les briques Scratch de l'activité « Le guide du Cap Sizun » (et de son
Kahoot) en SVG, pour les montrer dans les pages du site sans capture d'écran.

Chaque brique est redessinée ici à la manière de Scratch 3 (formes et couleurs
par catégorie). La couleur n'est jamais le seul repère : la page de référence
écrit aussi le nom de la catégorie, et la forme distingue les briques
(chapeau = événement, hexagone = condition, ovale = valeur).

Sorties : site/static/img/scratch/<nom>.svg
Usage:
    poetry run python generer_briques_scratch.py
"""

import os
from xml.sax.saxutils import escape

from PIL import ImageFont

DOSSIER = "site/static/img/scratch"
POLICE_MESURE = "/System/Library/Fonts/Supplemental/Arial.ttf"  # pour mesurer le texte seulement
TAILLE_TEXTE = 12
POLICE_SVG = "Helvetica Neue, Helvetica, Arial, sans-serif"  # polices du système : aucune requête externe
ECHELLE = 1.5  # taille d'affichage par défaut

# Couleurs Scratch 3 : (remplissage, contour, menu déroulant)
CATEGORIES = {
    "mouvement": ("#4C97FF", "#3373CC", "#4280D7"),
    "apparence": ("#9966FF", "#774DCB", "#855CD6"),
    "evenements": ("#FFBF00", "#CC9900", "#E6AC00"),
    "controle": ("#FFAB19", "#CF8B17", "#EC9C13"),
    "capteurs": ("#5CB1D6", "#2E8EB8", "#47A8D1"),
    "variables": ("#FF8C1A", "#DB6E00", "#FF8000"),
    "operateurs": ("#59C059", "#389438", "#46B946"),
}

# Une brique : (nom de fichier, catégorie, chapeau ?, morceaux)
# Morceaux : ("t", texte) · ("n", valeur dans un ovale blanc) · ("d", menu déroulant)
#            ("r", catégorie, texte) valeur ronde colorée, comme une variable
#            ("b", catégorie, [morceaux]) condition hexagonale · ("drapeau",)
BRIQUES = [
    ("quand-drapeau", "evenements", True, [("t", "quand"), ("drapeau",), ("t", "est cliqué")]),
    ("quand-touche", "evenements", True, [("t", "quand la touche"), ("d", "flèche haut"), ("t", "est pressée")]),
    ("aller-a-xy", "mouvement", False, [("t", "aller à x:"), ("n", "-180"), ("t", "y:"), ("n", "0")]),
    ("ajouter-a-x", "mouvement", False, [("t", "ajouter"), ("n", "10"), ("t", "à x")]),
    ("ajouter-a-y", "mouvement", False, [("t", "ajouter"), ("n", "10"), ("t", "à y")]),
    ("mettre-taille", "apparence", False, [("t", "mettre la taille à"), ("n", "40"), ("t", "% de la taille initiale")]),
    ("dire-pendant", "apparence", False, [("t", "dire"), ("n", "Ici, c'est Audierne !"), ("t", "pendant"), ("n", "3"), ("t", "secondes")]),
    ("montrer", "apparence", False, [("t", "montrer")]),
    ("cacher", "apparence", False, [("t", "cacher")]),
    ("attendre-touche", "controle", False, [("t", "attendre jusqu'à ce que"), ("b", "capteurs", [("t", "touche le"), ("d", "Goéland"), ("t", "?")])]),
    ("demander", "capteurs", False, [("t", "demander"), ("n", "Quel est ton lieu préféré ?"), ("t", "et attendre")]),
    ("mettre-variable", "variables", False, [("t", "mettre"), ("d", "lieux visités"), ("t", "à"), ("n", "0")]),
    ("ajouter-variable", "variables", False, [("t", "ajouter"), ("n", "1"), ("t", "à"), ("d", "lieux visités")]),
]

# Les programmes complets de la fiche « Le guide du Cap Sizun » : (nom de fichier, [piles])
DRAPEAU = ("evenements", True, [("t", "quand"), ("drapeau",), ("t", "est cliqué")])


def touche(fleche, axe, pas):
    return [("evenements", True, [("t", "quand la touche"), ("d", fleche), ("t", "est pressée")]),
            ("mouvement", False, [("t", "ajouter"), ("n", pas), ("t", f"à {axe}")])]


PROGRAMMES = [
    ("programme-goeland-depart", [[
        DRAPEAU,
        ("apparence", False, [("t", "mettre la taille à"), ("n", "40"), ("t", "% de la taille initiale")]),
        ("mouvement", False, [("t", "aller à x:"), ("n", "-180"), ("t", "y:"), ("n", "0")]),
    ]]),
    ("programme-fleches", [
        touche("flèche haut", "y", "10"), touche("flèche bas", "y", "-10"),
        touche("flèche droite", "x", "10"), touche("flèche gauche", "x", "-10"),
    ]),
    ("programme-pastille", [[
        DRAPEAU,
        ("apparence", False, [("t", "montrer")]),
        ("controle", False, [("t", "attendre jusqu'à ce que"), ("b", "capteurs", [("t", "touche le"), ("d", "Goéland"), ("t", "?")])]),
        ("apparence", False, [("t", "dire"), ("n", "Ici, c'est Audierne, un port de pêche."), ("t", "pendant"), ("n", "3"), ("t", "secondes")]),
        ("apparence", False, [("t", "cacher")]),
    ]]),
    ("programme-bravo", [[
        ("controle", False, [("t", "attendre jusqu'à ce que"), ("b", "operateurs", [("r", "variables", "lieux visités"), ("t", "="), ("n", "6")])]),
        ("apparence", False, [("t", "dire"), ("n", "Bravo, tu connais le Cap Sizun !"), ("t", "pendant"), ("n", "3"), ("t", "secondes")]),
    ]]),
]

H_BLOC, H_CHAMP, H_CHAMP_INTERNE, ESPACE, MARGE = 48, 32, 24, 8, 8
H_CHAPEAU = 20
_police = ImageFont.truetype(POLICE_MESURE, TAILLE_TEXTE)


def largeur_texte(t):
    return _police.getlength(t) * 1.06  # Helvetica Neue s'affiche un peu plus large qu'Arial


def mesurer(m, interne=False):
    """Largeur d'un morceau."""
    h = H_CHAMP_INTERNE if interne else H_CHAMP
    if m[0] == "t":
        return largeur_texte(m[1])
    if m[0] == "n":
        return max(h + 8, largeur_texte(m[1]) + 22)
    if m[0] == "d":
        return largeur_texte(m[1]) + 42
    if m[0] == "drapeau":
        return 24
    if m[0] == "r":
        return max(h, largeur_texte(m[2]) + 24)
    if m[0] == "b":
        return sum(mesurer(x, True) for x in m[2]) + ESPACE * (len(m[2]) - 1) + 2 * h / 2 + 4
    raise ValueError(m)


def dessiner_morceaux(morceaux, x, cy, couleurs, interne=False):
    """SVG des morceaux, alignés sur la ligne médiane cy."""
    fond, contour, menu = couleurs
    h = H_CHAMP_INTERNE if interne else H_CHAMP
    out = []
    for m in morceaux:
        w = mesurer(m, interne)
        if m[0] == "t":
            out.append(f'<text x="{x:.1f}" y="{cy:.1f}" class="t">{escape(m[1])}</text>')
        elif m[0] == "n":
            out.append(f'<rect x="{x:.1f}" y="{cy - h / 2:.1f}" width="{w:.1f}" height="{h}" rx="{h / 2}" fill="#FFFFFF" stroke="{contour}"/>')
            out.append(f'<text x="{x + w / 2:.1f}" y="{cy:.1f}" class="v" text-anchor="middle">{escape(m[1])}</text>')
        elif m[0] == "d":
            out.append(f'<rect x="{x:.1f}" y="{cy - h / 2:.1f}" width="{w:.1f}" height="{h}" rx="{h / 2}" fill="{menu}" stroke="{contour}"/>')
            out.append(f'<text x="{x + 12:.1f}" y="{cy:.1f}" class="t">{escape(m[1])}</text>')
            fx = x + w - 20
            out.append(f'<path d="M{fx:.1f},{cy - 2:.1f} l4,4 l4,-4" fill="none" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>')
        elif m[0] == "drapeau":
            out.append(f'<g transform="translate({x:.1f},{cy - 12:.1f})"><path d="M5,3 v19" stroke="#45993D" stroke-width="2.5" stroke-linecap="round"/>'
                       f'<path d="M5,4 c4,-3 8,3 13,0 v10 c-5,3 -9,-3 -13,0 z" fill="#4CBF56" stroke="#45993D" stroke-width="1.5" stroke-linejoin="round"/></g>')
        elif m[0] == "r":
            c2 = CATEGORIES[m[1]]
            out.append(f'<rect x="{x:.1f}" y="{cy - h / 2:.1f}" width="{w:.1f}" height="{h}" rx="{h / 2}" fill="{c2[0]}" stroke="{c2[1]}"/>')
            out.append(f'<text x="{x + w / 2:.1f}" y="{cy:.1f}" class="t" text-anchor="middle">{escape(m[2])}</text>')
        elif m[0] == "b":
            c2 = CATEGORIES[m[1]]
            hb = h
            p = hb / 2
            out.append(f'<path d="M{x:.1f},{cy:.1f} l{p},{-p} h{w - 2 * p:.1f} l{p},{p} l{-p},{p} h{-(w - 2 * p):.1f} z" fill="{c2[0]}" stroke="{c2[1]}"/>')
            out += dessiner_morceaux(m[2], x + p + 2, cy, c2, interne=True)
        x += w + ESPACE
    return out


def chemin_bloc(w, chapeau):
    """Contour d'une brique empilable (encoche en haut, tenon en bas), ou d'un chapeau."""
    y0 = H_CHAPEAU if chapeau else 0
    yb = y0 + H_BLOC
    if chapeau:
        haut = f"M0,{y0} c25,-22 71,-22 96,0 H{w - 4} a4,4 0 0 1 4,4"
    else:
        haut = (f"M0,4 a4,4 0 0 1 4,-4 H16 c2,0 3,1 4,2 l4,4 c1,1 2,2 4,2 h12 "
                f"c2,0 3,-1 4,-2 l4,-4 c1,-1 2,-2 4,-2 H{w - 4} a4,4 0 0 1 4,4")
    bas = (f"V{yb - 4} a4,4 0 0 1 -4,4 H48 c-2,0 -3,1 -4,2 l-4,4 c-1,1 -2,2 -4,2 h-12 "
           f"c-2,0 -3,-1 -4,-2 l-4,-4 c-1,-1 -2,-2 -4,-2 H4 a4,4 0 0 1 -4,-4 Z")
    return haut + " " + bas


def largeur_brique(chapeau, morceaux):
    contenu_l = sum(mesurer(m) for m in morceaux) + ESPACE * (len(morceaux) - 1)
    return max(96 + 8 if chapeau else 84, MARGE + contenu_l + MARGE + 8)


def svg_planche(scripts, titre):
    """Un ou plusieurs programmes, chacun une pile de briques (catégorie, chapeau ?, morceaux),
    posés les uns sous les autres. Une brique seule est une planche d'un programme d'une brique."""
    elements, y, l_max = [], 0, 0
    for i, pile in enumerate(scripts):
        if i:
            y += 28  # espace entre deux programmes
        couches = []
        for cat, chapeau, morceaux in pile:
            couleurs = CATEGORIES[cat]
            w = largeur_brique(chapeau, morceaux)
            y0 = H_CHAPEAU if chapeau else 0
            corps = dessiner_morceaux(morceaux, MARGE + 4, y0 + H_BLOC / 2, couleurs)
            couches.append(f'<g transform="translate(0,{y:.1f})"><path d="{chemin_bloc(w, chapeau)}" fill="{couleurs[0]}" stroke="{couleurs[1]}"/>'
                           + "".join(corps) + "</g>")
            y += y0 + H_BLOC
            l_max = max(l_max, w)
        elements += reversed(couches)  # la brique du haut se dessine en dernier : son tenon recouvre l'encoche
    y += 8  # le tenon de la dernière brique
    lw, lh = l_max + 2, y + 2
    corps = "\n  ".join(elements)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{lw * ECHELLE:.0f}" height="{lh * ECHELLE:.0f}" viewBox="-1 -1 {lw:.1f} {lh:.1f}" role="img" aria-label="{escape(titre, {'"': '&quot;'})}">
  <title>{escape(titre)}</title>
  <style>
    text {{ font-family: {POLICE_SVG}; font-size: {TAILLE_TEXTE}px; font-weight: 500; dominant-baseline: central; }}
    .t {{ fill: #FFFFFF; }}
    .v {{ fill: #575E75; }}
  </style>
  {corps}
</svg>
"""


def texte_brut(morceaux):
    parts = []
    for m in morceaux:
        if m[0] in ("t", "n", "d"):
            parts.append(m[1])
        elif m[0] == "drapeau":
            parts.append("le drapeau vert")
        elif m[0] == "r":
            parts.append(m[2])
        elif m[0] == "b":
            parts.append(texte_brut(m[2]))
    return " ".join(parts)


def main():
    os.makedirs(DOSSIER, exist_ok=True)
    for nom, cat, chapeau, morceaux in BRIQUES:
        titre = f"Brique Scratch ({cat}) : {texte_brut(morceaux)}"
        ecrire(nom, svg_planche([[(cat, chapeau, morceaux)]], titre))
    for nom, piles in PROGRAMMES:
        titre = "Programme Scratch : " + " / ".join(", ".join(texte_brut(m) for _, _, m in pile) for pile in piles)
        ecrire(nom, svg_planche(piles, titre))
    print(f"  {len(BRIQUES)} briques et {len(PROGRAMMES)} programmes dans {DOSSIER}/")


def ecrire(nom, svg):
    with open(os.path.join(DOSSIER, f"{nom}.svg"), "w", encoding="utf-8") as f:
        f.write(svg)


if __name__ == "__main__":
    main()
