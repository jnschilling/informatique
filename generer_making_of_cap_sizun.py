"""
« Le making-of » : une vidéo qui construit pas à pas le programme Scratch du
guide du Cap Sizun — les briques glissent et s'emboîtent à gauche, la scène
Scratch réagit à droite (la carte, le goéland, la pastille qui parle).

La voix est celle de l'enseignant, pas une voix de synthèse : la licence de
macOS (section F « Voices ») réserve ses voix à un usage personnel et exclut
toute diffusion, même non lucrative. Le texte de chaque scène s'affiche en
sous-titre : il sert aussi de prompteur pendant l'enregistrement.

Deux temps :
  1. poetry run python generer_making_of_cap_sizun.py
       → project/making-of/brouillon-sans-voix.mp4 (sous-titres, sans son)
       → project/making-of/texte-a-lire.md et project/making-of/scenes.txt
  2. enregistrer la voix, une prise par scène :
       bash enregistrer_voix_making_of.sh   (crée project/making-of/voix/scene01.wav …)
     puis relancer : poetry run python generer_making_of_cap_sizun.py --voix
       → site/static/video/cap-sizun-making-of.mp4 (chaque scène s'allonge à la voix)

Les briques viennent de generer_briques_scratch.py (le même dessin que les
pages du site) et le goéland de generer_sprite_goeland.py : ce script les
importe plutôt que de les redessiner.
Demande ffmpeg et rsvg-convert (brew install ffmpeg librsvg).
"""

import io
import os
import shutil
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

import generer_briques_scratch as B
import generer_sprite_goeland as G

DOSSIER = "project/making-of"
DOSSIER_VOIX = os.path.join(DOSSIER, "voix")
BROUILLON = os.path.join(DOSSIER, "brouillon-sans-voix.mp4")
FINALE = "site/static/video/cap-sizun-making-of.mp4"
CARTE = "site/static/img/cap-sizun/carte-cap-sizun.svg"
L, H, IPS = 1280, 720, 25
POLICE, POLICE_GRAS = "/System/Library/Fonts/Supplemental/Arial.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf"

# La scène Scratch (480 x 360) posée à droite ; l'espace de travail à gauche
SCENE_X, SCENE_Y = 770, 92
TRAVAIL_X, TRAVAIL_Y = 36, 110
# Les points de la carte muette, en coordonnées de la scène (voir project/carte-cap-sizun-corrige.txt)
POINTS = {"Audierne": (430, 221), "Pointe du Raz": (175, 188), "Baie des Trépassés": (211, 182),
          "Phare de la Vieille": (156, 187), "Île de Sein": (37, 195), "Pointe du Van": (209, 141)}

FOND_TRAVAIL, GRILLE, BANDEAU, TEXTE_SOMBRE = (249, 249, 249), (221, 226, 234), (13, 27, 58), (40, 45, 60)

# ---------- Les briques des scènes (mêmes définitions que la fiche) ----------
D = B.DRAPEAU
TAILLE = ("apparence", False, [("t", "mettre la taille à"), ("n", "40"), ("t", "% de la taille initiale")])
ALLER = ("mouvement", False, [("t", "aller à x:"), ("n", "-180"), ("t", "y:"), ("n", "0")])
MONTRER = ("apparence", False, [("t", "montrer")])
ATTENDRE = ("controle", False, [("t", "attendre jusqu'à ce que"), ("b", "capteurs", [("t", "touche le"), ("d", "Goéland"), ("t", "?")])])
DIRE = ("apparence", False, [("t", "dire"), ("n", "Ici, c'est Audierne, un port de pêche."), ("t", "pendant"), ("n", "3"), ("t", "secondes")])
CACHER = ("apparence", False, [("t", "cacher")])
FLECHES = [B.touche("flèche haut", "y", "10"), B.touche("flèche bas", "y", "-10"),
           B.touche("flèche droite", "x", "10"), B.touche("flèche gauche", "x", "-10")]
PASTILLE = [D, MONTRER, ATTENDRE, DIRE, CACHER]

