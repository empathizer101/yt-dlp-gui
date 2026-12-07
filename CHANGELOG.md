# Changelog - Video Downloader GUI (`yt-dlp-gui`)

All notable changes to the **yt-dlp-gui** project and portable Windows builds are documented in this file.

> **Build Versioning Policy**: Every new build outputs to its own versioned folders (e.g., `build_v1.2.0/`, `dist_v1.2.0/`, `build_v1.2.1/`, `dist_v1.2.1/`, `build_v1.2.2/`, `dist_v1.2.2/`, `build_v1.2.3/`, `dist_v1.2.3/`, `build_v1.2.4/`, `dist_v1.2.4/`, `build_v1.2.5/`, `dist_v1.2.5/`, `build_v1.3.0/`, `dist_v1.3.0/`, `build_v1.3.1/`, `dist_v1.3.1/`) so existing `build/` and `dist/` outputs are never overwritten.

---

## [v1.3.1] - 2026-12-07

### Added & Improved
- **Session URL Download Status Indicator & Color Code Legend**:
  - Added a live **Link Status** badge + **Color Code Legend** directly under **Video / Playlist URL** that colors the URL box and updates automatically as you paste or edit links:
    - **Blue (`#1D5FA7`)**: New link (not downloaded yet during this session).
    - **Amber (`#B45309`)**: Currently downloading.
    - **Dark Green (`#1B5E20`)**: Already downloaded within the current session (including repeat counts like `(2x)` if re-downloaded).
    - **Red (`#9B1C1C`)**: Previous attempt in this session failed.
- **Step-by-Step Cookies / Login Guide & Actionable Auth Error Popup**:
  - Added **Cookies & Login Setup Guide...** under **Help**, inside `⚙ Settings -> Auth & Network`, and directly inside authentication error dialogs.
  - Explains **why** sites require session cookies instead of passwords/OAuth, why **Browser: Firefox** avoids Windows Chrome/Edge DPAPI database locks, and provides a 5-step **Incognito `cookies.txt` export** walkthrough that prevents YouTube cookie rotation/invalidation.
  - Replaced plain credential/cookie error popups with a dedicated **Authentication / Cookies Setup Needed** dialog featuring one-click buttons to open the **Step-by-Step Cookies Guide** or jump directly to **Settings -> Auth & Network**.
- **Pre-Download Existing File Check (`Overwrite` / `Duplicate` / `Cancel` Prompt)**:
  - Runs a fast, cancellable `yt-dlp --simulate --print filename` check (mapped across MP4, MKV, MP3, M4A, FLAC, WAV, etc.) to detect whether the target media file already exists in your destination folder.
  - When found, displays the existing filename, size, timestamp, and folder alongside three choices: **Overwrite File**, **Duplicate (`Name (1).ext`)**, or **Cancel**.

---

## [v1.3.0] - 2026-11-27

### Added & Reworked
- **Major UI/UX Rework (Light Arctic & Deep Navy Theme)**:
  - Styled the entire app using `ttk.Style("clam")` with your custom palette: `#EBF0F6` (Arctic background), `#98CCD3` (Ice Teal accents), `#364E68` (Slate Navy primary controls), and `#132238` (Deep Midnight Navy header & verbose console).
- **Streamlined Home Screen & Top Menu Bar**:
  - Kept the front page clean with only essential controls: **Video / Playlist URL**, **Download Mode** + **Playlist** toggle, a compact **Active Settings** summary bar, primary action buttons (**Start Download**, **Cancel / Stop**, **Update yt-dlp**, **Update FFmpeg**), live **Progress Bar**, and the **Verbose Output Log**.
  - Added a top **Menu Bar** (`File`, `Tools`, `Help`) with keyboard shortcuts (`Ctrl+,` for Settings, `F1` for Tutorial).
