# ♡ KawaiiCode

A lightweight, minimalist, anime-themed personal code editor for **Linux (Kali / Debian / Ubuntu)** and **Windows**, built with **Python 3 + PySide6 (Qt 6)**.

Designed for speed, low RAM usage, and full character-driven aesthetics—featuring translucent frosted panels over **4K AI-upscaled** anime wallpapers, matching syntax highlighting, character portrait cards, and a real integrated terminal.

---

## ✨ Features

- **Minimalist IDE Layout**
  - Slim top bar with centered **Quick Jump (`Ctrl+P`)** search pill
  - **44px Activity Bar**: Explorer, Global Search in Files, Git Source Control, Local Snapshots/Backups, **Cloud Friends (Live Collaborative Coding + Chat)**, and Character Theme Studio
  - Breadcrumb navigation (`workspace › file.py`) & clickable **Code Minimap**
- **Multi-Language Editor & Runner (`F5`)**
  - Line numbers, active-line highlight, auto-indent, smart bracket/quote pairing, and keyword/word autocomplete
  - Syntax highlighting for **Python, JavaScript/TypeScript, C/C++, Rust, Go, Bash, HTML/CSS, SQL, JSON, YAML, TOML, and Markdown**
  - One-click **Run (`F5`)** for Python, Shell, Node.js, Go, C, C++, and Rust
- **Real Integrated Terminal (`Ctrl+` `)**
  - Uses a native Linux PTY (`pty.openpty()`) on Linux and `cmd.exe` on Windows
- **Full Anime Character Themes**
  - Each theme transforms the entire editor: 4K wallpaper backdrop, character portrait card, rotating character quotes, syntax colors, and terminal palette.
  - Ready-to-use themes include **Reze**, **Marin Kitagawa**, **Makima**, **Anya Forger**, **Asuna Yuuki**, **Chika Fujiwara**, **Esdeath**, **Hinata Hyuga**, **Hitori "Bocchi" Goto**, **Kaguya Shinomiya**, **Kanna Kamui**, **Mai Sakurajima**, **Megumin**, **Mitsuri Kanroji**, **Rem**, and more (add `wallpaper.jpg` + `portrait.jpg` to any folder in `assets/themes/` to enable more!).

---

## 🚀 Installation

### Windows
1. Download and run **`KawaiiCode-Setup.exe`** from Releases (no admin UAC required).
2. Or run from source:
   ```powershell
   pip install -r requirements.txt
   python main.py
   ```

### Linux (Kali / Debian / Ubuntu)
```bash
git clone https://github.com/pattagobhi049/KawaiiCode.git
cd KawaiiCode
bash install_kali.sh
python3 ~/KawaiiCode/main.py
```
`install_kali.sh` also adds **KawaiiCode** to your Linux Application Menu.

---

## ⌨️ Keyboard Shortcuts

| Shortcut | Action |
|---|---|
| `Ctrl+P` / `Ctrl+K` | Quick Open file jump |
| `Ctrl+B` | Toggle sidebar |
| `Ctrl+` ` | Toggle integrated terminal |
| `Ctrl+F` | Find in current file |
| `Ctrl+N` / `Ctrl+O` / `Ctrl+S` | New / Open / Save file |
| `F5` | Save & Run current file |

---

## 📁 Project Structure

```text
KawaiiCode/
├── main.py            # Main IDE window, Activity Bar, Quick Palette, Git & Snapshots
├── editor.py          # CodeEditor with line numbers, auto-indent, brackets & autocomplete
├── highlighter.py     # Multi-language syntax highlighter
├── minimap.py         # Clickable code minimap
├── terminal.py        # Real PTY terminal (Linux) / QProcess shell (Windows)
├── themes.py          # Full character theme definitions & QSS stylesheet engine
├── install_kali.sh    # Linux/Kali installer & .desktop entry creator
├── installer.iss      # Windows Inno Setup installer script
├── requirements.txt   # Python dependencies
└── assets/themes/     # Character wallpapers & portraits
```
