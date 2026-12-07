# Video Downloader GUI (`yt-dlp-gui`)

A Python-based portable Windows GUI front-end wrapper for the popular audio and video downloader **[yt-dlp](https://github.com/yt-dlp/yt-dlp)**.

> **Powered by yt-dlp**  
> This project is a standalone UI/UX front-end created and maintained by **[@empathizer101](https://github.com/empathizer101)** (`https://github.com/empathizer101/yt-dlp-gui`).  
> All core media extraction, format parsing, and downloading are powered by upstream **[yt-dlp/yt-dlp](https://github.com/yt-dlp/yt-dlp)** alongside **FFmpeg** and **QuickJS-NG**.

---

## Features

- **Streamlined Arctic & Deep Navy UI (v1.3.1)**: Clean front screen (`#EBF0F6`, `#98CCD3`, `#364E68`, `#132238`) with URL input, live **Session Link Status Indicator & Color Code Legend** (Dark Green when already downloaded this session), Download Mode selector, Active Settings bar, Action controls, live progress bar, and verbose console log — keeping advanced technical options organized in a dedicated tabbed **⚙ Settings** dialog (`Ctrl+,`) and menu bar.
- **Duplicate / Overwrite Guard**: Pre-checks the resolved output filename before starting and prompts to **Overwrite**, **Duplicate (`Name (1).ext`)**, or **Cancel** if the file already exists.
- **Step-by-Step Cookies / Login Guide & Actionable Auth Popups**: Built-in tutorial (`Help -> Cookies & Login Setup Guide...` / `Settings -> Auth & Network`) covering `Browser: Firefox` vs. Windows Chrome/Edge DPAPI locks and safe Incognito `cookies.txt` export, plus direct buttons from auth error popups.
- **2K / 4K / 1080p MP4 & MKV Video Presets**: High-resolution stream selection and automatic FFmpeg merging/remuxing.
- **Music & Audio-Only Modes**: Best-quality MP3 (`320k / VBR 0`), M4A/AAC, FLAC lossless, WAV, and original audio streams with embedded cover art & metadata.
- **Full Playlist Support**: Dedicated playlist presets or universal `--yes-playlist` toggle organizing items into `<Output Folder>/<Playlist Name>/`.
- **Subtitles & Thumbnails**: Embed English (`en.*,en`) or custom subtitles by default (toggleable anytime), export `.srt` subtitle files, embed cover artwork, and save `.png` thumbnails alongside videos.
- **Twitter/X (`x.com`), Bilibili & 1,740+ Sites**: Built-in **Cookies (Auth)** selector supporting Chrome, Edge, Firefox, Brave, Opera, Vivaldi (`--cookies-from-browser`) or Netscape `cookies.txt` files (`--cookies`), plus a searchable **Supported Sites Explorer**.
- **YouTube CDN & IPv6 Stall Mitigation**: Default **Recommended (Force IPv4 + Chunked CDN)** mode (`-4`, `2M` chunking, `4x` fragments, exponential retry backoff) plus **YouTube Anti-Stall HLS** mode and live 2-timeout automatic fallback.
- **Built-in Updaters & Self-Diagnostics**: One-click **Update yt-dlp** and **Update FFmpeg** (`yt-dlp/FFmpeg-Builds` `win64-gpl.zip`) plus startup/on-demand **Self-Diagnostic** health checks.
- **Portable Configuration & Quick-Start Guide**: Non-destructive `yt-dlp.conf` editor, persistent `gui-settings.json`, `HOW_TO_USE.txt` (`F1`), and `CHANGELOG.md`.

---

## Quick Start (Running from Source)

1. Ensure **Python 3.10+** (with Tkinter) is installed on Windows 10/11.
2. Place the following portable binaries in the repository folder (excluded from Git due to file size):
   - `yt-dlp.exe` from [yt-dlp Releases](https://github.com/yt-dlp/yt-dlp/releases)
   - `ffmpeg/ffmpeg.exe` & `ffmpeg/ffprobe.exe` from [yt-dlp/FFmpeg-Builds](https://github.com/yt-dlp/FFmpeg-Builds/releases)
   - `ffmpeg/qjs.exe` from [QuickJS-NG Releases](https://github.com/quickjs-ng/quickjs/releases) (for YouTube `yt-dlp-ejs` challenges)
3. Run the GUI:
   ```powershell
   python yt-dlp-gui.py
   ```

---

## Building a Portable `.exe`

```powershell
pip install pyinstaller
python -m PyInstaller --workpath build_v1.3.1 --distpath dist_v1.3.1 --noconfirm yt-dlp-gui.spec
```

Then copy `HOW_TO_USE.txt`, `CHANGELOG.md`, `README.md`, and `yt-dlp.conf` alongside `dist_v1.3.1\yt-dlp-gui.exe`.

---

## Credits & Dependencies

| Component | Role | Project Link |
| :--- | :--- | :--- |
| **@empathizer101** | GUI Design, UX Rework & Wrapper | [empathizer101/yt-dlp-gui](https://github.com/empathizer101/yt-dlp-gui) |
| **yt-dlp** | Core Media Extraction & Downloader Engine | [yt-dlp/yt-dlp](https://github.com/yt-dlp/yt-dlp) |
| **FFmpeg & FFprobe** | Stream Merging, Transcoding & Embedding | [yt-dlp/FFmpeg-Builds](https://github.com/yt-dlp/FFmpeg-Builds) / [ffmpeg.org](https://ffmpeg.org) |
| **QuickJS-NG** | JavaScript Runtime for YouTube EJS | [quickjs-ng/quickjs](https://github.com/quickjs-ng/quickjs) |
| **Python & Tkinter** | Cross-platform GUI Runtime | [python.org](https://www.python.org) |
| **PyInstaller** | Portable Windows Executable Bundler | [pyinstaller.org](https://pyinstaller.org) |

---

## License

Released under the [MIT License](LICENSE).
