"""
Génère la carte muette du Cap Sizun pour l'activité Scratch
« Le guide du Cap Sizun » : la côte et 6 points, sans aucun nom.
Les élèves retrouvent eux-mêmes quel lieu se cache derrière chaque point.

Format : SVG 480 x 360, la taille de la scène Scratch, importable
comme arrière-plan (Arrière-plan > Importer).

Données : OpenStreetMap via Overpass, © les contributeurs d'OpenStreetMap,
licence ODbL. Méthode reprise de ocapistaine/scripts/film_geo : la carte
est dessinée ici, aucune tuile n'est chargée chez un tiers.

Usage:
    poetry run python generer_carte_cap_sizun.py              # interroge Overpass
    poetry run python generer_carte_cap_sizun.py extrait.json # relit un extrait déjà téléchargé
"""

import json
import math
import shutil
import subprocess
import sys
import urllib.parse
import urllib.request

SORTIE = "site/static/img/cap-sizun/carte-cap-sizun.svg"
SORTIE_OG = "site/static/img/cap-sizun/og-cap-sizun.png"  # aperçu de partage, jamais affiché dans la page
OG_LARGEUR, OG_HAUTEUR, OG_CENTRE_Y = 1200, 675, 177  # centre vertical du cap, en unités de la carte
SORTIE_CORRIGE = "project/carte-cap-sizun-corrige.txt"  # hors du site : la réponse reste à l'enseignant

# Cadre : Cap Sizun + Île de Sein, en 4:3 comme la scène Scratch
SUD, OUEST, NORD, EST = 47.95, -4.88, 48.139, -4.50
LARGEUR, HAUTEUR = 480, 360
LAT_MILIEU = (SUD + NORD) / 2
# Le cadre doit avoir les proportions de la scène, sinon la carte est étirée
_KM_X = (EST - OUEST) * 111.32 * math.cos(math.radians(LAT_MILIEU))
_KM_Y = (NORD - SUD) * 111.32
assert abs(_KM_X / _KM_Y - LARGEUR / HAUTEUR) < 0.03, f"cadre {_KM_X:.1f} x {_KM_Y:.1f} km : pas en 4:3"

SERVEURS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
]
USER_AGENT = "informatique-ecole/1.0"
BOITE = f"({SUD},{OUEST},{NORD},{EST})"
REQUETE = (
    "[out:json][timeout:120];("
    f'way["natural"="coastline"]{BOITE};'
    f'node["place"~"town|village"]{BOITE};'
    f'nwr["natural"~"cape|bay"]{BOITE};'
    f'nwr["man_made"="lighthouse"]{BOITE};'
    f'nwr["place"="island"]{BOITE};'
    ");out geom;"
)

# Les 6 lieux : (étiquette pour le corrigé, filtre OSM sur les tags)
LIEUX = [
    ("Audierne", lambda t: t.get("place") == "village" and t.get("name") == "Audierne"),
    ("Pointe du Raz", lambda t: t.get("natural") == "cape" and t.get("name") == "Pointe du Raz"),
    ("Baie des Trépassés", lambda t: t.get("natural") == "bay" and t.get("name") == "Baie des Trépassés"),
    ("Phare de la Vieille", lambda t: t.get("man_made") == "lighthouse" and t.get("name") == "Phare de la Vieille"),
    ("Île de Sein", lambda t: t.get("place") == "village" and t.get("name") == "Île-de-Sein"),
    ("Pointe du Van", lambda t: t.get("natural") == "cape" and t.get("name") == "Pointe du Van"),
]

MER, TERRE, COTE, POINT = "#a8d8f0", "#f3e9c6", "#6b8e5a", "#d62828"


