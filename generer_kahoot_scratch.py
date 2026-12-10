"""
Génère kahoot_scratch.xlsx : un quiz Kahoot prêt à importer sur ce que
les élèves ont appris en programmant « Le guide du Cap Sizun » dans Scratch
(lutins, événements, x et y, capteurs, cacher, dupliquer, variable).

Le fichier suit le gabarit officiel d'import Kahoot (en-têtes ligne 8,
questions à partir de la ligne 9). Dans Kahoot : Créer > Ajouter >
Importer > Importer une feuille de calcul (lien en bas de la fenêtre).

Usage:
    poetry run python generer_kahoot_scratch.py
"""

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

FICHIER = "kahoot_scratch.xlsx"
TITRE = "Quiz Kahoot — Scratch : le guide du Cap Sizun"
TEMPS_AUTORISES = {5, 10, 20, 30, 60, 120}
MAX_QUESTION = 120
MAX_REPONSE = 75

# (question, [réponses], temps en secondes, numéro(s) de la bonne réponse)
# Les noms de blocs sont ceux de Scratch en français. Pas de « » ni de … : Kahoot les refuse.
QUESTIONS = [
    ("Dans Scratch, comment s'appelle un personnage que l'on programme ?",
     ["Un arrière-plan", "Un lutin", "Une variable", "Un bloc"], 20, "2"),
    ("Comment s'appelle le décor de la scène, comme notre carte du Cap Sizun ?",
     ["L'arrière-plan", "Le costume", "Le lutin", "Le curseur"], 20, "1"),
    ("Quel bloc démarre le programme quand on clique sur le drapeau vert ?",
     ["répéter indéfiniment", "cacher", "quand le drapeau vert est cliqué", "dire Bonjour !"], 20, "3"),
    ("Pour faire MONTER le goéland avec la flèche haut, quel bloc utilise-t-on ?",
     ["ajouter 10 à x", "ajouter -10 à y", "montrer", "ajouter 10 à y"], 30, "4"),
    ("Et pour aller vers la DROITE ?",
     ["ajouter 10 à x", "ajouter 10 à y", "ajouter -10 à x", "cacher"], 20, "1"),
    ("Vrai ou faux : le bloc ajouter -10 à x fait aller le lutin vers la gauche.",
     ["Vrai", "Faux"], 20, "1"),
    ("Où se trouve le lutin quand il est à x: 0 et y: 0 ?",
     ["En haut à gauche", "Au centre de la scène", "En bas à droite", "Hors de la scène"], 20, "2"),
    ("Quel bloc fait parler le goéland dans une bulle ?",
     ["attendre 2 secondes", "montrer", "dire ... pendant 3 secondes", "cacher"], 20, "3"),
    ("Que fait le bloc attendre jusqu'à ce que touche le Goéland ?",
     ["Il fait voler le goéland", "Il cache la pastille", "Il compte les lieux", "Il attend que le goéland arrive"], 30, "4"),
    ("Pourquoi la pastille se cache-t-elle après avoir parlé ?",
     ["Pour montrer que le lieu est visité", "Pour effacer le programme", "Pour arrêter Scratch", "Pour changer de décor"], 30, "1"),
    ("Pour copier une pastille AVEC son programme, on fait clic droit puis...",
     ["supprimer", "dupliquer", "exporter", "renommer"], 20, "2"),
    ("Qu'est-ce qu'une variable ?",
     ["Un lutin qui vole", "Un son de mouette", "Une boîte qui garde un nombre", "Un arrière-plan"], 20, "3"),
    ("La variable lieux visités vaut 0. Le goéland visite 3 lieux. Combien vaut-elle ?",
     ["0", "6", "30", "3"], 20, "4"),
    ("Quel bloc remet le compteur à zéro au début du jeu ?",
     ["mettre lieux visités à 0", "ajouter 1 à lieux visités", "cacher", "dire 0"], 20, "1"),
    ("Vrai ou faux : le goéland voit la carte du Cap Sizun comme nous.",
     ["Vrai", "Faux"], 20, "2"),
    ("Mon goéland ne bouge pas avec les flèches. Que dois-je vérifier en premier ?",
     ["La couleur du décor", "Les blocs quand la touche ... est pressée", "Le son", "La taille de l'écran"], 30, "2"),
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
