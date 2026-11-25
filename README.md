<p align="center"><img src="buco_nero_3d.png" width="128" alt="Sgr A* in 3D icon"></p>

# Sgr A* in 3D

*The black hole at the centre of the Milky Way in 3D, to true scale*

A 3D model of Sgr A* and its surroundings to true scale: the orbits of 39 S stars (Gillessen et al. 2017), the shadow, the Kerr horizon and ergosphere, the innermost stable orbit, hot gas and the GRAVITY hot spot. Time runs from 0.1 s/s to 100 years/s and the zoom goes from 0.03 to 80,000 AU, with a ruler and comparisons (Earth's orbit, Neptune, a light-day). Stars are drawn with their black-body colour and true radius (Habibi et al. 2017 where measured). An optional thin accretion disc is ray-traced through Schwarzschild light bending on the GPU (Doppler boosting and gravitational redshift included). It is a single HTML page (2D canvas + WebGL, no libraries): it also works on its own with a double click. It also works as a **screensaver** (GNOME) and as an **animated desktop wallpaper** (Hidamari on Ubuntu, Lively Wallpaper on Windows).

## Features

* `web/index.html` works standalone in any browser (also `sgr_a_3d.html`)
* `buco_nero_3d.py` serves it locally (Python standard library only) and opens it as an app window in Chrome/Chromium
* Black-hole spin slider (as a hypothesis); up/down arrows zoom towards the point looked at, left/right move sideways, double click on Sgr A* or a star to orbit around it
* Thin disc with gravitational lensing (*Edge-on disc* / *Face-on disc* views), as in NASA Goddard's 2019 visualisation (not what Sgr A* actually looks like: its flow is faint and puffy)
* Realistic stars: black-body colour, true radius, limb darkening, tidal-disruption radius in the info panel
* Screensaver: `buco_nero_3d.py --salvaschermo` (started at login) asks GNOME for the idle time (`org.gnome.Mutter.IdleMonitor`) and shows a simplified scene full screen in Chromium kiosk mode; `--minuti N`, `--salvaschermo-ora`
* Animated wallpaper: `buco_nero_3d.py --esporta-sfondo` writes a simplified, self-running page for Hidamari (Ubuntu) or Lively Wallpaper (Windows)

> **Language note.** The interface is in **Italian** (large, adjustable text); plots, PDF/PNG cards and scientific output are in **English**. Code comments are in Italian. The original Italian guide is [`LEGGIMI.txt`](LEGGIMI.txt).

**Version:** 1.9 (2026-11-25). **Status:** Stable: built and installed; screensaver tested on Ubuntu (GNOME, Wayland).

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

Orbital elements of the S stars are taken from Gillessen et al. 2017, ApJ 837, 30; the GRAVITY hot spot from GRAVITY Collaboration 2018, A&A 618, L10. Stellar parameters (temperature, radius, mass, luminosity, v sin i) of S1, S2, S4, S6, S8, S9 and S12 from Habibi et al. 2017, ApJ 847, 120. Black-body colours from M. Charity, *What color is a blackbody?* The lensed-disc view is inspired by the NASA Goddard visualisation by J. Schnittman (2019).

This project is independent and not endorsed by any of these institutions.

## License

Code: [BSD 3-Clause](LICENSE) © 2026 Edoardo Battistel. You can use, modify and redistribute it, also commercially, as long as you keep the copyright notice; the author's name may not be used to promote derived works without permission. If you use it in research, see [`CITATION.cff`](CITATION.cff).

---
Part of a series of astronomy programs by Edoardo Battistel — see also [X-rays from Black Holes](https://github.com/EDOKILLER/x-rays-from-black-holes) and the other repositories on [this profile](https://github.com/EDOKILLER?tab=repositories).