def telecharger():
    donnees = urllib.parse.urlencode({"data": REQUETE}).encode()
    for url in SERVEURS:
        req = urllib.request.Request(url, data=donnees, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                return json.load(r)
        except Exception as e:  # serveur occupé : on essaie le suivant
            print(f"  {url} : {e}")
    sys.exit("Overpass ne répond pas — réessaie plus tard.")


def xy(lat, lon):
    """Projection équirectangulaire corrigée (suffisante à cette échelle)."""
    kx = math.cos(math.radians(LAT_MILIEU))
    x = (lon - OUEST) * kx / ((EST - OUEST) * kx) * LARGEUR
    y = (NORD - lat) / (NORD - SUD) * HAUTEUR
    return x, y


def chaines_cote(elements):
    """Assemble les morceaux de côte (chemins OSM) en lignes continues."""
    morceaux = [[(g["lat"], g["lon"]) for g in e["geometry"]]
                for e in elements if e["type"] == "way" and e.get("tags", {}).get("natural") == "coastline"]
    chaines = []
    while morceaux:
        c = morceaux.pop()
        prolonge = True
        while prolonge and c[0] != c[-1]:
            prolonge = False
            for i, m in enumerate(morceaux):
                if m[0] == c[-1]:
                    c += m[1:]; morceaux.pop(i); prolonge = True; break
                if m[-1] == c[0]:
                    c = m[:-1] + c; morceaux.pop(i); prolonge = True; break
        chaines.append(c)
    return chaines


def chemin_svg(chaine):
    """Une côte fermée (île) est remplie telle quelle ; une côte ouverte
    (le continent, qui sort du cadre) est refermée loin à l'est, hors de vue :
    dans OSM la terre est toujours à gauche du sens de la côte."""
    pts = [xy(*p) for p in chaine]
    if chaine[0] != chaine[-1]:
        (xf, yf), (xd, yd) = pts[-1], pts[0]
        loin = LARGEUR * 4
        pts += [(loin, yf), (loin, yd)]
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + " Z"


def centre(e):
    if e["type"] == "node":
        return e["lat"], e["lon"]
    if "center" in e:
        return e["center"]["lat"], e["center"]["lon"]
    pts = e.get("geometry") or [g for m in e.get("members", []) for g in m.get("geometry", [])]
    pts = [p for p in pts if p]
    return sum(p["lat"] for p in pts) / len(pts), sum(p["lon"] for p in pts) / len(pts)


def trouver_lieux(elements):
    trouves = []
    for nom, filtre in LIEUX:
        candidats = [e for e in elements if filtre(e.get("tags", {}))]
        if not candidats:
            sys.exit(f"Lieu introuvable dans OpenStreetMap : {nom} — vérifie le filtre.")
        lat, lon = centre(candidats[0])
        trouves.append((nom, lat, lon, f"{candidats[0]['type']}/{candidats[0]['id']}"))
    return trouves


def generer(osm):
    elements = osm["elements"]
    lieux = trouver_lieux(elements)
    chaines = chaines_cote(elements)
    ouvertes = [c for c in chaines if c[0] != c[-1]]
    if len(ouvertes) > 1:
        print(f"  Attention : {len(ouvertes)} morceaux de côte ouverts (attendu : 1, le continent).")

    terre = "\n    ".join(f'<path d="{chemin_svg(c)}"/>' for c in chaines)
    points = "\n  ".join(
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="{POINT}" stroke="#ffffff" stroke-width="2"/>'
        for x, y in (xy(lat, lon) for _, lat, lon, _ in lieux)
    )
    def dessiner(y0, h, px_l, px_h):
        """La même carte, vue par une fenêtre (y0, h) ; le N et le crédit suivent la fenêtre."""
        return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{px_l}" height="{px_h}" viewBox="0 {y0} {LARGEUR} {h}">
  <rect y="{y0}" width="{LARGEUR}" height="{h}" fill="{MER}"/>
  <g fill="{TERRE}" stroke="{COTE}" stroke-width="1" fill-rule="nonzero">
    {terre}
  </g>
  {points}
  <g font-family="Arial, sans-serif" fill="#1d3557">
    <text x="452" y="{y0 + 30}" font-size="16" font-weight="bold" text-anchor="middle">N</text>
    <path d="M452,{y0 + 36} L446,{y0 + 54} L452,{y0 + 50} L458,{y0 + 54} Z"/>
    <text x="474" y="{y0 + h - 6}" font-size="8" text-anchor="end">© les contributeurs d'OpenStreetMap (ODbL)</text>
  </g>
</svg>
"""

    svg = dessiner(0, HAUTEUR, LARGEUR, HAUTEUR)
    # Aperçu de partage (OpenGraph) : 1200 x 675 comme celui du site, recadré sur le cap
    h_og = LARGEUR * OG_HAUTEUR / OG_LARGEUR
    y_og = max(0, min(HAUTEUR - h_og, OG_CENTRE_Y - h_og / 2))
    svg_og = dessiner(round(y_og, 1), round(h_og, 1), OG_LARGEUR, OG_HAUTEUR)
    rsvg = shutil.which("rsvg-convert")
    if rsvg:
        subprocess.run([rsvg, "-o", SORTIE_OG], input=svg_og.encode(), check=True)
        print(f"  Créé : {SORTIE_OG}")
    else:
        print("  rsvg-convert absent : aperçu de partage non régénéré (brew install librsvg)")
    with open(SORTIE, "w", encoding="utf-8") as f:
        f.write(svg)
    with open(SORTIE_CORRIGE, "w", encoding="utf-8") as f:
        f.write("Corrigé — carte muette du Cap Sizun (source : OpenStreetMap)\n")
        for nom, lat, lon, ref in lieux:
            x, y = xy(lat, lon)
            f.write(f"{nom} : point à x={x:.0f}, y={y:.0f} sur la carte ({lat:.5f}, {lon:.5f}, osm {ref})\n")
    print(f"  Créé : {SORTIE} ({len(chaines)} morceaux de côte, {len(lieux)} points)")
    for nom, lat, lon, ref in lieux:
        print(f"    {nom:22} {lat:.5f} {lon:.5f}  osm {ref}")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        with open(sys.argv[1], encoding="utf-8") as f:
            osm = json.load(f)
    else:
        osm = telecharger()
    generer(osm)
