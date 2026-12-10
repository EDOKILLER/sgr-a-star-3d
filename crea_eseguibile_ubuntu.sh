#!/bin/bash
# Sgr A* in 3D 1.5 - eseguibile con PyInstaller (Ubuntu)
# 1) autotest dello script  2) compilazione  3) autotest dell'eseguibile  4) installazione
# Usa il venv ~/Claude/Astropy/venv_compila (PyInstaller). Il programma usa solo la libreria
# standard di Python: l'eseguibile e' piccolo.  (c) 2026 Edoardo Battistel
set -e
QUI="$(cd "$(dirname "$0")" && pwd)"
PY="$HOME/Claude/Astropy/venv_compila/bin/python"
cd "$QUI"
[ -x "$PY" ] || { echo "Manca $PY"; exit 1; }

echo "== 1/4 Autotest dello script =="
"$PY" buco_nero_3d.py --autotest

echo "== 2/4 Compilazione =="
rm -rf build dist BucoNero3D.spec
"$PY" -m PyInstaller --noconfirm --clean --onefile --name BucoNero3D \
  --add-data "web:web" \
  --exclude-module numpy --exclude-module scipy --exclude-module matplotlib --exclude-module PIL \
  --exclude-module astropy --exclude-module healpy --exclude-module lal --exclude-module h5py \
  --exclude-module sklearn --exclude-module tkinter --exclude-module gi \
  buco_nero_3d.py

echo "== 3/4 Autotest dell'eseguibile =="
./dist/BucoNero3D --autotest

echo "== 4/4 Installazione =="
DEST="$HOME/.local/share/buco_nero_3d"
mkdir -p "$DEST" "$HOME/.local/bin" "$HOME/.local/share/icons" "$HOME/.local/share/applications"
cp dist/BucoNero3D "$DEST/BucoNero3D"
cp buco_nero_3d.png "$HOME/.local/share/icons/buco_nero_3d.png"
rm -f "$HOME/.local/bin/BucoNero3D"
ln -s "$DEST/BucoNero3D" "$HOME/.local/bin/BucoNero3D"
DESK="[Desktop Entry]
Type=Application
Name=Sgr A* in 3D
Comment=Il buco nero al centro della Galassia, le stelle S e il gas caldo in scala vera
Exec=$HOME/.local/bin/BucoNero3D
Icon=$HOME/.local/share/icons/buco_nero_3d.png
Terminal=false
Categories=Education;Science;Astronomy;
StartupWMClass=BucoNero3D
StartupNotify=false"
echo "$DESK" > "$HOME/.local/share/applications/buconero3d.desktop"
SCRIVANIA="$(xdg-user-dir DESKTOP 2>/dev/null || echo "$HOME/Scrivania")"
if [ -d "$SCRIVANIA" ]; then
  echo "$DESK" > "$SCRIVANIA/buconero3d.desktop"
  chmod +x "$SCRIVANIA/buconero3d.desktop"
  gio set "$SCRIVANIA/buconero3d.desktop" metadata::trusted true 2>/dev/null || true
fi
update-desktop-database "$HOME/.local/share/applications" 2>/dev/null || true
ls -lh "$DEST/BucoNero3D"
echo "Fatto: eseguibile installato. Avvio dal menu (Sgr A* in 3D) o con: BucoNero3D"
