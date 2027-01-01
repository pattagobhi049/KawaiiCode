<div align="center">

<img src="assets/app_icon.png" alt="KawaiiCode Icon" width="104" />

# ♡ KawaiiCode

**A lightweight, minimalist, anime-themed code editor for Linux & Windows.**  
*Built with Python 3 + PySide6 (Qt 6) — zero Electron bloat, 4K character themes, Cloud Friends live coding & real PTY terminal.*

[![Release](https://img.shields.io/badge/Release-v1.0.0-f2a7bc?style=for-the-badge&logo=github&logoColor=white)](https://github.com/pattagobhi049/KawaiiCode/releases/tag/v1.0.0)
[![Python](https://img.shields.io/badge/Python-3.10+-5aa9e6?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![PySide6](https://img.shields.io/badge/UI-PySide6%20Qt6-d97bff?style=for-the-badge&logo=qt&logoColor=white)](https://wiki.qt.io/Qt_for_Python)
[![Platform](https://img.shields.io/badge/Platform-Linux%20%7C%20Windows-a3be8c?style=for-the-badge)](https://github.com/pattagobhi049/KawaiiCode/releases)

<br />

<img src="docs/ui_overview.jpg" alt="KawaiiCode UI Overview" width="100%" />

</div>

---

## ✨ Why KawaiiCode?

- **🎨 Full Character Themes (Not Just Colors)**: Each theme transforms the entire IDE—4K AI-upscaled wallpaper backdrop, rounded character portrait card, rotating character quotes, syntax highlighting, and terminal palette.
- **⚡ Minimalist IDE Layout**: Slim top bar with centered **Quick Jump (`Ctrl+P`)**, 44px **Activity Bar**, breadcrumb path bar, and clickable **Code Minimap**.
- **👥 Cloud Friends (Live Collaborative Coding)**: Host or join a friend's room over LAN, Tailscale, or ngrok—both coders edit the same file in real time with a built-in **Friend Chat**.
- **💻 Real Integrated Terminal (`Ctrl+` `)** & **One-Click Run (`F5`)**: Native Linux `pty` on Linux/Kali and `cmd.exe` on Windows, with auto-runners for Python, JS/TS, Go, C, C++, Rust, and Shell.
- **📸 Local Snapshots & Git**: One-click workspace snapshots (`.kawaii_snapshots/`) + built-in Git stage & commit panel.

---

## 🌸 Character Theme Gallery

> Switch live from the top-right **Theme** dropdown. Add `wallpaper.jpg` + `portrait.jpg` to any folder in `assets/themes/` to enable all 23 characters!

<div align="center">

| 🌼 **Reze · Golden Daisy** | ✨ **Marin Kitagawa · Sparkle** | 👁️ **Makima · Control** |
| :---: | :---: | :---: |
| <img src="assets/themes/reze/wallpaper.jpg" width="260" /> | <img src="assets/themes/marin/wallpaper.jpg" width="260" /> | <img src="assets/themes/makima/wallpaper.jpg" width="260" /> |
| *Warm sunset amber & espresso glass* | *Pastel sakura pink & sparkle* | *Crimson & obsidian focus* |

| ⚔️ **Asuna Yuuki · Flash** | 🥜 **Anya Forger · Waku Waku** | 🍡 **Mitsuri · Love Hashira** |
| :---: | :---: | :---: |
| <img src="assets/themes/asuna-yuuki/asuna%20yuki-%20wallpaper.jpg" width="260" /> | <img src="assets/themes/anya-forger/Anya%20forger-wallpaper.jpg" width="260" /> | <img src="assets/themes/mitsuri-kanroji/mitsuri-wallpaper.jpg" width="260" /> |
| *Sakura-crimson speed* | *Cozy waku-waku pastel* | *Sweet sakura & matcha* |

</div>

---

## 🚀 Quick Install

### 🪟 Windows (Recommended)
1. Download **`KawaiiCode-Setup.exe`** from [**Releases (v1.0.0)**](https://github.com/pattagobhi049/KawaiiCode/releases/tag/v1.0.0).
2. Run the installer (no admin UAC required) and launch **KawaiiCode** from your Start Menu or Desktop!

Or run from source:
```powershell
git clone https://github.com/pattagobhi049/KawaiiCode.git
cd KawaiiCode
pip install -r requirements.txt
python main.py
```

### 🐧 Linux (Kali / Debian / Ubuntu)
```bash
git clone https://github.com/pattagobhi049/KawaiiCode.git
cd KawaiiCode
bash install_kali.sh
python3 ~/KawaiiCode/main.py
```
`install_kali.sh` installs dependencies and registers **KawaiiCode** in your Application Menu with its custom squircle icon.

---

## 👥 Using Cloud Friends (Live Coding)

1. Click the **`👥` Cloud Friends** icon on the left Activity Bar.
2. **Host**: Enter your nickname and click **Host Room** (`IP:5566` copies to clipboard).
3. **Friend**: Enter your nickname + host's `IP:5566` and click **Join**.
4. Type together on the same file in real time and chat in the sidebar!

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
├── collab.py          # Cloud Friends live collaborative coding + chat
├── editor.py          # CodeEditor with line numbers, auto-indent, brackets & autocomplete
├── highlighter.py     # Multi-language syntax highlighter
├── minimap.py         # Clickable code minimap
├── terminal.py        # Real PTY terminal (Linux) / QProcess shell (Windows)
├── themes.py          # 23 character theme definitions & QSS stylesheet engine
├── install_kali.sh    # Linux/Kali installer & .desktop entry creator
├── installer.iss      # Windows Inno Setup installer script
├── requirements.txt   # Python dependencies
├── docs/              # README showcase media
└── assets/themes/     # 4K AI-upscaled character wallpapers & portraits
```

<div align="center">

Made with ♡ for anime & Linux lovers · **[Download v1.0.0](https://github.com/pattagobhi049/KawaiiCode/releases/tag/v1.0.0)**

</div>
