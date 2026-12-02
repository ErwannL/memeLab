# Notes

## Style qui marche
- Texte noir sur bandeau blanc au-dessus (style imgflip) : validé. Pas de texte posé sur l'image sans contraste.
- Texte blanc + contour noir seulement s'il est gros (labels courts).
- GIF < 5 Mo (Discord) : largeur 600, palette 200 couleurs, sans tramage.

## Ascendrya
- RPG idle pixel art en petite fenêtre de bureau : le héros joue SEUL. Éviter les blagues « encore une partie ».
- « Singerie » = positif (une dinguerie), jamais « le jeu est nul » ni « les joueurs sont mauvais ».
- Validés : 1 Énorme, 2 Ça commence à me brancher, 3 C'est un peu cool, 4 Oh Seigneur (mise à jour),
  5 Keep pushing (à mon héros avant de dormir), Distracted Boyfriend, Deux boutons, Stonks.
- Chaque mème doit NOMMER Ascendrya, et ne jamais dire que le jeu abîme le PC ou est mauvais.
- Refusés : « T'as été mauvais » (message négatif), 5 « encore UNE partie » (pas un idle),
  Cerveau v1 (ne citait pas Ascendrya), This is Fine v1 (« Ascendrya crame le PC »).

## Assets du jeu (dépôt idleproject)
- Le héros est dessiné en couches (corps + casque + cape + arme) : NE PAS utiliser hero_*.png seul (pas de tête).
  Filmer le vrai jeu : `node forge/capture/ascendrya.mjs ../idleproject <dossier> 45 60`
  Écran hors ligne réel : `node forge/capture/ascendrya-horsligne.mjs ../idleproject sortie.png 8`
- Les World Boss (world-boss/*.png, bandes d'images) marchent très bien seuls. Validés : Colosse, Roi des Cendres.
- Écrans du jeu : zoomer sur la partie utile, sinon illisible.

## Sources
- Tenor accessible ; Giphy, imgflip bloqués.
- Modèles classiques : raw.githubusercontent.com/jacebrowning/memegen/main/templates/<id>/

## Vidéos réseaux (TikTok, YouTube Shorts, X)
- Format : MP4 vertical 1080x1920, 7-8 s, texte haut blanc / bas jaune, vraie musique du jeu.
- `node forge/capture/ascendrya-video.mjs ../idleproject templates/ascendrya/video` : films (partie neuve + fin) + musique/sfx (wav, moteur audio du jeu).
- `python3 projets/ascendrya/generer_videos.py` (forge/video.py) : montage ffmpeg.
- Éviter les exposants Unicode (⁸⁰) : la police ne les a pas tous.
