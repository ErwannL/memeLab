"""GIF Ascendrya faits avec les vrais sprites du jeu. Lancer : python3 projets/ascendrya/generer_jeu.py"""
import os
import sys
import tempfile

from PIL import Image, ImageSequence

RACINE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(RACINE, "forge"))
from forge import bandeau  # noqa: E402

A = os.path.join(RACINE, "templates", "ascendrya")
S = os.path.join(RACINE, "templates", "sylvain")
O = os.path.join(RACINE, "projets", "ascendrya", "a_valider")
TMP = tempfile.mkdtemp()


def bande(fichier, h=None):
    """Découpe une bande de sprites (images carrées côte à côte)."""
    im = Image.open(f"{A}/{fichier}").convert("RGBA")
    h = h or im.size[1]
    return [im.crop((i * h, 0, (i + 1) * h, h)) for i in range(im.size[0] // h)]


def fond_foret(W, H, decal=0):
    """Décor forêt du jeu, en parallaxe (decal = défilement)."""
    c = Image.new("RGBA", (W, H), (40, 60, 70, 255))
    for nom, vitesse, y in [("forest_far", 0.3, 0), ("forest_near", 0.6, H - 64 - 36), ("forest_ground", 1.0, H - 36)]:
        im = Image.open(f"{A}/{nom}.png").convert("RGBA")
        if nom == "forest_far":
            im = im.resize((int(im.size[0] * H / im.size[1]), H), Image.NEAREST)
        x = -int(decal * vitesse) % im.size[0] - im.size[0]
        while x < W:
            c.alpha_composite(im, (x, y))
            x += im.size[0]
    return c


def sauver_brut(frames, durees, nom):
    p = f"{TMP}/{nom}.gif"
    fr = [f.convert("RGB") for f in frames]
    fr[0].save(p, save_all=True, append_images=fr[1:], duration=durees, loop=0)
    return p


def sprite_sur_fond(frames, zoom, fond=(30, 30, 40)):
    out = []
    for f in frames:
        g = f.resize((f.size[0] * zoom, f.size[1] * zoom), Image.NEAREST)
        c = Image.new("RGBA", g.size, fond + (255,))
        c.alpha_composite(g)
        out.append(c)
    return out


def heros(nom):
    return Image.open(f"{A}/hero_{nom}.png").convert("RGBA")


def scene_heros(poses, decal_par_image=0, W=320, H=180, zoom=3):
    out = []
    for i, p in enumerate(poses):
        c = fond_foret(W, H, i * decal_par_image)
        h = heros(p)
        h = h.resize((48 * zoom, 48 * zoom), Image.NEAREST)
        c.alpha_composite(h, ((W - h.size[0]) // 2, H - 36 - h.size[1] + 12))
        out.append(c)
    return out


# 1. World Boss Colosse qui s'effondre
fr = bande("colossus_death.png")
p = sauver_brut(sprite_sur_fond(fr, 3), [140] * (len(fr) - 1) + [1500], "colosse")
bandeau(p, "Le World Boss après une nuit entière d'Ascendrya en fond", f"{O}/j1_world_boss.gif")

# 2. Le héros qui enchaîne les attaques
poses = ["idle", "idle2", "attack1", "attack2", "attack3", "attack1", "attack2", "attack3", "victory", "victory"]
p = sauver_brut(scene_heros(poses), [200, 200, 110, 110, 160, 110, 110, 160, 500, 500], "attaque")
bandeau(p, "Mon héros Ascendrya pendant que je suis en réunion Teams", f"{O}/j2_reunion.gif")

# 3. Le héros qui avance tout seul dans la campagne
poses = ["walk1", "walk2", "walk3", "walk4"] * 6
p = sauver_brut(scene_heros(poses, decal_par_image=8), [110] * len(poses), "marche")
bandeau(p, "Mon héros qui avance dans la campagne pendant que je fais la vaisselle", f"{O}/j3_vaisselle.gif")

# 4. Écran « retour hors ligne » + Sylvain ÉNORME
ecran = Image.open(f"{A}/compact-offline.png").convert("RGB")
syl = Image.open(f"{S}/enorme.gif")
W = 400
ecran = ecran.resize((W, int(ecran.size[1] * W / ecran.size[0])), Image.LANCZOS)
out, du = [], []
for x in ImageSequence.Iterator(syl):
    du.append(x.info.get("duration", 80))
    x = x.convert("RGB")
    x = x.resize((W, int(x.size[1] * W / x.size[0])), Image.LANCZOS)
    c = Image.new("RGB", (W, ecran.size[1] + x.size[1]), "white")
    c.paste(ecran, (0, 0))
    c.paste(x, (0, ecran.size[1]))
    out.append(c)
p = sauver_brut(out, du, "reveil")
bandeau(p, "Moi au réveil quand j'ouvre Ascendrya :", f"{O}/j4_reveil.gif")

# 5. Le Roi des Cendres qui encaisse puis tombe
fr = bande("ash_king_hurt.png") + bande("ash_king_death.png")
fr = [f.resize((192, 192), Image.NEAREST) for f in fr]
p = sauver_brut(sprite_sur_fond(fr, 2), [110] * (len(fr) - 1) + [1500], "roi")
bandeau(p, "Le Roi des Cendres quand mon héros revient de 8h hors ligne", f"{O}/j5_roi_des_cendres.gif")
print("ok ->", O)
