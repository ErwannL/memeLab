"""memeLab forge : fabrique des mèmes (images et GIF) avec Pillow.

Deux styles :
- bandeau(src, texte, sortie)  : bandeau blanc + texte noir au-dessus de l'image/GIF (style imgflip).
- cases(src, textes, sortie)   : texte placé dans les zones d'un modèle memegen (fichier .yml à côté).
"""
import glob
import os
import textwrap

import yaml
from PIL import Image, ImageDraw, ImageFont, ImageSequence


def _police(gras=True):
    for f in glob.glob("/usr/share/fonts/**/*.ttf", recursive=True):
        n = os.path.basename(f)
        if "Sans" in n and ("Bold" in n) == gras and "Oblique" not in n and "Italic" not in n:
            return f
    raise RuntimeError("aucune police trouvée")


POLICE = _police()


def _lignes(d, texte, police, largeur):
    out = []
    for para in texte.split("\n"):
        for wd in range(60, 3, -1):
            ll = textwrap.wrap(para, wd) or [""]
            if max(d.textbbox((0, 0), l, font=police)[2] for l in ll) <= largeur:
                break
        out += ll
    return out


def _bloc(d, texte, box, couleur="black", contour=0, max_taille=80):
    """Écrit `texte` centré dans box=(x0,y0,x1,y1), taille ajustée automatiquement."""
    x0, y0, x1, y1 = box
    for t in range(max_taille, 10, -2):
        f = ImageFont.truetype(POLICE, t)
        L = _lignes(d, texte, f, x1 - x0)
        h = len(L) * t * 1.2
        if h <= y1 - y0 and max(d.textbbox((0, 0), l, font=f)[2] for l in L) <= x1 - x0:
            break
    y = y0 + (y1 - y0 - h) / 2
    for l in L:
        w = d.textbbox((0, 0), l, font=f)[2]
        d.text((x0 + (x1 - x0 - w) / 2, y), l, font=f, fill=couleur,
               stroke_width=contour or 0, stroke_fill="black")
        y += t * 1.2


def _frames(src, largeur):
    im = Image.open(src)
    fr, du = [], []
    for x in ImageSequence.Iterator(im):
        du.append(x.info.get("duration", 80))
        x = x.convert("RGB")
        fr.append(x.resize((largeur, int(x.size[1] * largeur / x.size[0])), Image.LANCZOS))
    return fr, du


def _sauver(fr, du, sortie):
    os.makedirs(os.path.dirname(sortie) or ".", exist_ok=True)
    if len(fr) == 1 and not sortie.endswith(".gif"):
        fr[0].save(sortie)
        return
    pal = fr[len(fr) // 2].quantize(200)
    q = [x.quantize(palette=pal, dither=Image.NONE) for x in fr]
    q[0].save(sortie, save_all=True, append_images=q[1:], duration=du, loop=0, optimize=True)


def bandeau(src, texte, sortie, largeur=600, taille=34, bas=None):
    """Bandeau blanc avec `texte` au-dessus. `bas` : texte blanc à contour noir en bas de l'image."""
    fr, du = _frames(src, largeur)
    d0 = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    f = ImageFont.truetype(POLICE, taille)
    L = _lignes(d0, texte, f, largeur - 40)
    B = int(len(L) * taille * 1.25 + 36)
    out = []
    for x in fr:
        c = Image.new("RGB", (largeur, x.size[1] + B), "white")
        c.paste(x, (0, B))
        d = ImageDraw.Draw(c)
        y = 18
        for l in L:
            w = d.textbbox((0, 0), l, font=f)[2]
            d.text(((largeur - w) / 2, y), l, font=f, fill="black")
            y += taille * 1.25
        if bas:
            H = x.size[1]
            _bloc(d, bas.upper(), (15, B + H * 0.78, largeur - 15, B + H - 10), "white", 3, 60)
        out.append(c)
    _sauver(out, du, sortie)


def cases(src, textes, sortie, largeur=800, yml=None):
    """Place chaque texte dans la zone correspondante du modèle memegen (.yml)."""
    yml = yml or os.path.splitext(src)[0] + ".yml"
    zones = yaml.safe_load(open(yml))["text"]
    fr, du = _frames(src, largeur)
    out = []
    for x in fr:
        W, H = x.size
        for z, t in zip(zones, textes):
            if not t:
                continue
            if z.get("style") == "upper":
                t = t.upper()
            bw, bh = int(z["scale_x"] * W), int(z["scale_y"] * H)
            calque = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
            blanc = z["color"] == "white"
            _bloc(ImageDraw.Draw(calque), t, (4, 2, bw - 4, bh - 2),
                  "white" if blanc else "black", 3 if blanc else 0, 90)
            if z.get("angle"):
                calque = calque.rotate(z["angle"], expand=True, resample=Image.BICUBIC)
            x.paste(calque, (int(z["anchor_x"] * W), int(z["anchor_y"] * H)), calque)
        out.append(x)
    _sauver(out, du, sortie)
