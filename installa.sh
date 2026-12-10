#!/bin/bash
# Sgr A* in 3D 1.9 - installazione come script (senza compilare). (c) 2026 Edoardo Battistel
set -e
# il salvaschermo in ascolto usa l'eseguibile: va fermato prima di sostituirlo
pkill -f "BucoNero3D --salvaschermo" 2>/dev/null || true
pkill -f "buco_nero_3d.py --salvaschermo" 2>/dev/null || true
sleep 1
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
# salvaschermo: parte da solo a ogni accesso, e subito adesso
mkdir -p "$HOME/.config/autostart"
cat > "$HOME/.config/autostart/buconero3d-salvaschermo.desktop" <<DESK
[Desktop Entry]
Type=Application
Name=Sgr A* in 3D - salvaschermo
Comment=Mostra Sgr A* a schermo intero dopo qualche minuto senza mouse e tastiera
Exec=$HOME/.local/bin/BucoNero3D --salvaschermo
Icon=$HOME/.local/share/icons/buco_nero_3d.png
Terminal=false
NoDisplay=true
X-GNOME-Autostart-enabled=true
DESK
cat > "$HOME/.local/share/applications/buconero3d-salvaschermo-prova.desktop" <<DESK
[Desktop Entry]
Type=Application
Name=Sgr A* in 3D - prova del salvaschermo
Comment=Mostra subito il salvaschermo (si chiude muovendo il mouse)
Exec=$HOME/.local/bin/BucoNero3D --salvaschermo-ora
Icon=$HOME/.local/share/icons/buco_nero_3d.png
Terminal=false
Categories=Education;Science;Astronomy;
DESK
nohup "$HOME/.local/bin/BucoNero3D" --salvaschermo >/dev/null 2>&1 &
# pagina per lo sfondo animato (Hidamari)
"$HOME/.local/bin/BucoNero3D" --esporta-sfondo
RIT=$(gsettings get org.gnome.desktop.session idle-delay 2>/dev/null | awk '{print $2}')
echo "Salvaschermo attivo: parte dopo qualche minuto senza mouse e tastiera (GNOME spegne lo schermo dopo ${RIT:-?} secondi)."
echo "Per cambiare i minuti: BucoNero3D --minuti 3   (poi esci e rientra, oppure riavvia con: pkill -f 'BucoNero3D --salvaschermo'; BucoNero3D --salvaschermo &)"
echo "Per toglierlo: rm ~/.config/autostart/buconero3d-salvaschermo.desktop"
echo "Installato. Avvio dal menu (Sgr A* in 3D) o con: BucoNero3D   (prova: BucoNero3D --autotest)"