- **Dedicated Tabbed `⚙ Settings` Window + `gui-settings.json` Persistence**:
  - Moved technical controls (Output Folder, Subtitles, Thumbnails, Cookies Auth, Network/CDN Mitigation, Extra Custom CLI Syntax, Verbose `-v`, `yt-dlp.conf`, Diagnostics, Supported Sites) into a clean 3-tab modal (**Output & Media**, **Auth & Network**, **Advanced & Config**) with persistent `gui-settings.json` saving.
- **Built-in `Update FFmpeg` Feature**:
  - Added `↻ Update FFmpeg` to compare local `ffmpeg.exe -version` against `yt-dlp/FFmpeg-Builds` latest GitHub release (`ffmpeg-master-latest-win64-gpl.zip`), stream download progress, atomically update `ffmpeg.exe` & `ffprobe.exe` in `./ffmpeg/`, and preserve bundled QuickJS (`qjs.exe`).
- **Dedicated `ℹ About` Page & GitHub Publication**:
  - Added an **About** dialog crediting **@empathizer101** ([empathizer101/yt-dlp-gui](https://github.com/empathizer101/yt-dlp-gui)) and upstream dependencies (**yt-dlp**, **FFmpeg & yt-dlp/FFmpeg-Builds**, **QuickJS-NG**, **Python & Tkinter**, **PyInstaller**).

---

## [v1.2.5] - 2026-11-25

### Improved & Fixed
- **Multi-Line `ERROR:` Capture & CDN Popup Tips**: Fixed `worker_run_cmd` to merge bare `ERROR:` lines with the following `[download] Got error: ... Giving up after ...` line so failed downloads display the real error reason and CDN troubleshooting tips instead of a blank `ERROR:`.
- **Faster YouTube Stall Mitigation**: Tightened default YouTube `--http-chunk-size` from `5M` to `2M` and lowered the live Auto-HLS fallback threshold from 3 to 2 consecutive CDN timeout stalls.
- **Log Classification**: Highlighted `[download] Got error: ... Giving up after ...` lines as `"error"` (red) while keeping `Retrying (` lines as `"warning"` (amber).

---

## [v1.2.4] - 2026-11-25

### Added & Fixed
- **YouTube CDN / IPv6 `Read timed out` Stall Mitigation (`Network / CDN` Row)**:
  - Added a dedicated **Network / CDN** selector defaulting to **Recommended (Force IPv4 + Chunked CDN)** (`-4`, `--socket-timeout 20`, `--retries 15`, `--fragment-retries 15`, exponential `--retry-sleep`, `-N 4`, and `--http-chunk-size 5M` for YouTube URLs) to mitigate ISP IPv6 routing stalls and `TVHTML5` single-GET `googlevideo.com` timeouts.
  - Added **YouTube Anti-Stall (IPv4 + HLS m3u8 + 4x Frag)** mode (`-4`, `--extractor-args youtube:player_client=default,-tv`, `-S proto:m3u8`, `-N 4`) for segmented HLS streaming when direct HTTPS CDN nodes throttle or stall.
  - Added **Auto-Switch to HLS if CDN Times Out** (enabled by default): automatically detects 3 consecutive CDN `Read timed out` / connection-reset stalls in `worker_run_cmd`, cleanly stops the stalled stream, and seamlessly retries via YouTube Anti-Stall HLS mode.
  - Added CDN timeout log warning highlighting, live stall status banner updates, and troubleshooting tips in error dialogs and `HOW_TO_USE.txt`.

---

## [v1.2.3] - 2026-11-24

### Added
- **Standalone Tutorial Manual (`HOW_TO_USE.txt`)**:
  - Added a WinRAR-style, Notepad-friendly `HOW_TO_USE.txt` quick-start tutorial and recipe guide alongside the project and portable distribution covering Quick Start, 2K/4K video, Music/MP3, Playlists, Subtitles & Thumbnails, Twitter/X & Bilibili cookies, Custom Syntax, `yt-dlp.conf`, and Diagnostics.
- **In-App `📖 Tutorial` Viewer (`F1` Shortcut)**:
  - Added a **`📖 Tutorial`** button in the top bar (and **`F1`** keyboard shortcut) opening an in-app guide dialog with an **Open HOW_TO_USE.txt in Notepad** button.
  - Bundled `HOW_TO_USE.txt` inside `yt-dlp-gui.exe` so the in-app tutorial works even when the `.exe` is moved or run standalone.

---

## [v1.2.2] - 2026-11-24

### Bundled Portable Dependencies
- **yt-dlp.exe**: Updated from `2026.08.19` to `stable@2026.11.23` (includes Twitter broadcast extraction rework `#18111`, `twitter:spaces` fix `#17962`, `twitter:event` extractor, and `brotli` v1.2.1 / `curl-cffi` v0.17.0 upgrades).

### Added
- **Built-in Cookies (Auth) Selector for Twitter/X, Bilibili & Login-Gated Videos**:
  - Added a dedicated **Cookies (Auth)** row supporting `None`, browser extraction (`Chrome`, `Edge`, `Firefox`, `Brave`, `Opera`, `Vivaldi` via `--cookies-from-browser`), or a Netscape `cookies.txt` file picker (`--cookies`).
- **Twitter / X UX & Troubleshooting Enhancements**:
  - Added a **Filter: Twitter / X** quick-filter button in the **Supported Sites** explorer (`twitter`, `twitter:amplify`, `twitter:broadcast`, `twitter:card`, `twitter:event`, `twitter:shortener`, `twitter:spaces`).
  - Added smart troubleshooting hints in error dialogs when Twitter/X authentication or Windows Chrome/Edge DPAPI cookie database locking occurs.

---

## [v1.2.1] - 2026-10-21

### Fixed
- **UI Layout & Responsive Text Wrapping (Zero Text Overflow)**:
  - Separated **Subtitles** and **Thumbnails** into dedicated rows inside `Download Configuration` so **Save Thumbnail File (`.png — same folder as video`)** is never clipped horizontally.
  - Moved the **Custom yt-dlp Syntax** helper tip (`Tip: Type any extra flags...`) into a dedicated full-width wrapping row directly underneath the syntax input field with dynamic `<Configure>` `wraplength` binding.
  - Reordered horizontal subframes to pack fixed right-aligned action buttons (`Paste`, `Clear`, `Browse...`, `Open Folder`, `Default`, `Clear Syntax`, `Copy Log`, `Clear Log`, and top header buttons) before expanding entry/label widgets so buttons never get pushed off-screen.
  - Added automatic `winfo_reqwidth()` / `winfo_reqheight()` minimum window size calculation at startup so the window remains resizable while preventing any control or text from clipping at any window size or Windows DPI scale.

---

## [v1.2.0] - 2026-10-21

### Added
- **2K (1440p) & 4K (2160p) Video Download Modes**:
  - Added **Video 4K / 2160p (MP4)**, **Video 4K / 2160p (MKV - VP9/AV1)**, and **Video 2K / 1440p (MP4)** modes alongside 1080p, 720p, 480p, and 360p presets.
- **Thumbnail Download & Embedding Controls**:
  - Added an interactive **Save Thumbnail File (`--write-thumbnail`)** checkbox that downloads and converts the video thumbnail (`.png`) into the exact same output folder as the downloaded video, alongside **Embed Thumbnail (`--embed-thumbnail`)**.
- **Subtitle Download & Embedding Controls (Default English)**:
  - Added **Embed Subtitles (`--embed-subs`)** (checked by default, can be unchecked anytime), **Save Subtitle File (`--write-subs`)**, **Auto-Subs Fallback (`--write-auto-subs`)**, and a **Sub Langs** field defaulting to English (`en.*,en`).
- **Audio-Only / Music Download Modes (Best Quality MP3 & Lossless)**:
  - Added dedicated music modes: **Audio Only - MP3 (Best Quality 320k / VBR 0)** (`-x --audio-format mp3 --audio-quality 0`), **Audio Only - M4A / AAC (Best)**, **Audio Only - FLAC (Lossless)**, **Audio Only - WAV**, and **Audio Only - Original Best Stream**.
- **Full Playlist Support (Video & Audio-Only)**:
  - Added dedicated playlist presets (**Playlist - Video MP4 (Best)**, **Playlist - Video 4K / 2K / 1080p / 720p**, **Playlist - Audio Only MP3 (Best Quality)**, **Playlist - Audio Only M4A**) plus a universal **Download Entire Playlist (`--yes-playlist`)** checkbox that can be combined with any mode and organizes files into `<Output Folder>/<Playlist Name>/<Index - Title>.<ext>`.
- **Bilibili / Bstation & 1,744+ Website Support Explorer**:
  - Added a **🌐 Supported Sites** dialog button that queries `yt-dlp.exe --list-extractors` to search all 1,744+ supported websites/apps (including 20 Bilibili/BiliIntl extractors, YouTube, TikTok, Twitch, Twitter/X, Instagram, Facebook, SoundCloud, Vimeo, etc.) with usage tips.
- **Custom Application Logo & Icon (`assets/yt-dlp-gui-logo.png`)**:
  - Applied the custom logo from `/assets` to the compiled Windows `.exe` icon (`assets/yt-dlp-gui-logo.ico`), Tkinter window titlebar, Windows 10/11 taskbar (`AppUserModelID`), and GUI header banner.
- **Always-Visible Custom `yt-dlp` Syntax / Direct CLI Field**:
  - Added a dedicated **Custom yt-dlp Syntax / Extra Flags** input box that can either append custom flags to any preset OR run raw `yt-dlp` commands directly when **Custom / Direct CLI Command** mode is selected.
- **Smart Self-Diagnostic System (Launch + On-Demand `🩺 Self-Diagnostic` Button)**:
  - Automatically checks `yt-dlp.exe`, `ffmpeg.exe`, `ffprobe.exe`, `qjs.exe` (EJS JS runtime), output folder write permissions, `yt-dlp.conf`, and assets at startup and via the **🩺 Self-Diagnostic** button.
  - Intelligently classifies issues into **Fatal Error** (cannot execute `yt-dlp.exe`), **Simple Error** (invalid URL/syntax, unwritable folder, failed download), and **Warning** (non-fatal missing optional tool or unavailable subtitle track).

---

## [v1.1.0] - 2026-10-21

### Bundled Portable Dependencies
- **yt-dlp.exe**: Updated from `2026.01.31` to `stable@2026.08.19`
- **FFmpeg & FFprobe**: `2026-01-29-git-c898ddb8fe-full_build` (`ffmpeg.exe`, `ffprobe.exe`)
- **QuickJS-NG (`qjs.exe`)**: Added `v0.17.0` standalone JavaScript runtime (`ffmpeg/qjs.exe`) for `yt-dlp-ejs` YouTube signature/n-challenge decryption.

### Added & Fixed
- Added real-time download progress bar (`%`), transfer speed, ETA, and FFmpeg post-processing status display.
- Enabled thorough verbose (`-v`) logging by default with color-coded tags, Copy Log, and Clear Log buttons.
- Added input validation, exit-code error popups, and a **Cancel / Stop** button.
- Added custom `yt-dlp.conf` configuration manager & editor without overwriting user settings on startup.
- Added Output Folder selector defaulting to `./yt-dlp-download` with Browse, Open Folder, and Default buttons.
- Fixed thread-safety (`queue.Queue`), UTF-8 output encoding, MP4 preset compatibility, and persistent portable self-updates.
- Archived `v1.0.0` intermediate build artifacts into `old_builds/v1.0_2026-02-02/`.

---

## [v1.0.0] - 2026-02-02

### Initial Release
- Initial Tkinter GUI wrapper for `yt-dlp.exe` with basic presets and bundled FFmpeg.