# ---------- Le scénario ----------
# Chaque scène : titre, texte dit (et sous-titré), espace de travail, scène Scratch.
# travail : liste de piles (briques, (x, y), échelle, [instant d'arrivée de chaque brique 0..1], (montrée de, à) facultatif)
SCENES = [
    dict(titre="Le guide du Cap Sizun", texte="Bonjour ! Aujourd'hui, on construit ensemble le programme du guide du Cap Sizun. Regarde bien comment les briques s'emboîtent.",
         travail=[], scene="intro"),
    dict(titre="Le décor", texte="D'abord, le décor : on importe la carte muette du Cap Sizun comme arrière-plan. Six points rouges, six lieux mystère.",
         travail=[], scene="decor"),
    dict(titre="Le lutin", texte="Ensuite, on ajoute le goéland. C'est notre lutin : c'est lui qu'on va programmer.",
         travail=[], scene="lutin"),
    dict(titre="Le départ du goéland", texte="On commence par un chapeau : quand le drapeau vert est cliqué. C'est lui qui démarre le programme.",
         travail=[([D], (0, 0), 1.5, [0.15])], scene="lutin"),
    dict(titre="Le départ du goéland", texte="On emboîte : mettre la taille à 40 %. Le goéland rapetisse, juste à la bonne taille pour la carte.",
         travail=[([D, TAILLE], (0, 0), 1.5, [-1, 0.1])], scene="taille"),
    dict(titre="Le départ du goéland", texte="Puis : aller à x moins 180, y zéro. Le goéland se place à gauche, prêt à partir.",
         travail=[([D, TAILLE, ALLER], (0, 0), 1.5, [-1, -1, 0.1])], scene="aller"),
    dict(titre="Les flèches", texte="Maintenant, faisons-le voler ! Quand la touche flèche haut est pressée : ajouter 10 à y. À chaque appui, le goéland monte.",
         travail=[(FLECHES[0], (0, 0), 1.5, [0.05, 0.2])], scene="haut"),
    dict(titre="Les flèches", texte="On fait pareil pour les trois autres flèches. En bas : moins 10 à y. À droite : 10 à x. À gauche : moins 10 à x.",
         travail=[(FLECHES[1], (0, 0), 1.4, [0.02, 0.08], (0, 0.33)),
                  (FLECHES[2], (0, 0), 1.4, [0.35, 0.41], (0.33, 0.66)),
                  (FLECHES[3], (0, 0), 1.4, [0.68, 0.74], (0.66, 1.01))], scene="fleches"),
    dict(titre="La pastille", texte="Chaque lieu a sa pastille. Son programme : montrer, puis attendre jusqu'à ce que le goéland la touche.",
         travail=[(PASTILLE[:3], (0, 0), 1.05, [0.05, 0.3, 0.55])], scene="pastille"),
    dict(titre="La pastille", texte="Quand le goéland arrive, la pastille dit sa phrase, puis elle se cache : le lieu est visité !",
         travail=[(PASTILLE, (0, 0), 1.05, [-1, -1, -1, 0.05, 0.25])], scene="visite"),
    dict(titre="Dupliquer", texte="Il ne reste plus qu'à dupliquer la pastille pour chaque lieu, et à changer sa phrase.",
         travail=[(PASTILLE, (0, 0), 1.05, [-1, -1, -1, -1, -1])], scene="dupliquer"),
    dict(titre="À toi de jouer !", texte="À toi de jouer : retrouve les six lieux, et fais parler ton goéland !",
         travail=[], scene="fin"),
]

# ---------- Outils de dessin ----------

def svg_en_image(svg_texte, zoom=1.0):
    r = subprocess.run(["rsvg-convert", "-z", str(zoom)], input=svg_texte.encode("utf-8"), capture_output=True, check=True)
    return Image.open(io.BytesIO(r.stdout)).convert("RGBA")


_cache = {}


