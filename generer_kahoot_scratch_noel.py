"""
Génère kahoot_scratch_noel.xlsx : le quiz Kahoot de Noël — de nouvelles
questions Scratch (le goéland, ses costumes, la scène) et des questions de
Noël sur « Notre site est une maison » et sur la façon dont le site est
fabriqué. Chaque réponse s'appuie sur une page du site.

Le fichier suit le gabarit officiel d'import Kahoot (en-têtes ligne 8,
questions à partir de la ligne 9). Dans Kahoot : Créer > Ajouter >
Importer > Importer une feuille de calcul (lien en bas de la fenêtre).

Usage:
    poetry run python generer_kahoot_scratch_noel.py
"""

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

FICHIER = "kahoot_scratch_noel.xlsx"
TITRE = "Quiz Kahoot — Scratch et la maison de Noël"
TEMPS_AUTORISES = {5, 10, 20, 30, 60, 120}
MAX_QUESTION = 120
MAX_REPONSE = 75

# (question, [réponses], temps en secondes, numéro(s) de la bonne réponse)
# Pas d'émoji, pas de « » ni de … : Kahoot refuse les caractères spéciaux à l'import.
QUESTIONS = [
    # --- Scratch : le goéland vole (fiche du Cap Sizun, défi ⭐⭐) ---
    ("Combien de costumes a notre goéland ?",
     ["1", "2 : ailes hautes et ailes basses", "4", "Aucun"], 20, "2"),
    ("Pour que le goéland batte des ailes, quel bloc change son image ?",
     ["costume suivant", "cacher", "aller à x: 0 y: 0", "dire Bonjour !"], 20, "1"),
    ("Quel bloc répète des briques sans jamais s'arrêter ?",
     ["attendre 1 seconde", "si ... alors", "quand le drapeau vert est cliqué", "répéter indéfiniment"], 20, "4"),
    ("On enlève attendre 0.2 secondes de la boucle des ailes. Que se passe-t-il ?",
     ["Le goéland s'arrête", "Les ailes battent trop vite pour bien les voir", "Le goéland disparaît", "Rien ne change"], 30, "2"),
    ("Quelle est la taille de la scène de Scratch ?",
     ["100 sur 100", "1000 sur 500", "480 sur 360", "10 sur 10"], 20, "3"),
    ("Le goéland est à x: -180. Où est-il sur la scène ?",
     ["À gauche", "À droite", "Tout en haut", "Tout en bas"], 20, "1"),
    ("Quelle brique ne peut rien avoir au-dessus d'elle ?",
     ["cacher", "ajouter 10 à x", "montrer", "Le chapeau : quand le drapeau vert est cliqué"], 20, "4"),
    ("Dans quelle catégorie trouve-t-on touche le Goéland ?",
     ["Mouvement", "Capteurs", "Son", "Variables"], 20, "2"),
    # --- Noël : notre site est une maison (page Notre site est une maison) ---
    ("Le Père Noël veut rendre visite à notre site. Que doit-il taper dans son navigateur ?",
     ["pere-noel.fr", "Son mot de passe", "ecole-sainte-anne.locki.io", "Le nom de la maîtresse"], 30, "3"),
    ("Le traîneau cherche notre maison sur la carte des moteurs de recherche. La trouve-t-il ?",
     ["Oui, elle est tout en haut", "Non : on a demandé à ne pas être sur la carte", "Oui, avec un GPS", "Seulement à Noël"], 30, "2"),
    ("Le Père Noël arrive à notre porte. Que lui demande-t-on pour entrer ?",
     ["Rien : pas de clé, pas de mot de passe", "Son nom et son adresse", "Un cadeau", "Une carte d'identité"], 20, "1"),
    ("Un lutin veut noter dans un carnet tous ceux qui visitent notre site. Notre maison a-t-elle ce carnet ?",
     ["Oui, un très gros", "Oui, mais seulement à Noël", "Seulement pour les adultes", "Non : le site ne note rien sur toi"], 30, "4"),
    ("Qui prête le terrain où notre maison est construite ?",
     ["Le Père Noël", "GitHub, notre hébergeur", "La mairie", "Les moteurs de recherche"], 20, "2"),
    ("Le petit cadenas à côté de l'adresse, ça veut dire...",
     ["Que la lettre voyage dans une enveloppe fermée", "Que le site est fermé", "Qu'il faut une clé", "Que c'est Noël"], 20, "1"),
    ("Pour mettre ton dessin de Noël à la fenêtre du site, que faut-il ?",
     ["Ton nom de famille", "Ta photo", "L'accord écrit de tes parents", "Rien du tout"], 20, "3"),
    # --- Noël : comment notre maison est fabriquée ---
    ("Les briques, la carte et le goéland du site ont été fabriqués comment ?",
     ["Découpés dans un magazine", "Par des programmes qui les dessinent", "Photographiés en classe", "Achetés en magasin"], 30, "2"),
    ("La vidéo du vol du goéland habite où ?",
     ["Chez YouTube", "Dans le traîneau", "Dans notre maison, avec le site", "Chez le Père Noël"], 20, "3"),
    ("Notre site parle avec deux voix. Lesquelles ?",
     ["Une voix pour les enfants, une pour les adultes", "Une voix de robot, une de chat", "Une voix le jour, une la nuit", "Une en français, une en anglais"], 30, "1"),
]

