<p align="center"><img src="buco_nero_3d.png" width="128" alt="Sgr A* in 3D icon"></p>

# Sgr A* in 3D

*The black hole at the centre of the Milky Way in 3D, to true scale*

A 3D model of Sgr A* and its surroundings to true scale: the orbits of 39 S stars (Gillessen et al. 2017), the shadow, the Kerr horizon and ergosphere, the innermost stable orbit, hot gas and the GRAVITY hot spot. Time runs from 0.1 s/s to 4 years/s and the zoom goes from 0.12 to 80,000 AU, with a ruler and comparisons (Earth's orbit, Neptune, a light-day). It is a single HTML page with a 2D canvas and no libraries: it also works on its own with a double click.

## Features

* `web/index.html` works standalone in any browser (also `sgr_a_3d.html`)
* `buco_nero_3d.py` serves it locally (Python standard library only) and opens it as an app window in Chrome/Chromium
* Black-hole spin slider (as a hypothesis), arrow keys to move

> **Language note.** The interface is in **Italian** (large, adjustable text); plots, PDF/PNG cards and scientific output are in **English**. Code comments are in Italian. The original Italian guide is [`LEGGIMI.txt`](LEGGIMI.txt).

**Version:** 1.6 (2026-11-22). **Status:** Stable: built and installed.

## Quick start

Requirements: Python 3.10+ (tested with Python 3.14 on Ubuntu) with `tkinter` (Ubuntu: `sudo apt install python3-tk`).

```bash
git clone https://github.com/EDOKILLER/sgr-a-star-3d.git
cd sgr-a-star-3d
python3 -m pip install -r requirements.txt

python3 buco_nero_3d.py --autotest
xdg-open web/index.html                  # or just open the page
python3 buco_nero_3d.py        # opens the window
```

### Standalone executable

`bash crea_eseguibile_ubuntu.sh` builds a single-file executable with PyInstaller in a temporary virtual environment, runs the self-test, and adds the program with its icon to the application menu and the desktop (first time on GNOME: right-click → *Allow launching*). `installa.sh` installs it as a script instead, without compiling.

The build scripts were written for the author's machine: check the paths at the top before running them.

## Data sources and acknowledgements

Orbital elements of the S stars are taken from Gillessen et al. 2017, ApJ 837, 30; the GRAVITY hot spot from GRAVITY Collaboration 2018, A&A 618, L10.

This project is independent and not endorsed by any of these institutions.

## License

Code: [BSD 3-Clause](LICENSE) © 2026 Edoardo Battistel. You can use, modify and redistribute it, also commercially, as long as you keep the copyright notice; the author's name may not be used to promote derived works without permission. If you use it in research, see [`CITATION.cff`](CITATION.cff).

---
Part of a series of astronomy programs by Edoardo Battistel — see also [X-rays from Black Holes](https://github.com/EDOKILLER/x-rays-from-black-holes) and the other repositories on [this profile](https://github.com/EDOKILLER?tab=repositories).
