"""
Dessine le goéland de l'activité « Le guide du Cap Sizun » et l'emballe en
lutin Scratch (.sprite3) avec deux costumes : ailes hautes, ailes basses
(pour le défi « battre des ailes »).

Un goéland argenté, l'oiseau de la côte bretonne : corps blanc, ailes grises
aux pointes noires tachées de blanc, bec jaune à la tache rouge. Dessiné ici
en SVG, aucune image empruntée. Il regarde vers la droite (direction 90 dans
Scratch).

Sorties :
  site/static/scratch/goeland.sprite3          le lutin à importer dans Scratch
  site/static/img/scratch/goeland-ailes-hautes.svg, goeland-ailes-basses.svg
Usage:
    poetry run python generer_sprite_goeland.py
"""

import hashlib
import json
import os
import zipfile

SORTIE_LUTIN = "site/static/scratch/goeland.sprite3"
DOSSIER_SVG = "site/static/img/scratch"
LARGEUR, HAUTEUR = 160, 122
CENTRE = (82, 60)  # point de rotation : le milieu du corps

BLANC, CONTOUR, GRIS, GRIS_FONCE, NOIR = "#FFFFFF", "#7C8794", "#A9B6C2", "#8C99A6", "#2B2B2B"
BEC, TACHE_BEC, OEIL = "#F2C230", "#D62828", "#1E1E1E"

CORPS = f"""
  <path d="M42,58 L16,50 L19,60 L15,70 L44,68 Z" fill="{BLANC}" stroke="{CONTOUR}" stroke-width="1.5" stroke-linejoin="round"/>
  <ellipse cx="80" cy="62" rx="42" ry="16" fill="{BLANC}" stroke="{CONTOUR}" stroke-width="1.5"/>
  <circle cx="119" cy="50" r="13" fill="{BLANC}" stroke="{CONTOUR}" stroke-width="1.5"/>
  <path d="M104,58 C110,60 116,60 122,58" fill="none" stroke="{BLANC}" stroke-width="6"/>
  <path d="M130,48 L149,51 C150,53 148,55 145,55 L130,55 Z" fill="{BEC}" stroke="#B58F12" stroke-width="1.2" stroke-linejoin="round"/>
  <circle cx="141" cy="54" r="1.8" fill="{TACHE_BEC}"/>
  <circle cx="123" cy="46" r="2.4" fill="{OEIL}"/>
  <circle cx="123.8" cy="45.2" r="0.8" fill="{BLANC}"/>
"""

def bezier(p, t):
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = p
    u = 1 - t
    return (u**3 * x0 + 3 * u * u * t * x1 + 3 * u * t * t * x2 + t**3 * x3,
            u**3 * y0 + 3 * u * u * t * y1 + 3 * u * t * t * y2 + t**3 * y3)


def zone(avant, arriere, t0, t1, n=24):
    """La surface entre le bord d'attaque et le bord de fuite, de t0 à t1 (1 = la pointe)."""
    aller = [bezier(avant, t0 + (t1 - t0) * k / n) for k in range(n + 1)]
    retour = [bezier(arriere, t1 - (t1 - t0) * k / n) for k in range(n + 1)]
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in aller + retour) + " Z"


def miroir(courbe):
    return [(x, 2 * CENTRE[1] - y) for x, y in courbe]


# Les ailes, ailes hautes : bord d'attaque (devant) et bord de fuite (derrière), de l'épaule à la pointe
AILE_AVANT = [(98, 54), (86, 32), (62, 12), (28, 6)]
AILE_ARRIERE = [(58, 60), (52, 44), (42, 26), (28, 6)]
AUTRE_AVANT = [(106, 52), (104, 36), (98, 20), (86, 10)]
AUTRE_ARRIERE = [(90, 54), (90, 40), (88, 24), (86, 10)]
DEBUT_POINTE = 0.74  # au-delà, la pointe noire


def costume(avant, arriere, autre_avant, autre_arriere):
    pointe = bezier(avant, 0.9)
    tache = bezier(arriere, 0.9)
    tx, ty = (pointe[0] + tache[0]) / 2, (pointe[1] + tache[1]) / 2
    return f"""
  <path d="{zone(autre_avant, autre_arriere, 0, 1)}" fill="{GRIS_FONCE}" stroke="{CONTOUR}" stroke-width="1.2" stroke-linejoin="round"/>
  {CORPS}
  <path d="{zone(avant, arriere, 0, 1)}" fill="{GRIS}" stroke="{CONTOUR}" stroke-width="1.5" stroke-linejoin="round"/>
  <path d="{zone(avant, arriere, DEBUT_POINTE, 1)}" fill="{NOIR}"/>
  <circle cx="{tx:.1f}" cy="{ty:.1f}" r="1.8" fill="{BLANC}"/>
"""


AILES_HAUTES = costume(AILE_AVANT, AILE_ARRIERE, AUTRE_AVANT, AUTRE_ARRIERE)
AILES_BASSES = costume(miroir(AILE_AVANT), miroir(AILE_ARRIERE), miroir(AUTRE_AVANT), miroir(AUTRE_ARRIERE))

COSTUMES = [("ailes hautes", "goeland-ailes-hautes", AILES_HAUTES), ("ailes basses", "goeland-ailes-basses", AILES_BASSES)]


def svg(contenu, titre):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{LARGEUR}" height="{HAUTEUR}" '
            f'viewBox="0 0 {LARGEUR} {HAUTEUR}"><title>{titre}</title>{contenu}</svg>\n')


def main():
    os.makedirs(os.path.dirname(SORTIE_LUTIN), exist_ok=True)
    os.makedirs(DOSSIER_SVG, exist_ok=True)
    costumes, fichiers = [], {}
    for nom, fichier, contenu in COSTUMES:
        data = svg(contenu, f"Goéland argenté, {nom}").encode("utf-8")
        with open(os.path.join(DOSSIER_SVG, f"{fichier}.svg"), "wb") as f:
            f.write(data)
        md5 = hashlib.md5(data).hexdigest()  # Scratch nomme chaque costume par l'empreinte de son contenu
        fichiers[f"{md5}.svg"] = data
        costumes.append({"name": nom, "bitmapResolution": 1, "dataFormat": "svg", "assetId": md5,
                         "md5ext": f"{md5}.svg", "rotationCenterX": CENTRE[0], "rotationCenterY": CENTRE[1]})
    lutin = {
        "isStage": False, "name": "Goéland", "variables": {}, "lists": {}, "broadcasts": {}, "blocks": {},
        "comments": {}, "currentCostume": 0, "costumes": costumes, "sounds": [], "volume": 100,
        "visible": True, "x": 0, "y": 0, "size": 100, "direction": 90, "draggable": False,
        "rotationStyle": "left-right",
    }
    with zipfile.ZipFile(SORTIE_LUTIN, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("sprite.json", json.dumps(lutin, ensure_ascii=False))
        for nom, data in fichiers.items():
            z.writestr(nom, data)
    print(f"  Créé : {SORTIE_LUTIN} ({len(costumes)} costumes)")


if __name__ == "__main__":
    main()