def verifier(questions):
    """Refuse ce que Kahoot refuserait à l'import."""
    for i, (q, reponses, temps, bonne) in enumerate(questions, 1):
        assert len(q) <= MAX_QUESTION, f"Q{i} : question trop longue ({len(q)} > {MAX_QUESTION})"
        assert 2 <= len(reponses) <= 4, f"Q{i} : il faut 2 à 4 réponses"
        for r in reponses:
            assert len(r) <= MAX_REPONSE, f"Q{i} : réponse trop longue « {r} »"
        assert temps in TEMPS_AUTORISES, f"Q{i} : temps {temps} s non accepté par Kahoot"
        for n in bonne.split(","):
            assert 1 <= int(n) <= len(reponses), f"Q{i} : bonne réponse {n} hors des réponses"


def generer():
    verifier(QUESTIONS)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Kahoot"

    ws["B2"] = TITRE
    ws["B2"].font = Font(size=14, bold=True)
    ws["B3"] = "Import : Kahoot > Créer > Ajouter > Importer > lien Importer une feuille de calcul, en bas de la fenêtre."
    ws["B4"] = "Bonne réponse = numéro de la colonne réponse (1 à 4)."

    entetes = [
        "Question - max 120 characters",
        "Answer 1 - max 75 characters",
        "Answer 2 - max 75 characters",
        "Answer 3 - max 75 characters",
        "Answer 4 - max 75 characters",
        "Time limit (sec) – 5, 10, 20, 30, 60, 90, 120, or 240 secs",
        "Correct answer(s) - choose at least one",
    ]
    remplissage = PatternFill("solid", fgColor="46178F")  # violet Kahoot
    for col, texte in enumerate(entetes, start=2):
        c = ws.cell(row=8, column=col, value=texte)
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = remplissage
        c.alignment = Alignment(wrap_text=True, vertical="center")

    for i, (q, reponses, temps, bonne) in enumerate(QUESTIONS, 1):
        ligne = 8 + i
        ws.cell(row=ligne, column=1, value=i)
        ws.cell(row=ligne, column=2, value=q).alignment = Alignment(wrap_text=True)
        for j, r in enumerate(reponses):
            ws.cell(row=ligne, column=3 + j, value=r)
        ws.cell(row=ligne, column=7, value=temps)
        ws.cell(row=ligne, column=8, value=bonne)

    ws.column_dimensions["A"].width = 4
    ws.column_dimensions["B"].width = 60
    for col in "CDEF":
        ws.column_dimensions[col].width = 28
    ws.column_dimensions["G"].width = 14
    ws.column_dimensions["H"].width = 14

    wb.save(FICHIER)
    print(f"  Créé : {FICHIER} ({len(QUESTIONS)} questions)")


if __name__ == "__main__":
    generer()
