"""
Génère « Le vol du goéland » : une vidéo qui survole les 6 lieux de la
carte muette du Cap Sizun en vue aérienne, puis montre une photo de chacun.
C'est la correction de l'activité Scratch « Le guide du Cap Sizun ».

Sources (toutes téléchargées une fois, puis servies par le site :
aucune requête externe depuis la page) :
  - Vue aérienne : IGN, BD ORTHO (Géoplateforme, data.geopf.fr), Licence Ouverte 2.0
  - Positions des lieux : OpenStreetMap (ODbL), les mêmes que la carte muette
  - Photos : Wikimedia Commons, CC BY-SA 4.0 (auteurs ci-dessous)
La vidéo, qui assemble ces photos, est publiée sous CC BY-SA 4.0.

Sorties :
  site/static/video/cap-sizun-survol.mp4   la vidéo (1280 x 720, 25 im/s)
  site/static/img/cap-sizun/survol-affiche.jpg   l'image affichée avant lecture

Cache (tuiles et photos) : project/cache/survol/ — hors du dépôt.

Usage:
    poetry run python generer_survol_cap_sizun.py
Demande ffmpeg (brew install ffmpeg).
"""

import math
import os
import shutil
import subprocess
import sys
import time
import urllib.parse
from concurrent.futures import ThreadPoolExecutor

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

SORTIE_VIDEO = "site/static/video/cap-sizun-survol.mp4"
SORTIE_AFFICHE = "site/static/img/cap-sizun/survol-affiche.jpg"
CACHE = "project/cache/survol"
LARGEUR, HAUTEUR, IPS = 1280, 720, 25
USER_AGENT = "informatique-ecole/1.0 (outil pedagogique)"

IGN_TUILE = ("https://data.geopf.fr/wmts?SERVICE=WMTS&REQUEST=GetTile&VERSION=1.0.0"
             "&LAYER=ORTHOIMAGERY.ORTHOPHOTOS&STYLE=normal&TILEMATRIXSET=PM"
             "&TILEMATRIX={z}&TILEROW={y}&TILECOL={x}&FORMAT=image/jpeg")
ZOOM_MAX = 18
MER = (22, 36, 55)  # couleur des tuiles sans photo (pleine mer)
POLICE = "/System/Library/Fonts/Supplemental/Arial.ttf"
POLICE_GRAS = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"

# Vue d'ensemble : tout le cap, de l'Île de Sein à Audierne
ENSEMBLE = (48.045, -4.69, 11.4)
# Vue finale, plus serrée : de l'Île de Sein à Audierne, pour que les 6 noms se lisent
FIN = (48.045, -4.6955, 12.3)
# Où poser chaque nom autour de son point, à la fin (les lieux de la pointe sont à 1-2 km l'un de l'autre)
POSE_NOM = {"Audierne": "gauche", "La Pointe du Van": "droite", "La Baie des Trépassés": "droite",
            "La Pointe du Raz": "bas", "Le phare de la Vieille": "haut", "L'Île de Sein": "bas"}

# Les lieux dans l'ordre du vol (positions : OpenStreetMap, comme la carte muette).
# (nom, lat, lon, zoom d'arrivée, fichier Commons, auteur)
LIEUX = [
    ("Audierne", 48.02312, -4.53977, 15.0, "Port (Audierne) (1).jpg", "Gzen92"),
    ("La Pointe du Van", 48.06504, -4.71441, 15.6, "Pointe du Van, Bretagne.jpg", "Jeanne Menjoulet"),
    ("La Baie des Trépassés", 48.04335, -4.71323, 15.0, "950 Baie des Trépassés.jpg", "Moreau.henri"),
    ("La Pointe du Raz", 48.04028, -4.74111, 15.6, "0 La Pointe du Raz à Plogoff (1).JPG", "Jean-Pol Grandmont"),
    ("Le phare de la Vieille", 48.04068, -4.75645, 17.2, "Finistère Pointe du Raz Phare de la Vieille 1.jpg", "Zairon"),
    ("L'Île de Sein", 48.03682, -4.85108, 14.6, "Plage (Île-de-Sein) (1).jpg", "Gzen92"),
]
LICENCE_PHOTOS = "CC BY-SA 4.0"

