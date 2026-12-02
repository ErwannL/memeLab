"""Vidéos verticales Ascendrya (TikTok, YouTube Shorts, X) avec la vraie musique du jeu.
Sources : forge/capture/ascendrya-video.mjs (films + audio) et ascendrya-horsligne.mjs.
Lancer : python3 projets/ascendrya/generer_videos.py
"""
import os
import sys

from PIL import Image

RACINE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(RACINE, "forge"))
from video import plan, video  # noqa: E402

A = os.path.join(RACINE, "templates", "ascendrya")
V = f"{A}/video"
O = os.path.join(RACINE, "projets", "ascendrya", "a_valider")

FRESH = f"{V}/fresh.webm"
FIN = f"{V}/endgame.webm"
SCENE_FRESH = (360, 290, 440, 258)   # x, y, largeur, hauteur dans la capture 1366x768
SCENE_FIN = (230, 280, 540, 276)


def bande(fichier):
    im = Image.open(f"{A}/{fichier}").convert("RGBA")
    h = im.size[1]
    out = []
    for i in range(im.size[0] // h):
        c = Image.new("RGBA", (h, h), (20, 16, 30, 255))
        c.alpha_composite(im.crop((i * h, 0, (i + 1) * h, h)))
        out.append(c)
    return out


# 1. Le patron
video([
    plan(2.5, FIN, haut="Mon patron : « T'as fait quoi aujourd'hui ? »", crop=SCENE_FIN, debut=9),
    plan(5.5, FIN, haut="Mon patron : « T'as fait quoi aujourd'hui ? »", bas="Moi : 10^80 dégâts.",
         crop=SCENE_FIN, debut=11.5),
], f"{O}/v1_patron.mp4", musique=f"{V}/musique.wav", sons=[(f"{V}/sfx-crit.wav", 2.5)])

# 2. Jour 1 / Jour 30
video([
    plan(3.5, FRESH, haut="Ascendrya", bas="JOUR 1", crop=SCENE_FRESH, debut=6),
    plan(4.5, FIN, haut="Ascendrya", bas="JOUR 30", crop=SCENE_FIN, debut=9.5),
], f"{O}/v2_jour1_jour30.mp4", musique=f"{V}/musique.wav",
    sons=[(f"{V}/sfx-levelup.wav", 3.5), (f"{V}/sfx-crit.wav", 4.4)])

# 3. Je ferme les yeux 5 minutes
video([
    plan(2.0, None, haut="« Je ferme les yeux 5 minutes… »"),
    plan(5.0, f"{A}/horsligne-8h.png", haut="« Je ferme les yeux 5 minutes… »", bas="Ascendrya :",
         zoom=True, hauteur=860, y=540),
], f"{O}/v3_cinq_minutes.mp4", musique=f"{V}/musique.wav", volume_musique=0.6,
    sons=[(f"{V}/sfx-levelup.wav", 2.0), (f"{V}/sfx-loot.wav", 3.2)])

# 4. POV : PC allumé tout le week-end
mort = bande("colossus_death.png")
mort = mort + [mort[-1]] * 6
video([
    plan(2.5, [bande("colossus_fury.png")[0]] * 3, haut="POV : t'as laissé Ascendrya tourner tout le week-end",
         hauteur=760),
    plan(4.5, mort, haut="POV : t'as laissé Ascendrya tourner tout le week-end", bas="Le World Boss lundi matin :",
         hauteur=760),
], f"{O}/v4_pov_weekend.mp4", musique=f"{V}/musique-boss.wav", sons=[(f"{V}/sfx-boss.wav", 2.6)])

# 5. Motivation au taf
video([
    plan(2.5, FRESH, haut="Ma motivation au taf :", bas="0 %", crop=SCENE_FRESH, debut=4.5),
    plan(5.0, FIN, haut="Mon héros Ascendrya pendant ce temps :", crop=SCENE_FIN, debut=12),
], f"{O}/v5_motivation.mp4", musique=f"{V}/musique.wav", sons=[(f"{V}/sfx-crit.wav", 2.5), (f"{V}/sfx-crit.wav", 4.5)])
print("ok ->", O)