def image_pile(briques, echelle):
    cle = (repr(briques), echelle)
    if cle not in _cache:
        im = svg_en_image(B.svg_planche([briques], "pile"))  # dessinée à l'échelle 1,5 des pages
        if echelle != 1.0:
            im = im.resize((round(im.width * echelle), round(im.height * echelle)), Image.Resampling.LANCZOS)
        _cache[cle] = im
    return _cache[cle]


def decalage(briques, k, echelle):
    """Hauteur, en pixels, entre le haut de la pile et le haut de la brique k."""
    y = sum((B.H_CHAPEAU if ch else 0) + B.H_BLOC for _, ch, _ in briques[:k])
    if briques[k][1]:
        y += 0  # un chapeau commence en haut de sa propre image
    return y * B.ECHELLE * echelle


def adoucir(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


F = {k: ImageFont.truetype(POLICE_GRAS, k) for k in (26, 30, 34, 60)} | {"texte": ImageFont.truetype(POLICE, 30), "petit": ImageFont.truetype(POLICE, 18)}


def couper(texte, police, largeur, d):
    lignes, ligne = [], ""
    for mot in texte.split():
        essai = (ligne + " " + mot).strip()
        if d.textlength(essai, font=police) <= largeur:
            ligne = essai
        else:
            lignes.append(ligne); ligne = mot
    return lignes + [ligne]


# ---------- La scène Scratch ----------
CARTE_IMG = None
GOELAND = {}


def preparer():
    global CARTE_IMG
    with open(CARTE, encoding="utf-8") as f:
        CARTE_IMG = svg_en_image(f.read())
    for nom, _, contenu in G.COSTUMES:
        GOELAND[nom] = svg_en_image(G.svg(contenu, nom), zoom=2.0)  # haute définition, réduite à la volée


def vers_scene(x, y):
    return SCENE_X + 240 + x, SCENE_Y + 180 - y


def dessiner_goeland(img, x, y, taille, costume):
    g = GOELAND[costume]
    w = max(1, round(G.LARGEUR * taille)); h = max(1, round(G.HAUTEUR * taille))
    g = g.resize((w, h), Image.Resampling.LANCZOS)
    cx, cy = vers_scene(x, y)
    img.alpha_composite(g, (round(cx - G.CENTRE[0] * taille), round(cy - G.CENTRE[1] * taille)))


def pastille(d, px, py, r=9):
    x, y = SCENE_X + px, SCENE_Y + py
    d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 213, 0), outline=(120, 90, 0), width=2)


def bulle(img, texte, px, py):
    d = ImageDraw.Draw(img)
    f = F["petit"]
    l = d.textlength(texte, font=f)
    x1, y1 = SCENE_X + px - l - 40, SCENE_Y + py - 70
    x1 = max(SCENE_X + 4, x1)
    d.rounded_rectangle((x1, y1, x1 + l + 24, y1 + 38), 14, fill="white", outline=(160, 160, 170), width=2)
    d.polygon([(x1 + l, y1 + 36), (SCENE_X + px - 6, SCENE_Y + py - 12), (x1 + l - 18, y1 + 36)], fill="white", outline=(160, 160, 170))
    d.line((x1 + l - 16, y1 + 37, x1 + l - 2, y1 + 37), fill="white", width=3)
    d.text((x1 + 12, y1 + 9), texte, font=f, fill=TEXTE_SOMBRE)


def touche(img, fleche, actif):
    d = ImageDraw.Draw(img)
    x, y = SCENE_X, SCENE_Y + 372
    d.rounded_rectangle((x, y, x + 54, y + 44), 8, fill=(255, 191, 0) if actif else (230, 230, 235), outline=(90, 90, 100), width=2)
    d.text((x + 27, y + 22), fleche, font=F[30], fill=TEXTE_SOMBRE, anchor="mm")


def costume_vol(t):
    return "ailes hautes" if int(t * 5) % 2 == 0 else "ailes basses"