# Durées en secondes
D_INTRO, D_VOL, D_ARRET, D_PHOTO, D_FIN, D_CREDITS = 4.0, 3.5, 1.8, 4.2, 5.0, 7.0


# ---------- Projection Web Mercator (coordonnées monde entre 0 et 1) ----------

def monde(lat, lon):
    x = (lon + 180) / 360
    s = math.sin(math.radians(lat))
    y = 0.5 - math.log((1 + s) / (1 - s)) / (4 * math.pi)
    return x, y


# ---------- Tuiles IGN ----------

def chemin_tuile(z, x, y):
    return os.path.join(CACHE, "ign", str(z), str(x), f"{y}.jpg")


def telecharger_tuile(zxy):
    z, x, y = zxy
    p = chemin_tuile(z, x, y)
    if os.path.exists(p) or os.path.exists(p + ".vide"):
        return
    os.makedirs(os.path.dirname(p), exist_ok=True)
    for essai in range(4):
        try:
            telecharger(IGN_TUILE.format(z=z, x=x, y=y), p)
            return
        except RuntimeError as e:
            if "404" in str(e):  # pas de photo aérienne en pleine mer : on peindra la mer
                open(p + ".vide", "w").close()
                return
            if essai == 3:
                raise RuntimeError(f"Tuile IGN {z}/{x}/{y} : {e}")
            time.sleep(2 * (essai + 1))


def telecharger(url, destination):
    """Par curl (celui du système) : il passe là où urllib échoue derrière un proxy."""
    tmp = destination + ".part"
    r = subprocess.run(["/usr/bin/curl", "-sS", "-f", "-L", "--max-time", "120", "-A", USER_AGENT, "-o", tmp, url],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip())
    os.replace(tmp, destination)


class Tuiles:
    def __init__(self):
        self.memoire = {}

    def get(self, z, x, y):
        cle = (z, x, y)
        im = self.memoire.get(cle)
        if im is None:
            p = chemin_tuile(z, x, y)
            im = Image.open(p).convert("RGB") if os.path.exists(p) else Image.new("RGB", (256, 256), MER)
            if z <= 14:  # en vue large, la mer hors couverture IGN arrive en blanc pur : on la repeint
                r, g, b = im.split()
                blanc = ImageChops.darker(ImageChops.darker(r, g), b).point(lambda v, seuil=(225 if z <= 13 else 246): 255 if v >= seuil else 0)
                im.paste(MER, mask=blanc)
            if len(self.memoire) > 3000:
                self.memoire.clear()
            self.memoire[cle] = im
        return im


