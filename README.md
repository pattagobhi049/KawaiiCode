<div align="center">

<img src="assets/app_icon.png" alt="KawaiiCode Icon" width="104" />

# ♡ KawaiiCode

**A lightweight, minimalist, anime-themed code editor for Linux & Windows.**  
*Built with Python 3 + PySide6 (Qt 6) — zero Electron bloat, custom character themes, Online Cloud Friends live coding & real PTY terminal.*

[![Release](https://img.shields.io/badge/Release-v1.0.0-f2a7bc?style=for-the-badge&logo=github&logoColor=white)](https://github.com/pattagobhi049/KawaiiCode/releases/tag/v1.0.0)
[![Python](https://img.shields.io/badge/Python-3.10+-5aa9e6?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![PySide6](https://img.shields.io/badge/UI-PySide6%20Qt6-d97bff?style=for-the-badge&logo=qt&logoColor=white)](https://wiki.qt.io/Qt_for_Python)
[![Platform](https://img.shields.io/badge/Platform-Linux%20%7C%20Windows-a3be8c?style=for-the-badge)](https://github.com/pattagobhi049/KawaiiCode/releases)

<br />

<img src="docs/ui_overview.png" alt="KawaiiCode Real UI Screenshot" width="100%" />

</div>

---

## ✨ Features

- **⚡ Minimalist IDE Layout**: Slim top bar with centered **Quick Jump (`Ctrl+P`)**, 44px **Activity Bar**, breadcrumb bar, and clickable **Code Minimap**.
- **🌐 Online Cloud Friends (Live Collaborative Coding)**: Create an online Room Code (`kawaii-XXXX-XXXX`) and code together with a friend anywhere in the world over HTTPS—zero port-forwarding required, with built-in **Friend Chat**.
- **Full Character Themes**: **23 AI-generated 16:9 anime character themes** included right out of the box (auto-selects the newest widescreen wallpaper & portrait from `assets/themes/<character>/`), paired with **MingCute Line** rounded minimalist icons tinted dynamically to match each theme.
- **💻 Real Integrated Terminal (`Ctrl+` `)** & **One-Click Run (`F5`)**: Native Linux `pty` on Linux/Kali and `cmd.exe` on Windows, with auto-runners for Python, JS/TS, Go, C, C++, Rust, and Shell.
- **📸 Local Snapshots & Git**: One-click workspace snapshots (`.kawaii_snapshots/`) + built-in Git stage & commit panel.

---

## 🌐 Online Cloud Friends (Live Coding)

<div align="center">
<img src="docs/ui_cloud_friends.png" alt="KawaiiCode Cloud Friends Panel" width="85%" />
</div>

1. Click the **Cloud Friends** (two-people) icon on the left Activity Bar.
2. **Host**: Enter your nickname and click **Create Online Room** (your Room Code copies to clipboard automatically).
3. **Friend** *(anywhere on the internet)*: Enter their nickname, paste the Room Code, and click **Join**.
4. Both coders edit the same file in real time and chat right in the sidebar!

---

## 🚀 Quick Install

### 🪟 Windows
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

---

## 🎨 Adding Custom Character Themes

All **23 AI-generated character themes** are bundled in `assets/themes/`. You can drop any new image inside a folder and KawaiiCode automatically picks the newest widescreen image (`width > height`) for the wallpaper and portrait (`height >= width`) for the card:
```text
assets/themes/
├── reze/
│   ├── wallpaper.jpg
│   └── portrait.png
├── marin/
│   ├── wallpaper.jpg
│   └── portrait.jpg
└── makima/
    ├── wallpaper.jpg
    └── portrait.jpg
```
Supported character folders in [themes.py](themes.py): `reze`, `marin`, `makima`, `nezuko-kamado`, `anya-forger`, `kanna-kamui`, `chika-fujiwara`, `yuki-itose`, `hitori-bocchi-goto`, `hinata-hyuga`, `mai-sakurajima`, `asuna-yuuki`, `kaguya-shinomiya`, `zero-two`, `tsunade`, `rangiku-matsumoto`, `esdeath`, `yor-forger`, `rem`, `megumin`, `mitsuri-kanroji`, `shinobu-kocho`, `nico-robin`.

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

<div align="center">

Made with ♡ · **[Download v1.0.0](https://github.com/pattagobhi049/KawaiiCode/releases/tag/v1.0.0)**

</div>