def scene_scratch(img, nom, p, t):
    """La scène Scratch selon le moment p (0..1) de la scène."""
    d = ImageDraw.Draw(img)
    d.rectangle((SCENE_X - 3, SCENE_Y - 3, SCENE_X + 483, SCENE_Y + 363), outline=(190, 195, 205), width=3)
    d.rectangle((SCENE_X, SCENE_Y, SCENE_X + 480, SCENE_Y + 360), fill="white")
    carte = nom not in ("intro",)
    if carte:
        a = adoucir(p * 2) if nom == "decor" else 1.0
        c = CARTE_IMG.copy(); c.putalpha(c.getchannel("A").point(lambda v: int(v * a)))
        img.alpha_composite(c, (SCENE_X, SCENE_Y))
    if nom == "intro":
        dessiner_goeland(img, 0, 0, 1.0, costume_vol(t))
    elif nom == "lutin":
        dessiner_goeland(img, 0, 0, 1.0, "ailes hautes")
    elif nom == "taille":
        k = adoucir((p - 0.3) / 0.4)
        dessiner_goeland(img, 0, 0, 1.0 - 0.6 * k, "ailes hautes")
    elif nom == "aller":
        k = adoucir((p - 0.3) / 0.4)
        dessiner_goeland(img, -180 * k, 0, 0.4, "ailes hautes")
    elif nom == "haut":
        n = 0
        for i in range(6):
            if p > 0.45 + i * 0.08:
                n = i + 1
        appui = any(0.45 + i * 0.08 < p < 0.45 + i * 0.08 + 0.03 for i in range(6))
        dessiner_goeland(img, -180, 10 * n, 0.4, costume_vol(t) if 0.45 < p < 0.95 else "ailes hautes")
        touche(img, "↑", appui)
    elif nom == "fleches":
        # bas (6 appuis), droite (8), gauche (8), chaque série après l'arrivée de sa pile
        x, y, actif, fleche = -180, 60, False, "↑"
        for debut, dx, dy, nb, f in ((0.15, 0, -10, 6, "↓"), (0.48, 10, 0, 8, "→"), (0.8, -10, 0, 8, "←")):
            for i in range(nb):
                ti = debut + i * 0.022
                if p > ti:
                    x += dx; y += dy; fleche = f
                    if p < ti + 0.012:
                        actif = True
        dessiner_goeland(img, x, y, 0.4, costume_vol(t))
        touche(img, fleche, actif)
    elif nom in ("pastille", "visite", "dupliquer", "fin"):
        ax, ay = POINTS["Audierne"]
        visible = nom == "pastille" and p > 0.12 or nom == "visite" and p < 0.92
        if visible:
            pastille(d, ax, ay)
        if nom == "dupliquer" or nom == "fin":
            autres = [v for k, v in POINTS.items() if k != "Audierne"]
            for i, (px, py) in enumerate(autres):
                if nom == "fin" or p > 0.2 + i * 0.12:
                    pastille(d, px, py)
        depart = (-120, 0); arrivee = (ax - 240, 180 - ay)
        if nom == "visite":
            k = adoucir((p - 0.3) / 0.35)
            x = depart[0] + (arrivee[0] - depart[0]) * k; y = depart[1] + (arrivee[1] - depart[1]) * k
            dessiner_goeland(img, x, y, 0.4, costume_vol(t) if 0.3 < p < 0.65 else "ailes hautes")
            if 0.65 < p < 0.92:
                bulle(img, "Ici, c'est Audierne, un port de pêche.", ax, ay)
        elif nom == "pastille":
            dessiner_goeland(img, *depart, 0.4, "ailes hautes")
        else:
            dessiner_goeland(img, *arrivee, 0.4, costume_vol(t) if nom == "fin" else "ailes hautes")
    else:
        dessiner_goeland(img, -180, 0, 0.4, "ailes hautes")


# ---------- L'espace de travail ----------

