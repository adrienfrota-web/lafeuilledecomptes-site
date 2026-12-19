# LaFeuilleDeComptes — site vitrine
Site statique généré par `build.py` (Python + Pillow). Les achats se font sur la boutique Etsy.

- Infos légales facultatives : `config.json` (une ligne vide n'est pas affichée).
- E-mail de contact : secret GitHub `SITE_CONTACT_EMAIL` (jamais écrit dans le dépôt).
- Génération locale : `SITE_BASE_URL=https://… SITE_CONTACT_EMAIL=… python build.py`
- Déploiement : GitHub Pages via `.github/workflows/pages.yml` (Settings → Pages → Source : GitHub Actions).
