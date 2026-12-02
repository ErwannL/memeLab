"""Vidéos verticales 1080x1920 (TikTok, Shorts, X) avec ffmpeg.

Une vidéo = une liste de « plans ». Chaque plan : durée, textes (haut/bas), et un média
(vidéo source recadrée, image, ou bande de sprites animée) + des sons placés dans le temps.
"""
import os
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFont

from forge import POLICE, _lignes

W, H = 1080, 1920
FOND = (20, 16, 30)


def _calque_texte(haut=None, bas=None, couleur_bas="#ffd75a"):
    """Image transparente 1080x1920 avec le texte du haut et du bas."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    def bloc(texte, y_centre, taille, couleur):
        f = ImageFont.truetype(POLICE, taille)
        L = _lignes(d, texte, f, W - 120)
        h = len(L) * taille * 1.2
        y = y_centre - h / 2
        for l in L:
            w = d.textbbox((0, 0), l, font=f)[2]
            d.text(((W - w) / 2, y), l, font=f, fill=couleur, stroke_width=6, stroke_fill="black")
            y += taille * 1.2

    if haut:
        bloc(haut, 380, 76, "white")
    if bas:
        bloc(bas, 1520, 84, couleur_bas)
    return im


def _run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr[-2000:])


def plan(duree, media, haut=None, bas=None, crop=None, debut=0.0, zoom=False, y=None, hauteur=None):
    """media : .webm/.mp4 (avec crop=(x,y,w,h) et debut), .png/.jpg, ou liste d'images PIL (animation)."""
    return dict(duree=duree, media=media, haut=haut, bas=bas, crop=crop, debut=debut, zoom=zoom, y=y, hauteur=hauteur)


def video(plans, sortie, musique=None, sons=(), volume_musique=0.9):
    """Assemble les plans en MP4 1080x1920 (H.264 + AAC). sons = [(fichier_wav, seconde)]."""
    tmp = tempfile.mkdtemp()
    morceaux = []
    for i, p in enumerate(plans):
        txt = f"{tmp}/t{i}.png"
        _calque_texte(p["haut"], p["bas"]).save(txt)
        hauteur = p["hauteur"] or 640
        y = p["y"] if p["y"] is not None else (H - hauteur) // 2 + 40
        m = p["media"]
        if m is None:  # plan texte seul
            m = f"{tmp}/vide{i}.png"
            Image.new("RGB", (W, 64), FOND).save(m)
            hauteur, y = 64, 900
        entree, filtre_src = [], ""
        if isinstance(m, list):  # animation (images PIL) -> séquence png
            d = f"{tmp}/a{i}"
            os.makedirs(d)
            for k, im in enumerate(m):
                im.convert("RGB").save(f"{d}/{k:04d}.png")
            entree = ["-framerate", str(len(m) / p["duree"]), "-i", f"{d}/%04d.png"]
            filtre_src = f"[0:v]scale=-2:{hauteur}:flags=neighbor,crop=min(iw\\,{W}):ih,fps=30[m]"
        elif m.endswith((".png", ".jpg")):
            entree = ["-loop", "1", "-t", str(p["duree"]), "-i", m]
            z = f",zoompan=z='min(1+0.12*on/{int(30 * p['duree'])}\\,1.12)':d=1:s={W}x{hauteur}:fps=30" if p["zoom"] else ""
            filtre_src = f"[0:v]scale={W}:{hauteur}:force_original_aspect_ratio=decrease,pad={W}:{hauteur}:(ow-iw)/2:(oh-ih)/2:color=0x14101e{z},fps=30[m]"
        else:
            entree = ["-ss", str(p["debut"]), "-t", str(p["duree"]), "-i", m]
            cx, cy, cw, ch = p["crop"]
            filtre_src = f"[0:v]crop={cw}:{ch}:{cx}:{cy},scale={W}:-2:flags=lanczos,fps=30[m]"
        out = f"{tmp}/p{i}.mp4"
        fc = (f"{filtre_src};color=c=0x14101e:s={W}x{H}:d={p['duree']}:r=30[bg];"
              f"[bg][m]overlay=(W-w)/2:{y}:shortest=1[v1];[v1][1:v]overlay=0:0[v]")
        _run(["ffmpeg", "-y", "-v", "error", *entree, "-loop", "1", "-t", str(p["duree"]), "-i", txt,
              "-filter_complex", fc, "-map", "[v]", "-t", str(p["duree"]), "-r", "30",
              "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast", "-crf", "20", out])
        morceaux.append(out)
    liste = f"{tmp}/liste.txt"
    open(liste, "w").write("".join(f"file '{x}'\n" for x in morceaux))
    muet = f"{tmp}/muet.mp4"
    _run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", liste, "-c", "copy", muet])
    total = sum(p["duree"] for p in plans)
    entrees, filtres, labels = [], [], []
    k = 1
    if musique:
        entrees += ["-i", musique]
        filtres.append(f"[{k}:a]atrim=0:{total},afade=t=out:st={total - 0.8}:d=0.8,volume={volume_musique}[a{k}]")
        labels.append(f"[a{k}]")
        k += 1
    for f, t in sons:
        entrees += ["-i", f]
        filtres.append(f"[{k}:a]adelay={int(t * 1000)}|{int(t * 1000)},volume=1.6[a{k}]")
        labels.append(f"[a{k}]")
        k += 1
    os.makedirs(os.path.dirname(sortie) or ".", exist_ok=True)
    if not labels:
        os.replace(muet, sortie)
        return
    fc = ";".join(filtres) + f";{''.join(labels)}amix=inputs={len(labels)}:normalize=0,alimiter=limit=0.95[a]"
    _run(["ffmpeg", "-y", "-v", "error", "-i", muet, *entrees, "-filter_complex", fc, "-map", "0:v", "-map", "[a]",
          "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-t", str(total), "-movflags", "+faststart", sortie])