def espace_travail(img, travail, p, scene):
    d = ImageDraw.Draw(img)
    for gx in range(0, 740, 24):
        for gy in range(80, 560, 24):
            d.point((gx, gy), fill=GRILLE)
    if scene["scene"] == "intro":
        d.text((370, 230), "Le guide", font=F[60], fill=TEXTE_SOMBRE, anchor="mm")
        d.text((370, 300), "du Cap Sizun", font=F[60], fill=TEXTE_SOMBRE, anchor="mm")
        d.text((370, 380), "le programme, brique par brique", font=F[30], fill=(90, 95, 110), anchor="mm")
        return
    if scene["scene"] in ("decor", "lutin") and not travail:
        d.text((370, 300), "Arrière-plan" if scene["scene"] == "decor" else "Lutin : Goéland", font=F[34], fill=(90, 95, 110), anchor="mm")
        return
    if scene["scene"] == "fin":
        d.text((370, 300), "À toi de jouer !", font=F[60], fill=TEXTE_SOMBRE, anchor="mm")
        return
    for pile in travail:
        briques, (ox, oy), ech, arrivees = pile[:4]
        if len(pile) > 4 and not (pile[4][0] <= p < pile[4][1]):
            continue  # une pile qui n'est montrée que pendant une partie de la scène
        x0, y0 = TRAVAIL_X + ox, TRAVAIL_Y + oy
        posees = [i for i, a in enumerate(arrivees) if a < 0 or p >= a + 0.12]
        if posees:
            n = max(posees) + 1
            img.alpha_composite(image_pile(briques[:n], ech), (x0, y0))
        for i, a in enumerate(arrivees):
            if a >= 0 and a <= p < a + 0.12:
                k = adoucir((p - a) / 0.12)
                seule = image_pile([briques[i]], ech)
                x = round(-seule.width + (x0 + seule.width) * k)
                img.alpha_composite(seule, (x, round(y0 + decalage(briques, i, ech))))
    if scene["scene"] == "dupliquer":
        d.rounded_rectangle((420, 470, 720, 530), 12, fill=(255, 255, 255), outline=(150, 150, 160), width=2)
        d.text((570, 500), "clic droit → dupliquer", font=F[26], fill=TEXTE_SOMBRE, anchor="mm")


# ---------- Une image ----------

def image(scene, p, t, n_scene):
    img = Image.new("RGBA", (L, H), FOND_TRAVAIL + (255,))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, L, 64), fill=BANDEAU)
    d.text((24, 32), f"{n_scene}/{len(SCENES)} · {scene['titre']}", font=F[30], fill="white", anchor="lm")
    d.text((L - 24, 32), "Scratch · le guide du Cap Sizun", font=F[26], fill=(180, 190, 210), anchor="rm")
    espace_travail(img, scene["travail"], p, scene)
    scene_scratch(img, scene["scene"], p, t)
    # sous-titre / prompteur
    d = ImageDraw.Draw(img)
    lignes = couper(scene["texte"], F["texte"], L - 120, d)
    y = 575 if len(lignes) <= 2 else 560
    d.rectangle((0, 552, L, H), fill=BANDEAU)
    for ligne in lignes:
        d.text((L / 2, y + 22), ligne, font=F["texte"], fill="white", anchor="mm")
        y += 42
    return img.convert("RGB")


# ---------- Durées, voix, assemblage ----------

def duree_lecture(texte):
    return max(5.0, len(texte.split()) / 2.0 + 1.5)  # un débit calme d'enseignant, pour des 9-11 ans


def fichier_voix(i):
    for ext in ("wav", "m4a", "aiff", "mp3"):
        p = os.path.join(DOSSIER_VOIX, f"scene{i:02d}.{ext}")
        if os.path.exists(p):
            return p
    return None


