# memeLab

Atelier à mèmes (images et GIF), fait en Python avec Pillow.

```
forge/forge.py        ← l'outil : bandeau() style imgflip, cases() pour les modèles classiques
templates/sylvain/    ← GIF de réaction (Tenor)
templates/classiques/ ← modèles connus + zones de texte (.yml, projet memegen)
projets/<projet>/     ← generer.py, valides/, a_valider/
NOTES.md              ← ce qui marche / ce qui est validé ou refusé
```

Générer : `pip install pillow pyyaml` puis `python3 projets/ascendrya/generer.py`
