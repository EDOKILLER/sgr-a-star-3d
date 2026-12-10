#!/bin/bash
# Sgr A* in 3D 1.4 - installazione come script (senza compilare). (c) 2026 Edoardo Battistel
set -e
QUI="$(cd "$(dirname "$0")" && pwd)"
DEST="$HOME/.local/share/buco_nero_3d"
mkdir -p "$DEST/web" "$HOME/.local/bin" "$HOME/.local/share/icons" "$HOME/.local/share/applications"
cp "$QUI/buco_nero_3d.py" "$DEST/"
cp "$QUI/web/index.html" "$DEST/web/"
cp "$QUI/buco_nero_3d.png" "$HOME/.local/share/icons/buco_nero_3d.png"
rm -f "$HOME/.local/bin/BucoNero3D"
cat > "$HOME/.local/bin/BucoNero3D" <<SH
#!/bin/bash
exec python3 "$DEST/buco_nero_3d.py" "\$@"
SH
chmod +x "$HOME/.local/bin/BucoNero3D"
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
echo "Installato. Avvio dal menu (Sgr A* in 3D) o con: BucoNero3D   (prova: BucoNero3D --autotest)"