def duree_audio(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def ecrire_textes():
    os.makedirs(DOSSIER, exist_ok=True)
    with open(os.path.join(DOSSIER, "texte-a-lire.md"), "w", encoding="utf-8") as f:
        f.write("# Making-of du Cap Sizun — le texte à lire\n\nUne prise par scène, d'une voix calme. Le fichier de chaque prise : `project/making-of/voix/sceneNN.wav`.\n\n")
        for i, s in enumerate(SCENES, 1):
            f.write(f"**Scène {i:02d} — {s['titre']}**\n\n> {s['texte']}\n\n")
    with open(os.path.join(DOSSIER, "scenes.txt"), "w", encoding="utf-8") as f:
        for i, s in enumerate(SCENES, 1):
            f.write(f"{i:02d}\t{s['titre']}\t{s['texte']}\n")


def main():
    avec_voix = "--voix" in sys.argv
    for outil in ("ffmpeg", "ffprobe", "rsvg-convert"):
        if not shutil.which(outil):
            sys.exit(f"{outil} introuvable (brew install ffmpeg librsvg)")
    ecrire_textes()
    durees, voix = [], []
    for i, s in enumerate(SCENES, 1):
        v = fichier_voix(i) if avec_voix else None
        if avec_voix and not v:
            sys.exit(f"Prise manquante : {DOSSIER_VOIX}/scene{i:02d}.wav — lance enregistrer_voix_making_of.sh")
        durees.append(max(duree_lecture(s["texte"]) if not v else 0, (duree_audio(v) + 0.8) if v else 0))
        voix.append(v)
    print(f"  {len(SCENES)} scènes, {sum(durees):.0f} s")
    preparer()
    sortie = FINALE if avec_voix else BROUILLON
    os.makedirs(os.path.dirname(sortie), exist_ok=True)
    piste = None
    if avec_voix:
        # chaque prise, suivie de silence jusqu'à la fin de sa scène, puis bout à bout
        morceaux = []
        for i, (v, dur) in enumerate(zip(voix, durees), 1):
            m = os.path.join(DOSSIER, f"piste{i:02d}.wav")
            # la prise nettoyée : fin coupée (la touche Entrée qui arrête l'enregistrement), crêtes saturées
            # reconstruites, volume égalisé d'une scène à l'autre, puis calée dans sa scène
            fin = max(0.5, duree_audio(v) - 0.3)
            filtres = f"atrim=end={fin},adeclip,loudnorm=I=-18:TP=-2:LRA=9,aresample=48000,adelay=300|300,apad=whole_dur={dur}"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", v, "-af", filtres,
                            "-t", f"{dur}", "-ar", "48000", "-ac", "1", m], check=True)
            morceaux.append(m)
        liste = os.path.join(DOSSIER, "pistes.txt")
        with open(liste, "w") as f:
            f.writelines(f"file '{os.path.abspath(m)}'\n" for m in morceaux)
        piste = os.path.join(DOSSIER, "voix-complete.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", liste, "-c", "copy", piste], check=True)
    # Deux temps : l'image seule d'abord (encoder l'image venue du tuyau ET la voix en une passe corrompait
    # le fichier), puis la voix ajoutée sans réencoder l'image.
    image_seule = os.path.join(DOSSIER, "image-seule.mp4")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{L}x{H}", "-r", str(IPS), "-i", "-",
           "-c:v", "libx264", "-preset", "slow", "-crf", "24", "-pix_fmt", "yuv420p", "-movflags", "+faststart", image_seule]
    enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t_total = 0.0
    for n, (s, dur) in enumerate(zip(SCENES, durees), 1):
        nb = round(dur * IPS)
        for k in range(nb):
            enc.stdin.write(image(s, k / max(1, nb - 1), t_total + k / IPS, n).tobytes())
        t_total += dur
        print(f"    scène {n:02d} ({dur:.1f} s)")
    enc.stdin.close()
    if enc.wait() != 0:
        sys.exit("ffmpeg a échoué")
    if piste:
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", image_seule, "-i", piste, "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "96k", "-shortest", "-movflags", "+faststart", sortie], check=True)
    else:
        shutil.copyfile(image_seule, sortie)
    erreurs = subprocess.run(["ffmpeg", "-v", "error", "-i", sortie, "-f", "null", "-"], capture_output=True, text=True).stderr
    if erreurs.strip():
        sys.exit(f"La vidéo produite ne se décode pas proprement :\n{erreurs[:500]}")
    print(f"  Créé : {sortie} ({os.path.getsize(sortie) / 1e6:.1f} Mo)")
    print(f"  Texte à lire : {DOSSIER}/texte-a-lire.md")


if __name__ == "__main__":
    main()
