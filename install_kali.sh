#!/usr/bin/env bash
set -e

APP_DIR="$HOME/KawaiiCode"
SRC_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "Installing KawaiiCode dependencies..."
sudo apt update
sudo apt install -y python3 python3-pip python3-venv python-is-python3

if ! python3 -c "import PySide6" 2>/dev/null; then
    sudo apt install -y python3-pyside6.qtcore python3-pyside6.qtgui python3-pyside6.qtwidgets || \
        pip3 install --break-system-packages PySide6
fi

if [ "$SRC_DIR" != "$APP_DIR" ]; then
    rm -rf "$APP_DIR"
    cp -r "$SRC_DIR" "$APP_DIR"
fi

chmod +x "$APP_DIR/main.py" "$APP_DIR/install_kali.sh"

mkdir -p "$HOME/.local/share/applications"
rm -f "$HOME/.local/share/applications/pookie-code.desktop" "$HOME/.local/share/applications/patta-code.desktop"
cat << EOF > "$HOME/.local/share/applications/kawaii-code.desktop"
[Desktop Entry]
Name=KawaiiCode
Comment=Lightweight anime-themed code editor for Linux & Windows
Exec=python3 $APP_DIR/main.py
Icon=$APP_DIR/assets/themes/reze/portrait.png
Terminal=false
Type=Application
Categories=Development;IDE;
EOF

echo "Done! Launch KawaiiCode from your App Menu or run: python3 $APP_DIR/main.py"
