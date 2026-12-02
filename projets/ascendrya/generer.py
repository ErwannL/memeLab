"""Génère les mèmes Ascendrya. Lancer depuis la racine : python3 projets/ascendrya/generer.py"""
import os
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(RACINE, "forge"))
from forge import bandeau, cases  # noqa: E402

T = os.path.join(RACINE, "templates")
O = os.path.join(RACINE, "projets", "ascendrya", "a_valider")

# Sylvain n°5 (remplace « encore UNE partie » : c'est un idle, le héros joue tout seul)
bandeau(f"{T}/sylvain/keep-pushing.gif",
        "Moi à mon héros Ascendrya avant d'aller dormir :", f"{O}/5_keep_pushing_v2.gif")

# Mèmes à la mode
cases(f"{T}/classiques/db.jpg",
      ["Ascendrya", "Moi", "Mon boulot"], f"{O}/t1_distracted.png", largeur=1000)
cases(f"{T}/classiques/ds.jpg",
      ["Bosser", "Mater mon héros", "Moi au taf"],
      f"{O}/t2_deux_boutons.png", largeur=600)
cases(f"{T}/classiques/gb.jpg",
      ["Jouer à un RPG", "Jouer à Ascendrya", "Laisser Ascendrya tourner pendant le taf",
       "Ascendrya qui loot pendant que je dors"], f"{O}/t3_cerveau.png")
bandeau(f"{T}/classiques/fine.gif",
        "Frigo vide, linge pas lavé, 47 mails en retard…\nMais mon héros Ascendrya a pris 3 niveaux", f"{O}/t4_tout_va_bien.gif",
        bas="Tout va bien")
bandeau(f"{T}/classiques/stonks.png",
        "J'ai dormi 8h.\nMon héros a farmé 8h.", f"{O}/t5_stonks.png", largeur=800, taille=40,
        bas="Stonks")
print("ok ->", O)