def tuiles_de_la_vue(cx, cy, zoom):
    """Les tuiles nécessaires pour une vue centrée (cx, cy) au zoom (décimal)."""
    z = min(ZOOM_MAX, math.ceil(zoom - 1e-9))
    echelle = 2 ** (zoom - z)  # <= 1 : la vue réduit l'image du niveau z
    n = 2 ** z
    demi_l, demi_h = LARGEUR / 2 / echelle, HAUTEUR / 2 / echelle
    px, py = cx * n * 256, cy * n * 256
    x0, x1 = int((px - demi_l) // 256), int((px + demi_l) // 256)
    y0, y1 = int((py - demi_h) // 256), int((py + demi_h) // 256)
    return z, echelle, (px - demi_l, py - demi_h), [(z, x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]


def vue(tuiles, cx, cy, zoom):
    z, echelle, (ox, oy), liste = tuiles_de_la_vue(cx, cy, zoom)
    xs = [t[1] for t in liste]; ys = [t[2] for t in liste]
    toile = Image.new("RGB", ((max(xs) - min(xs) + 1) * 256, (max(ys) - min(ys) + 1) * 256))
    for _, x, y in liste:
        toile.paste(tuiles.get(z, x, y), ((x - min(xs)) * 256, (y - min(ys)) * 256))
    gx, gy = ox - min(xs) * 256, oy - min(ys) * 256
    l, h = LARGEUR / echelle, HAUTEUR / echelle
    return toile.transform((LARGEUR, HAUTEUR), Image.Transform.EXTENT, (gx, gy, gx + l, gy + h), Image.Resampling.BILINEAR)


def ecran(cx, cy, zoom, lat, lon):
    """Position à l'écran d'un point (lat, lon) dans la vue courante."""
    mx, my = monde(lat, lon)
    k = 256 * 2 ** zoom
    return LARGEUR / 2 + (mx - cx) * k, HAUTEUR / 2 + (my - cy) * k


# ---------- Le plan de vol ----------

def adoucir(t):
    return t * t * (3 - 2 * t)


def plan_de_vol():
    """Une liste d'images-clés : (cx, cy, zoom, lieu affiché, photo 0..1, étiquettes finales)."""
    images = []
    cx0, cy0 = monde(ENSEMBLE[0], ENSEMBLE[1])
    z0 = ENSEMBLE[2]
    for _ in range(int(D_INTRO * IPS)):
        images.append(dict(cx=cx0, cy=cy0, z=z0, titre=True))
    pos = (cx0, cy0, z0)
    for i, (nom, lat, lon, zf, _, _) in enumerate(LIEUX):
        cx1, cy1 = monde(lat, lon)
        # le goéland prend de la hauteur s'il va loin
        d_km = math.hypot(cx1 - pos[0], cy1 - pos[1]) * 40075 * math.cos(math.radians(48))
        z_haut = min(pos[2], zf, 15.2 - math.log2(max(d_km, 1)))
        n = int(D_VOL * IPS)
        for k in range(n):
            e = adoucir((k + 1) / n)
            z_lin = pos[2] + (zf - pos[2]) * e
            bosse = max(0.0, min(pos[2], zf) - z_haut)
            images.append(dict(cx=pos[0] + (cx1 - pos[0]) * e, cy=pos[1] + (cy1 - pos[1]) * e,
                               z=z_lin - bosse * math.sin(math.pi * e)))
        for k in range(int(D_ARRET * IPS)):
            images.append(dict(cx=cx1, cy=cy1, z=zf + 0.15 * k / (D_ARRET * IPS), lieu=i, etiquette=min(1, k / 8)))
        n = int(D_PHOTO * IPS)
        for k in range(n):
            entree = min(1, k / 10); sortie = min(1, (n - 1 - k) / 10)
            images.append(dict(cx=cx1, cy=cy1, z=zf + 0.15 + 0.1 * k / n, lieu=i, etiquette=1, photo=min(entree, sortie)))
        pos = (cx1, cy1, zf + 0.25)
    cxf, cyf = monde(FIN[0], FIN[1])
    n = int(D_FIN * IPS)
    for k in range(n):
        e = adoucir(min(1, (k + 1) / (n * 0.6)))
        images.append(dict(cx=pos[0] + (cxf - pos[0]) * e, cy=pos[1] + (cyf - pos[1]) * e,
                           z=pos[2] + (FIN[2] - pos[2]) * e, tous=max(0, (k - n * 0.6) / (n * 0.2))))
    for _ in range(int(D_CREDITS * IPS)):
        images.append(dict(credits=True))
    return images


# ---------- Le dessin ----------

def polices():
    return {t: ImageFont.truetype(POLICE_GRAS, t) for t in (22, 30, 44, 56)} | {"petit": ImageFont.truetype(POLICE, 18), "mini": ImageFont.truetype(POLICE, 15)}


def bandeau(img, texte, f, alpha=1.0, y=HAUTEUR - 110):
    if alpha <= 0:
        return
    calque = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(calque)
    l = d.textlength(texte, font=f)
    x = (LARGEUR - l) / 2
    d.rounded_rectangle((x - 28, y - 14, x + l + 28, y + f.size + 18), 18, fill=(13, 27, 58, int(200 * alpha)))
    d.text((x, y), texte, font=f, fill=(255, 255, 255, int(255 * alpha)))
    img.alpha_composite(calque)


def point(d, x, y, r=11):
    d.ellipse((x - r, y - r, x + r, y + r), fill=(214, 40, 40), outline="white", width=3)


def dessiner(im_cle, tuiles, photos, F):
    if im_cle.get("credits"):
        return ecran_credits(F)
    fond = vue(tuiles, im_cle["cx"], im_cle["cy"], im_cle["z"]).convert("RGBA")
    d = ImageDraw.Draw(fond)
    for nom, lat, lon, *_ in LIEUX:
        x, y = ecran(im_cle["cx"], im_cle["cy"], im_cle["z"], lat, lon)
        if -20 < x < LARGEUR + 20 and -20 < y < HAUTEUR + 20:
            point(d, x, y, 11 if im_cle["z"] < 14 else 14)
    if im_cle.get("titre"):
        bandeau(fond, "Le vol du goéland — le Cap Sizun vu du ciel", F[44], y=60)
    if "lieu" in im_cle:
        bandeau(fond, LIEUX[im_cle["lieu"]][0], F[56], im_cle.get("etiquette", 1))
    if im_cle.get("tous", 0) > 0:
        a = min(1, im_cle["tous"])
        calque = Image.new("RGBA", fond.size, (0, 0, 0, 0)); dc = ImageDraw.Draw(calque)
        for nom, lat, lon, *_ in LIEUX:
            x, y = ecran(im_cle["cx"], im_cle["cy"], im_cle["z"], lat, lon)
            l = dc.textlength(nom, font=F[22])
            dx, dy = {"droite": (20, -14), "gauche": (-l - 20, -14), "haut": (-l / 2, -50), "bas": (-l / 2, 22)}[POSE_NOM[nom]]
            dx = max(8 - x, min(LARGEUR - 8 - l - x, dx))  # le nom reste dans l'écran
            dc.rounded_rectangle((x + dx - 6, y + dy - 4, x + dx + l + 6, y + dy + 28), 8, fill=(13, 27, 58, int(210 * a)))
            dc.text((x + dx, y + dy), nom, font=F[22], fill=(255, 255, 255, int(255 * a)))
        fond.alpha_composite(calque)
    if im_cle.get("photo", 0) > 0:
        carte_photo(fond, photos[im_cle["lieu"]], LIEUX[im_cle["lieu"]][5], im_cle["photo"], F)
    d = ImageDraw.Draw(fond)
    d.text((LARGEUR - 12, HAUTEUR - 10), "Vue aérienne : IGN BD ORTHO · positions : © OpenStreetMap",
           font=F["mini"], fill=(255, 255, 255, 220), anchor="rd")
    return fond.convert("RGB")


def carte_photo(fond, photo, auteur, alpha, F):
    w = 720
    h = int(w * photo.height / photo.width)
    h = min(h, 470)
    ph = photo.resize((w, int(w * photo.height / photo.width)), Image.Resampling.LANCZOS).crop((0, 0, w, h))
    cadre = Image.new("RGBA", (w + 20, h + 54), (255, 255, 255, 255))
    cadre.paste(ph, (10, 10))
    dc = ImageDraw.Draw(cadre)
    dc.text((14, h + 18), f"Photo : {auteur} · Wikimedia Commons · {LICENCE_PHOTOS}", font=F["petit"], fill=(60, 60, 60))
    ombre = Image.new("RGBA", (cadre.width + 40, cadre.height + 40), (0, 0, 0, 0))
    ImageDraw.Draw(ombre).rectangle((20, 24, cadre.width + 20, cadre.height + 24), fill=(0, 0, 0, 120))
    ombre = ombre.filter(ImageFilter.GaussianBlur(10))
    ombre.alpha_composite(cadre, (20, 20))
    ombre.putalpha(ombre.getchannel("A").point(lambda v: int(v * alpha)))
    x = (LARGEUR - ombre.width) // 2
    y = 40 + int((1 - alpha) * 40)
    fond.alpha_composite(ombre, (x, y))


def ecran_credits(F):
    img = Image.new("RGB", (LARGEUR, HAUTEUR), (13, 27, 58))
    d = ImageDraw.Draw(img)
    d.text((LARGEUR / 2, 70), "Merci à ceux qui partagent !", font=F[44], fill="white", anchor="mm")
    lignes = [
        ("Vue aérienne", "IGN — BD ORTHO, Géoplateforme · Licence Ouverte 2.0"),
        ("Positions des lieux", "© les contributeurs d'OpenStreetMap · ODbL"),
    ] + [(nom, f"photo {auteur} · Wikimedia Commons · {LICENCE_PHOTOS}") for nom, *_, auteur in LIEUX] + [
        ("Cette vidéo", f"École Sainte-Anne · {LICENCE_PHOTOS}"),
    ]
    y = 150
    for titre, texte in lignes:
        d.text((430, y), titre, font=F[22], fill=(244, 196, 48), anchor="ra")
        d.text((450, y + 2), texte, font=F["petit"], fill="white")
        y += 50
    return img


# ---------- Préparation ----------

def telecharger_photos():
    photos = []
    for nom, *_, fichier, _ in LIEUX:
        p = os.path.join(CACHE, "photos", fichier.replace("/", "_"))
        if not os.path.exists(p):
            os.makedirs(os.path.dirname(p), exist_ok=True)
            telecharger("https://commons.wikimedia.org/wiki/Special:FilePath/" + urllib.parse.quote(fichier) + "?width=1280", p)
        photos.append(Image.open(p).convert("RGB"))
    return photos


def main():
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        sys.exit("ffmpeg introuvable : brew install ffmpeg")
    plan = plan_de_vol()
    print(f"  Plan de vol : {len(plan)} images, {len(plan) / IPS:.0f} s")

    besoin = set()
    for im in plan:
        if not im.get("credits"):
            besoin.update(tuiles_de_la_vue(im["cx"], im["cy"], im["z"])[3])
    manquent = [t for t in sorted(besoin) if not os.path.exists(chemin_tuile(*t)) and not os.path.exists(chemin_tuile(*t) + ".vide")]
    print(f"  Tuiles IGN : {len(besoin)} nécessaires, {len(manquent)} à télécharger")
    with ThreadPoolExecutor(4) as pool:
        for i, _ in enumerate(pool.map(telecharger_tuile, manquent), 1):
            if i % 200 == 0:
                print(f"    {i}/{len(manquent)}")

    photos = telecharger_photos()
    F = polices()
    tuiles = Tuiles()
    os.makedirs(os.path.dirname(SORTIE_VIDEO), exist_ok=True)
    enc = subprocess.Popen([ffmpeg, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                            "-s", f"{LARGEUR}x{HAUTEUR}", "-r", str(IPS), "-i", "-",
                            "-c:v", "libx264", "-preset", "slow", "-crf", "27", "-pix_fmt", "yuv420p",
                            "-movflags", "+faststart", SORTIE_VIDEO], stdin=subprocess.PIPE)
    affiche = None
    for i, im in enumerate(plan):
        img = dessiner(im, tuiles, photos, F)
        if affiche is None and i == int(D_INTRO * IPS) - 1:
            affiche = img
        enc.stdin.write(img.tobytes())
        if i % 250 == 0:
            print(f"    image {i}/{len(plan)}")
    enc.stdin.close()
    if enc.wait() != 0:
        sys.exit("ffmpeg a échoué")
    affiche.save(SORTIE_AFFICHE, quality=85)
    print(f"  Créé : {SORTIE_VIDEO} ({os.path.getsize(SORTIE_VIDEO) / 1e6:.1f} Mo)")
    print(f"  Créé : {SORTIE_AFFICHE}")


if __name__ == "__main__":
    main()
