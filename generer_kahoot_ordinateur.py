"""
Génère kahoot_ordinateur.xlsx : un quiz Kahoot prêt à importer,
tiré de la vidéo de Maître Lucas « Le matériel informatique ».

Le fichier suit le gabarit officiel d'import Kahoot (en-têtes ligne 8,
questions à partir de la ligne 9). Dans Kahoot : Créer > Ajouter une
question > Importer une feuille de calcul.

Usage:
    poetry run python generer_kahoot_ordinateur.py
"""

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

FICHIER = "kahoot_ordinateur.xlsx"
TEMPS_AUTORISES = {5, 10, 20, 30, 60, 120}
MAX_QUESTION = 120
MAX_REPONSE = 75

# (question, [réponses], temps en secondes, numéro(s) de la bonne réponse)
QUESTIONS = [
    ("Comment s'appelle la grosse boîte qui contient tout ce qu'il faut pour faire marcher l'ordinateur ?",
     ["L'écran", "L'unité centrale (UC)", "La box", "L'imprimante"], 20, "2"),
    ("Sur un ordinateur portable, où se cache l'unité centrale ?",
     ["Sous le clavier", "Dans la souris", "Dans la box", "Il n'y en a pas"], 20, "1"),
    ("À quoi sert un clavier ?",
     ["À imprimer", "À aller sur internet", "À ranger les vidéos", "À écrire"], 20, "4"),
    ("Comment s'appelle la petite flèche qui bouge sur l'écran ?",
     ["L'icône", "La disquette", "Le curseur", "Le serveur"], 20, "3"),
    ("Sur un ordinateur portable, qu'est-ce qui peut remplacer la souris ?",
     ["Le pavé tactile", "L'écran", "La clé USB", "L'antenne"], 20, "1"),
    ("Vrai ou faux : une tablette, c'est comme un ordinateur, mais tout est au même endroit et plus petit.",
     ["Vrai", "Faux"], 20, "1"),
    ("Comment s'appellent les petites images sur lesquelles on clique pour ouvrir un jeu ?",
     ["Des curseurs", "Des icônes", "Des ondes", "Des serveurs"], 20, "2"),
    ("Vrai ou faux : les jeux et les logiciels apparaissent par magie dans l'ordinateur.",
     ["Vrai", "Faux"], 20, "2"),
    ("Tu écris une histoire et tu éteins l'ordinateur sans enregistrer. Que se passe-t-il ?",
     ["Elle va sur la clé USB", "Elle part à l'imprimante", "Ton histoire est perdue", "Elle est rangée toute seule"], 30, "3"),
    ("Le bouton Enregistrer est souvent dessiné comme un vieil objet. Lequel ?",
     ["Un CD", "Une clé USB", "Une box", "Une disquette"], 20, "4"),
    ("Aujourd'hui, que branche-t-on à l'ordinateur pour emporter ses fichiers ?",
     ["Une clé USB", "Une disquette", "Un pigeon voyageur", "Une antenne"], 20, "1"),
    ("Quelle machine peut aussi envoyer l'image d'une feuille à l'ordinateur ?",
     ["La souris", "L'imprimante-scanner", "L'écran", "Le clavier"], 20, "2"),
    ("Sans câble, comment la vidéo va-t-elle de l'ordinateur jusqu'à la box ?",
     ["Par la clé USB", "Par pigeon voyageur", "Grâce aux ondes wifi", "Par l'imprimante"], 20, "3"),
    ("Où sont gardées les vidéos que tu regardes sur internet ?",
     ["Dans ta souris", "Dans ton clavier", "Dans le ciel, pour de vrai", "Sur des serveurs"], 20, "4"),
    ("En anglais, on dit que ce qui est enregistré sur les serveurs est...",
     ["Dans les nuages (le cloud)", "Dans la mer", "Sous la terre", "Dans ta poche"], 20, "1"),
    ("Au parc, loin de la box, le téléphone de maman montre une vidéo. Grâce à quoi ?",
     ["Au wifi de la maison", "Aux antennes", "À la clé USB", "À l'imprimante"], 30, "2"),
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

    ws["B2"] = "Quiz Kahoot — Le matériel informatique (Maître Lucas)"
    ws["B2"].font = Font(size=14, bold=True)
    ws["B3"] = "Import : Kahoot > Créer > Ajouter une question > Importer une feuille de calcul."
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
