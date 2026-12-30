# How this profile works

`README.md` in the main folder is the profile page. Every picture on it is a file in `assets/`, so the page does not depend on any outside widget service.

| To change | Do this |
| --- | --- |
| Text on the page | Edit `README.md` |
| Text inside the header, cards, skills or timeline | Edit the lists in `scripts/art.py`, then run `pip install fonttools brotli` and `python scripts/art.py`. Update the matching `alt` text in `README.md` |
| Contribution range and language bars | Nothing. `.github/workflows/profile.yml` redraws them every night |
| Refresh them now | Actions tab, "Refresh profile pictures", Run workflow |

If GitHub's data cannot be read one night, the last good pictures stay in place.

Fonts are Saira and Schibsted Grotesk (SIL Open Font License). Logos are from [Simple Icons](https://simpleicons.org) (CC0). The snake is drawn by [Platane/snk](https://github.com/Platane/snk).
