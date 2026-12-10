# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Educational resources for teaching computer science to CM1/CM2 students (cycle 3, ages 9-11) at École Sainte-Anne, school year 2026-2027 (« une année tournée vers l'Histoire »). The project contains:

- **The class website** (`site/`, Docusaurus) — `ecole-sainte-anne.locki.io`, two voices (child / adult), zero external requests
- **Python generators** (`generer_*.py`, repo root) that build everything the site shows: Excel/ODT worksheets, Kahoot import files, Scratch bricks and sprites, maps, videos
- **Curriculum documents** (`programme.md`, `programme-2026-2027.md`) aligned with French national education standards

The method behind the generators, the Kahoot technique and the architecture decisions live in the airlock shelf, not here: `~/.claude/locki/docs/informatique-ecole/` (§6 runtime, §7 deployment, §8 crosscutting concepts, §9 decisions, §12 glossary). Read it before changing a generator.

## Commands

Dependencies are managed with **poetry** (never a raw `pip install`): `poetry install`, then `poetry run python <script>`.
System tools used by the generators: `rsvg-convert` (librsvg), `ffmpeg`, `/usr/bin/curl`.

```bash
# Worksheets and quizzes (output to the repo root, gitignored — regenerate, don't commit)
poetry run python generer_chasse.py              # chasse_au_tresor.xlsx
poetry run python labyrinthe_mult.py             # labyrinthe_multiplications.xlsx
poetry run python generer_kahoot_ordinateur.py   # kahoot_ordinateur.xlsx (Kahoot import format)
poetry run python generer_kahoot_scratch.py      # kahoot_scratch.xlsx

# Site artifacts (output to site/static/, committed)
poetry run python generer_briques_scratch.py     # Scratch bricks and programs as SVG
poetry run python generer_sprite_goeland.py      # the seagull sprite (.sprite3 + SVG costumes)
poetry run python generer_carte_cap_sizun.py     # blank OSM map (fetches Overpass; or pass a cached extract)
poetry run python generer_survol_cap_sizun.py    # IGN aerial flyover video (tiles cached in project/cache/)
poetry run python generer_making_of_cap_sizun.py [--voix]   # making-of video; voice recorded with enregistrer_voix_making_of.sh

# Site
cd site && npm start                      # live, child view (add: -- --locale fr-adulte)
cd site && npm run build && npm run serve # both views, as deployed
```

## Architecture

- `site/` — Docusaurus. `docs/activites/` (activity sheets), `docs/ressources/` (references, incl. « Les briques Scratch »), `docs/programme/`, `src/pages/` (home with the « À la une » box, `a-la-une.md`, `vie-privee.md`), `static/` (img, video, scratch, fonts), `i18n/fr-adulte/` (adult versions of 6 pages).
- Generators at the repo root, one per artifact. `generer_making_of_cap_sizun.py` imports the brick and sprite generators (a deliberate exception to the standalone rule, so the video draws exactly the site's bricks).
- `project/` — gitignored (the GitHub repo is public): caches, drafts, voice takes, answer keys, Kahoot question images.

## Key Conventions

- Content is in French — all user-facing text, comments, and documentation must remain in French.
- Excel formulas use semicolons (`;`) as separators for LibreOffice Calc compatibility (French locale), not commas.
- **Zero external requests** from the site: fonts self-hosted, images/maps/videos downloaded once by a generator and served from `static/`. No CDN, no live tiles, no embedded player that phones home.
- **Two voices**: write the child page first (`site/docs/...`); add an adult version under `site/i18n/fr-adulte/...` only when adults need a different reading. A page without one falls back to the child's.
- **Colour is never the only signal** (the operator confuses orange with red): pair it with a name, a shape or a label.
- **The answer comes after the question**: blank maps carry no names; corrections sit at the end of a sheet under a warning; Kahoot images never give the answer.
- **Credit every borrowed asset where it is shown** (OSM ODbL, IGN Licence Ouverte, Wikimedia Commons CC BY-SA with author). Synthetic macOS voices are not publishable (licence) — narration is the teacher's own voice.
- Pupils' work: written parental consent, first name only.

## Git and deployment

- Two remotes: `yggdrasil` (the forge — the history, push first) and `github` (deploy). A push to `main` touching `site/**` deploys to GitHub Pages (`.github/workflows/deploy.yml`, Node 24 actions); follow it with `gh run watch`.
- Commits go through the commit door (`~/.claude/scripts/commit-door.sh -F <msg> -- <paths>`), naming only their paths. Poetic French commit messages, signed « Vaettir Agents + HITL jnxmas » with no address trailer.
- `*.xlsx` and `/project/` are gitignored on purpose.
