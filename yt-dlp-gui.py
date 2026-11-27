import ctypes
import os
import queue
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk

APP_NAME = "Video Downloader GUI"
APP_VERSION = "1.2.5"
APP_RELEASE_DATE = "2026-11-25"
DEFAULT_DOWNLOAD_FOLDER_NAME = "yt-dlp-download"

DEFAULT_CONF_CONTENT = """# ============================================================================
# yt-dlp Custom Configuration File (yt-dlp.conf)
# Managed by Video Downloader GUI (v1.2.5)
# ============================================================================
# Lines starting with # are comments. Add any custom yt-dlp CLI flags below
# (one option per line). These options are applied whenever "Use yt-dlp.conf"
# is enabled in the GUI.
#
# Note: Output folder (-P) and filename template (-o) are controlled by the
# GUI's Output Folder selector (default: ./yt-dlp-download). If you uncomment
# and set -P or -o below, your custom config setting will take precedence.
# ============================================================================

# Resume partially downloaded files if interrupted
--continue

# Do not overwrite existing final files
--no-overwrites

# Example: Download/embed English and Indonesian subtitles when available
# --sub-langs "en.*,id.*"

# Example: Continue playlist even if one video in the playlist is unavailable
# --ignore-errors

# Example: Use browser cookies for age-restricted or member-only content
# (Useful for Twitter/X, Bilibili 1080p60/4K, or YouTube member videos)
# --cookies-from-browser chrome

# Example: Custom output filename template override
# -o "%(title)s [%(id)s].%(ext)s"
"""

FALLBACK_CHANGELOG = f"""# Changelog - {APP_NAME} (v{APP_VERSION})

## [v1.2.5] - 2026-11-25
- Fixed multi-line yt-dlp ERROR capture (combining bare 'ERROR:' with the following '[download] Got error: ... Giving up after ...' line so error popups and CDN troubleshooting hints display properly).
- Tightened YouTube HTTP chunking from 5M to 2M in Recommended mode and lowered Auto-HLS fallback trigger from 3 to 2 consecutive CDN timeouts for faster recovery.

## [v1.2.4] - 2026-11-25
- Added 'Network / CDN' mitigation selector defaulting to 'Recommended (Force IPv4 + Chunked CDN)' (-4, 5M YouTube HTTP chunking, 4x concurrent fragments, socket timeout 20s, and exponential retry backoff) to prevent googlevideo.com IPv6/TVHTML5 Read timed out stalls.
- Added 'YouTube Anti-Stall (IPv4 + HLS m3u8 + 4x Frag)' mode (--extractor-args youtube:player_client=default,-tv -S proto:m3u8) for bypassing direct HTTPS CDN throttling.
- Added live 'Auto-Switch to HLS if CDN Times Out' recovery (automatically terminates stalled stream after 3 Read timed out stalls and retries via segmented HLS m3u8).
- Added CDN timeout troubleshooting tips to error dialogs and HOW_TO_USE.txt.

## [v1.2.3] - 2026-11-24
- Added standalone HOW_TO_USE.txt tutorial & recipe manual alongside the portable app (WinRAR-style Notepad-friendly guide).
- Added in-app '📖 Tutorial' button and F1 keyboard shortcut to read the guide or open HOW_TO_USE.txt in Notepad.
- Bundled HOW_TO_USE.txt inside yt-dlp-gui.exe so the built-in tutorial always works standalone.

## [v1.2.2] - 2026-11-24
- Updated bundled yt-dlp.exe from 2026.08.19 to stable@2026.11.23 (includes reworked Twitter broadcast extraction #18111, twitter:spaces fix #17962, twitter:event extractor, and brotli/curl-cffi upgrades).
- Added built-in 'Cookies (Auth)' selector (None, Chrome/Edge/Firefox/Brave/Opera/Vivaldi, or Netscape cookies.txt file picker) for Twitter/X (x.com / twitter.com), Bilibili, and login-gated videos.
- Added 'Filter: Twitter / X' quick filter button in the Supported Sites explorer.
- Added smart Twitter/X authentication and Windows Chrome cookie-lock troubleshooting hints in error dialogs.

## [v1.2.1] - 2026-10-21
- Fixed horizontal text clipping/overflow on 'Save Thumbnail File (.png)' and the 'Tip: Type any extra flags...' label by splitting Subtitles and Thumbnails into dedicated rows, moving the Custom Syntax tip to a responsive wrapping row below the syntax input, and enforcing proper right-first button packing and dynamic minimum window sizing.

## [v1.2.0] - 2026-10-21
- Added 4K (2160p) and 2K (1440p) video download presets (MP4 and MKV).
- Added Thumbnail options: Embed Thumbnail (--embed-thumbnail) and Save Thumbnail File (--write-thumbnail) into the same folder as the video.
- Added Subtitle options: Embed Subtitles (--embed-subs, checked by default & toggleable anytime), Save Subtitle File (--write-subs), Auto-Subs Fallback (--write-auto-subs), and Subtitle Languages (defaults to English: en.*,en).
- Added Audio-Only / Music modes: MP3 Best Quality (320k / VBR 0), M4A/AAC Best, FLAC Lossless, WAV, and Original Audio Stream.
- Added full Playlist download support for both Video (4K/2K/1080p/720p/MP4) and Audio-Only (MP3/M4A) plus a universal "Download Entire Playlist" toggle.
- Added "Supported Sites" explorer (1,744+ extractors including Bilibili/Bstation, YouTube, TikTok, Twitch, Twitter/X, SoundCloud, etc.).
- Applied custom logo from /assets to window icon, taskbar, header banner, and compiled EXE.
- Added always-visible "Custom yt-dlp Syntax / Extra Flags" field and "Custom / Direct CLI Command" mode.
- Added smart Self-Diagnostic system (runs at launch + on-demand button) differentiating Fatal Errors, Simple Errors, and Warnings.

## [v1.1.0] - 2026-10-21
- Updated yt-dlp.exe to stable@2026.08.19 and bundled QuickJS-NG (qjs.exe v0.17.0) alongside FFmpeg & FFprobe.
- Added real-time progress bar, verbose (-v) output, error handling, yt-dlp.conf manager, and yt-dlp-download folder selector.

## [v1.0.0] - 2026-02-02
- Initial release of Video Downloader GUI wrapper for yt-dlp.exe.
"""

FALLBACK_TUTORIAL = f"""================================================================================
  {APP_NAME} (v{APP_VERSION}) - QUICK START & TUTORIAL GUIDE
================================================================================

QUICK START (4 STEPS)
  1. Paste a video or playlist link into "Video / Playlist URL".
  2. Pick a format in "Download Mode" (e.g. Video MP4, 4K, 2K, Audio MP3, Playlist).
  3. Click [▶ Start Download / Execute] and monitor the progress bar & log.
  4. Click [Open Folder] to open yt-dlp-download\\ and view your saved media.

COMMON RECIPES
  * 2K / 4K Video       : Choose "Video 4K / 2160p (MP4)" or "Video 2K / 1440p (MP4)".
  * Music / Audio Only  : Choose "Audio Only - MP3 (Best Quality 320k / VBR 0)" or FLAC/M4A.
  * Full Playlists      : Pick any "Playlist - ..." preset or check "Download Entire Playlist".
  * Subtitles & Covers  : Toggle "Embed Subtitles" (default English: en.*,en),
                          "Save Subtitle File (.srt)", or "Save Thumbnail File (.png)".
  * Twitter / X & Login : Use "Cookies (Auth)" -> pick Firefox/Chrome/Edge or cookies.txt.
                          (If Chrome/Edge locks cookies on Windows, close browser or use Firefox.)
  * Custom yt-dlp Flags : Type extra flags in "Custom yt-dlp Syntax" (e.g. --playlist-items 1-5)
                          or switch mode to "Custom / Direct CLI Command".
  * Slow / Timed Out YT : Keep "Network / CDN" on Recommended (IPv4 + Chunked) or switch to YouTube Anti-Stall HLS.
  * Shortcut            : Press F1 anytime to open this tutorial window.
"""


def setup_windows_environment():
    """Enable High-DPI awareness and set explicit AppUserModelID so custom taskbar icon appears."""
    if sys.platform != "win32":
        return
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(f"Yehezru.YtDlpGui.Portable.{APP_VERSION}")
    except Exception:
        pass
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


def get_app_dir():
    """Return the persistent directory where the executable or script resides."""
    if getattr(sys, "frozen", False):
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.abspath(__file__))


def get_bundled_dir():
    """Return PyInstaller _MEIPASS temp folder if frozen, else app directory."""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return sys._MEIPASS
    return get_app_dir()


def get_resource_path(relative_path):
    """
    Resolve a resource path for portable execution:
    1. Prefer an external file/directory next to the executable (allows persistent updates/customization).
    2. Fall back to the PyInstaller bundled resource in _MEIPASS.
    """
    external_path = os.path.join(get_app_dir(), relative_path)
    if os.path.exists(external_path):
        return external_path
    bundled_path = os.path.join(get_bundled_dir(), relative_path)
    return bundled_path


class DownloaderApp:
    def __init__(self, root):
        self.root = root
        self.root.title(f"{APP_NAME} v{APP_VERSION} (Portable)")
        self.root.geometry("940x785")
        self.root.minsize(800, 650)

        self.app_dir = get_app_dir()
        self.default_download_dir = os.path.join(self.app_dir, DEFAULT_DOWNLOAD_FOLDER_NAME)
        self.conf_path = os.path.join(self.app_dir, "yt-dlp.conf")

        # Keep references to PhotoImage objects to prevent garbage collection
        self.logo_photo = None
        self.header_logo_photo = None
        self.apply_window_icon()

        # Thread-safe communication queue and active process tracking
        self.msg_queue = queue.Queue()
        self.current_process = None
        self.is_running = False
        self.cancel_requested = False

        # Download mode presets (Video 4K/2K/1080p..360p, Audio-Only MP3/M4A/FLAC/WAV, Playlists, Custom Command)
        self.download_options = {
            "Video MP4 (Compatible H.264/AAC - Recommended)": {
                "args": ["-t", "mp4"],
                "type": "video",
                "playlist": False,
            },
            "Default Video (Best Available Quality)": {
                "args": [],
                "type": "video",
                "playlist": False,
            },
            "Video 4K / 2160p (MP4)": {
                "args": ["-S", "res:2160", "--merge-output-format", "mp4", "--remux-video", "mp4"],
                "type": "video",
                "playlist": False,
            },
            "Video 4K / 2160p (MKV - Best VP9/AV1)": {
                "args": ["-S", "res:2160", "-t", "mkv"],
                "type": "video",
                "playlist": False,
            },
            "Video 2K / 1440p (MP4)": {
                "args": ["-S", "res:1440", "--merge-output-format", "mp4", "--remux-video", "mp4"],
                "type": "video",
                "playlist": False,
            },
            "Video 1080p Full HD (MP4)": {
                "args": ["-t", "mp4", "-S", "res:1080"],
                "type": "video",
                "playlist": False,
            },
            "Video 720p HD (MP4)": {
                "args": ["-t", "mp4", "-S", "res:720"],
                "type": "video",
                "playlist": False,
            },
            "Video 480p (MP4)": {
                "args": ["-t", "mp4", "-S", "res:480"],
                "type": "video",
                "playlist": False,
            },
            "Video 360p (MP4)": {
                "args": ["-t", "mp4", "-S", "res:360"],
                "type": "video",
                "playlist": False,
            },
            "Video MKV (Best Quality)": {
                "args": ["-t", "mkv"],
                "type": "video",
                "playlist": False,
            },
            "Video MP4 (Force FFmpeg Recode)": {
                "args": ["--merge-output-format", "mp4", "--recode-video", "mp4"],
                "type": "video",
                "playlist": False,
            },
            "Audio Only - MP3 (Best Quality 320k / VBR 0)": {
                "args": ["-x", "--audio-format", "mp3", "--audio-quality", "0"],
                "type": "audio",
                "playlist": False,
            },
            "Audio Only - M4A / AAC (Best Quality)": {
                "args": ["-x", "--audio-format", "m4a", "--audio-quality", "0"],
                "type": "audio",
                "playlist": False,
            },
            "Audio Only - FLAC (Lossless Music)": {
                "args": ["-x", "--audio-format", "flac"],
                "type": "audio",
                "playlist": False,
            },
            "Audio Only - WAV (Uncompressed)": {
                "args": ["-x", "--audio-format", "wav"],
                "type": "audio",
                "playlist": False,
            },
            "Audio Only - Original Best Audio Stream": {
                "args": ["-x"],
                "type": "audio",
                "playlist": False,
            },
            "Playlist - Video MP4 (All Videos in Playlist)": {
                "args": ["-t", "mp4"],
                "type": "video",
                "playlist": True,
            },
            "Playlist - Video 4K / 2160p (MP4)": {
                "args": ["-S", "res:2160", "--merge-output-format", "mp4", "--remux-video", "mp4"],
                "type": "video",
                "playlist": True,
            },
            "Playlist - Video 2K / 1440p (MP4)": {
                "args": ["-S", "res:1440", "--merge-output-format", "mp4", "--remux-video", "mp4"],
                "type": "video",
                "playlist": True,
            },
            "Playlist - Video 1080p (MP4)": {
                "args": ["-t", "mp4", "-S", "res:1080"],
                "type": "video",
                "playlist": True,
            },
            "Playlist - Video 720p (MP4)": {
                "args": ["-t", "mp4", "-S", "res:720"],
                "type": "video",
                "playlist": True,
            },
            "Playlist - Audio Only MP3 (Best Quality Music)": {
                "args": ["-x", "--audio-format", "mp3", "--audio-quality", "0"],
                "type": "audio",
                "playlist": True,
            },
            "Playlist - Audio Only M4A (Best Quality Music)": {
                "args": ["-x", "--audio-format", "m4a", "--audio-quality", "0"],
                "type": "audio",
                "playlist": True,
            },
            "Custom / Direct CLI Command": {
                "args": [],
                "type": "custom",
                "playlist": False,
            },
        }

        # Initialize default download folder, config file, and dependency detection
        self.ensure_default_download_dir()
        self.init_config_file()
        self.detect_dependencies()

        # Build UI, run launch self-diagnostics, and start queue polling
        self.create_widgets()
        self.root.bind("<F1>", lambda e: self.show_tutorial_dialog())
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self.root.after(50, self.process_queue)
        self.root.after(150, lambda: self.run_self_diagnostics(startup=True))

    def apply_window_icon(self):
        """Apply custom icon from assets/yt-dlp-gui-logo.ico and .png to root and child dialogs."""
        ico_path = get_resource_path(os.path.join("assets", "yt-dlp-gui-logo.ico"))
        png_path = get_resource_path(os.path.join("assets", "yt-dlp-gui-logo.png"))
        header_png_path = get_resource_path(os.path.join("assets", "yt-dlp-gui-logo-header.png"))

        try:
            if os.path.isfile(ico_path) and sys.platform == "win32":
                self.root.iconbitmap(default=ico_path)
        except Exception:
            pass

        try:
            if os.path.isfile(header_png_path):
                self.header_logo_photo = tk.PhotoImage(file=header_png_path)
                self.root.iconphoto(True, self.header_logo_photo)
            elif os.path.isfile(png_path):
                full_photo = tk.PhotoImage(file=png_path)
                # Downsample large PNG for header if header PNG is absent
                scale = max(1, full_photo.width() // 40)
                self.header_logo_photo = full_photo.subsample(scale, scale)
                self.root.iconphoto(True, self.header_logo_photo)
        except Exception:
            pass

    def ensure_default_download_dir(self):
        try:
            os.makedirs(self.default_download_dir, exist_ok=True)
        except Exception:
            pass

    def init_config_file(self):
        """Create yt-dlp.conf only if missing (or migrate old v1.0 2-line config)."""
        try:
            if os.path.exists(self.conf_path):
                with open(self.conf_path, "r", encoding="utf-8", errors="replace") as f:
                    existing = f.read().strip()
                lines = [ln.strip() for ln in existing.splitlines() if ln.strip()]
                if len(lines) == 2 and lines[0] == "# Auto-generated" and "yt-download" in lines[1]:
                    with open(self.conf_path, "w", encoding="utf-8") as f:
                        f.write(DEFAULT_CONF_CONTENT)
            else:
                with open(self.conf_path, "w", encoding="utf-8") as f:
                    f.write(DEFAULT_CONF_CONTENT)
        except Exception:
            pass

    def detect_dependencies(self):
        """Locate yt-dlp.exe, ffmpeg.exe, ffprobe.exe, and JS runtime (qjs/deno/node)."""
        self.yt_dlp_path = get_resource_path("yt-dlp.exe")
        if not os.path.isfile(self.yt_dlp_path):
            which_ytdlp = shutil.which("yt-dlp")
            if which_ytdlp:
                self.yt_dlp_path = which_ytdlp

        self.ffmpeg_dir = get_resource_path("ffmpeg")
        self.ffmpeg_exe = os.path.join(self.ffmpeg_dir, "ffmpeg.exe")
        self.ffprobe_exe = os.path.join(self.ffmpeg_dir, "ffprobe.exe")
        self.has_ffmpeg = os.path.isfile(self.ffmpeg_exe)
        self.has_ffprobe = os.path.isfile(self.ffprobe_exe)

        if self.has_ffmpeg:
            self.ffmpeg_arg = ["--ffmpeg-location", self.ffmpeg_dir]
        else:
            which_ffmpeg = shutil.which("ffmpeg")
            if which_ffmpeg:
                self.ffmpeg_dir = os.path.dirname(which_ffmpeg)
                self.ffmpeg_exe = which_ffmpeg
                self.has_ffmpeg = True
                self.has_ffprobe = bool(shutil.which("ffprobe"))
                self.ffmpeg_arg = ["--ffmpeg-location", self.ffmpeg_dir]
            else:
                self.ffmpeg_arg = []

        # Detect JS Runtime for yt-dlp-ejs (bundled qjs.exe first, then deno/node on PATH)
        self.js_runtime_arg = []
        self.js_runtime_label = "Missing"
        bundled_qjs = os.path.join(self.ffmpeg_dir, "qjs.exe")
        local_qjs = get_resource_path("qjs.exe")
        local_deno = get_resource_path("deno.exe")

        if os.path.isfile(bundled_qjs):
            self.js_runtime_arg = ["--js-runtimes", f"quickjs:{bundled_qjs}"]
            self.js_runtime_label = "QuickJS (Bundled)"
        elif os.path.isfile(local_qjs):
            self.js_runtime_arg = ["--js-runtimes", f"quickjs:{local_qjs}"]
            self.js_runtime_label = "QuickJS (Local)"
        elif os.path.isfile(local_deno):
            self.js_runtime_arg = ["--js-runtimes", f"deno:{local_deno}"]
            self.js_runtime_label = "Deno (Local)"
        elif shutil.which("deno"):
            self.js_runtime_arg = ["--js-runtimes", "deno"]
            self.js_runtime_label = "Deno (PATH)"
        elif shutil.which("qjs"):
            self.js_runtime_arg = ["--js-runtimes", "quickjs"]
            self.js_runtime_label = "QuickJS (PATH)"
        elif shutil.which("node"):
            self.js_runtime_arg = ["--js-runtimes", "node"]
            self.js_runtime_label = "Node.js (PATH)"

    def create_widgets(self):
        # 1. Top Header Banner with Logo, Dependency Status, Self-Diagnostic, Supported Sites, and Changelog
        top_frame = ttk.Frame(self.root, padding=(10, 6))
        top_frame.pack(fill=tk.X)

        if self.header_logo_photo is not None:
            logo_lbl = ttk.Label(top_frame, image=self.header_logo_photo)
            logo_lbl.pack(side=tk.LEFT, padx=(0, 10))

        # Pack right-side buttons BEFORE expanding title_subframe so buttons are never clipped
        top_btns = ttk.Frame(top_frame)
        top_btns.pack(side=tk.RIGHT, padx=(8, 0))

        ttk.Button(
            top_btns,
            text="📖 Tutorial",
            command=self.show_tutorial_dialog
        ).pack(side=tk.LEFT, padx=3)

        ttk.Button(
            top_btns,
            text="🩺 Diagnostic",
            command=lambda: self.run_self_diagnostics(startup=False)
        ).pack(side=tk.LEFT, padx=3)

        ttk.Button(
            top_btns,
            text="🌐 Sites",
            command=self.show_supported_sites_dialog
        ).pack(side=tk.LEFT, padx=3)

        ttk.Button(
            top_btns,
            text="📋 Changelog",
            command=self.show_changelog_dialog
        ).pack(side=tk.LEFT, padx=(3, 0))

        title_subframe = ttk.Frame(top_frame)
        title_subframe.pack(side=tk.LEFT, fill=tk.X, expand=True)

        ttk.Label(
            title_subframe,
            text=f"{APP_NAME} v{APP_VERSION} — Portable Edition",
            font=("Segoe UI", 11, "bold")
        ).pack(anchor="w")

        self.dep_status_var = tk.StringVar()
        self.update_dependency_banner()
        self.dep_status_lbl = ttk.Label(
            title_subframe,
            textvariable=self.dep_status_var,
            font=("Segoe UI", 8),
            justify=tk.LEFT
        )
        self.dep_status_lbl.pack(anchor="w", fill=tk.X)
        title_subframe.bind(
            "<Configure>",
            lambda e: self.dep_status_lbl.config(wraplength=max(250, e.width - 10))
        )

        # 2. Main Configuration Frame
        input_frame = ttk.LabelFrame(self.root, text="Download Configuration", padding=(10, 6))
        input_frame.pack(fill=tk.X, padx=10, pady=3)

        # Row 0: URL Input (pack right-side buttons first so they stay fixed and never overflow)
        ttk.Label(input_frame, text="Video / Playlist URL:").grid(row=0, column=0, sticky="w", padx=5, pady=3)
        url_subframe = ttk.Frame(input_frame)
        url_subframe.grid(row=0, column=1, sticky="ew", padx=5, pady=3)

        ttk.Button(
            url_subframe,
            text="Clear",
            width=7,
            command=lambda: self.url_entry.delete(0, tk.END)
        ).pack(side=tk.RIGHT, padx=(4, 0))
        ttk.Button(url_subframe, text="Paste", width=8, command=self.paste_url).pack(side=tk.RIGHT, padx=(5, 0))

        self.url_entry = ttk.Entry(url_subframe)
        self.url_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)

        # Row 1: Download Mode Preset + Playlist Checkbox
        ttk.Label(input_frame, text="Download Mode:").grid(row=1, column=0, sticky="w", padx=5, pady=3)
        mode_subframe = ttk.Frame(input_frame)
        mode_subframe.grid(row=1, column=1, sticky="ew", padx=5, pady=3)

        self.playlist_var = tk.BooleanVar(value=False)
        self.chk_playlist = ttk.Checkbutton(
            mode_subframe,
            text="Download Entire Playlist (--yes-playlist)",
            variable=self.playlist_var
        )
        self.chk_playlist.pack(side=tk.RIGHT, padx=(10, 0))

        self.choice_var = tk.StringVar()
        self.choice_menu = ttk.Combobox(
            mode_subframe,
            textvariable=self.choice_var,
            values=list(self.download_options.keys()),
            state="readonly"
        )
        self.choice_menu.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.choice_menu.current(0)  # Default: "Video MP4 (Compatible H.264/AAC - Recommended)"
        self.choice_menu.bind("<<ComboboxSelected>>", self.on_mode_changed)

        # Row 2: Subtitles Options (dedicated row so checkboxes never overflow horizontally)
        ttk.Label(input_frame, text="Subtitles:").grid(row=2, column=0, sticky="w", padx=5, pady=3)
        subs_subframe = ttk.Frame(input_frame)
        subs_subframe.grid(row=2, column=1, sticky="ew", padx=5, pady=3)

        self.embed_subs_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            subs_subframe,
            text="Embed Subtitles (Default)",
            variable=self.embed_subs_var
        ).pack(side=tk.LEFT, padx=(0, 12))

        self.write_subs_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            subs_subframe,
            text="Save Subtitle File (.srt)",
            variable=self.write_subs_var
        ).pack(side=tk.LEFT, padx=(0, 12))

        self.auto_subs_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            subs_subframe,
            text="Auto-Subs Fallback",
            variable=self.auto_subs_var
        ).pack(side=tk.LEFT, padx=(0, 12))

        ttk.Label(subs_subframe, text="Sub Lang:").pack(side=tk.LEFT, padx=(2, 4))
        self.sub_langs_var = tk.StringVar(value="en.*,en")
        self.sub_langs_entry = ttk.Entry(subs_subframe, textvariable=self.sub_langs_var, width=12)
        self.sub_langs_entry.pack(side=tk.LEFT)

        # Row 3: Thumbnails Options (dedicated row so 'Save Thumbnail File' is never cut off)
        ttk.Label(input_frame, text="Thumbnails:").grid(row=3, column=0, sticky="w", padx=5, pady=3)
        thumb_subframe = ttk.Frame(input_frame)
        thumb_subframe.grid(row=3, column=1, sticky="ew", padx=5, pady=3)

        self.embed_thumb_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            thumb_subframe,
            text="Embed Thumbnail in Media (--embed-thumbnail)",
            variable=self.embed_thumb_var
        ).pack(side=tk.LEFT, padx=(0, 16))

        self.write_thumb_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            thumb_subframe,
            text="Save Thumbnail File (.png — same folder as video)",
            variable=self.write_thumb_var
        ).pack(side=tk.LEFT)

        # Row 4: Output Folder Selector (pack right-side buttons first so they stay fixed)
        ttk.Label(input_frame, text="Output Folder:").grid(row=4, column=0, sticky="w", padx=5, pady=3)
        out_subframe = ttk.Frame(input_frame)
        out_subframe.grid(row=4, column=1, sticky="ew", padx=5, pady=3)

        ttk.Button(out_subframe, text="Default", width=8, command=self.reset_output_dir).pack(side=tk.RIGHT, padx=(4, 0))
        ttk.Button(out_subframe, text="Open Folder", width=11, command=self.open_output_dir).pack(side=tk.RIGHT, padx=(4, 0))
        ttk.Button(out_subframe, text="Browse...", width=9, command=self.browse_output_dir).pack(side=tk.RIGHT, padx=(5, 0))

        self.output_dir_var = tk.StringVar(value=self.default_download_dir)
        self.output_entry = ttk.Entry(out_subframe, textvariable=self.output_dir_var)
        self.output_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)

        # Row 5: Always-Visible Custom yt-dlp Syntax + Responsive Wrapping Tip Underneath
        ttk.Label(input_frame, text="Custom yt-dlp Syntax:").grid(row=5, column=0, sticky="nw", padx=5, pady=(5, 3))
        syntax_container = ttk.Frame(input_frame)
        syntax_container.grid(row=5, column=1, sticky="ew", padx=5, pady=3)

        syntax_top_row = ttk.Frame(syntax_container)
        syntax_top_row.pack(fill=tk.X)

        ttk.Button(
            syntax_top_row,
            text="Clear Syntax",
            width=11,
            command=lambda: self.custom_syntax_var.set("")
        ).pack(side=tk.RIGHT, padx=(5, 0))

        self.custom_syntax_var = tk.StringVar(value="")
        self.manual_entry = ttk.Entry(syntax_top_row, textvariable=self.custom_syntax_var)
        self.manual_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)

        self.syntax_tip_lbl = ttk.Label(
            syntax_container,
            text="Tip: Type any extra flags here (e.g. --playlist-items 1-5), or use 'Cookies (Auth)' below for Twitter/X, Bilibili, or age-gated videos.",
            font=("Segoe UI", 8),
            justify=tk.LEFT
        )
        self.syntax_tip_lbl.pack(anchor="w", fill=tk.X, pady=(2, 0))
        syntax_container.bind(
            "<Configure>",
            lambda e: self.syntax_tip_lbl.config(wraplength=max(300, e.width - 10))
        )

        # Row 6: Cookies / Authentication Selector (for Twitter/X, Bilibili, Member/Age-gated Videos)
        ttk.Label(input_frame, text="Cookies (Auth):").grid(row=6, column=0, sticky="w", padx=5, pady=3)
        cookies_subframe = ttk.Frame(input_frame)
        cookies_subframe.grid(row=6, column=1, sticky="ew", padx=5, pady=3)

        self.btn_browse_cookies = ttk.Button(
            cookies_subframe,
            text="Browse .txt...",
            width=13,
            command=self.browse_cookies_file,
            state=tk.DISABLED
        )
        self.btn_browse_cookies.pack(side=tk.RIGHT, padx=(5, 0))

        self.cookies_mode_var = tk.StringVar(value="None")
        self.cookies_menu = ttk.Combobox(
            cookies_subframe,
            textvariable=self.cookies_mode_var,
            values=[
                "None",
                "Browser: Chrome",
                "Browser: Edge",
                "Browser: Firefox",
                "Browser: Brave",
                "Browser: Opera",
                "Browser: Vivaldi",
                "Cookies File (.txt)",
            ],
            state="readonly",
            width=22
        )
        self.cookies_menu.pack(side=tk.LEFT, padx=(0, 6))
        self.cookies_menu.bind("<<ComboboxSelected>>", self.on_cookies_mode_changed)

        self.cookies_file_var = tk.StringVar(value="")
        self.cookies_file_entry = ttk.Entry(
            cookies_subframe,
            textvariable=self.cookies_file_var,
            state=tk.DISABLED
        )
        self.cookies_file_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)

        # Row 7: Network / CDN Timeout Mitigation Selector
        ttk.Label(input_frame, text="Network / CDN:").grid(row=7, column=0, sticky="w", padx=5, pady=3)
        net_subframe = ttk.Frame(input_frame)
        net_subframe.grid(row=7, column=1, sticky="ew", padx=5, pady=3)

        self.net_mode_var = tk.StringVar(value="Recommended (Force IPv4 + Chunked CDN)")
        self.net_menu = ttk.Combobox(
            net_subframe,
            textvariable=self.net_mode_var,
            values=[
                "Recommended (Force IPv4 + Chunked CDN)",
                "YouTube Anti-Stall (IPv4 + HLS m3u8 + 4x Frag)",
                "Standard (OS Default IPv4/IPv6)",
                "Force IPv6 Only (-6)",
            ],
            state="readonly",
            width=38
        )
        self.net_menu.pack(side=tk.LEFT, padx=(0, 10))

        self.auto_fallback_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            net_subframe,
            text="Auto-Switch to HLS if CDN Times Out",
            variable=self.auto_fallback_var
        ).pack(side=tk.LEFT)

        # Row 8: Runtime & Config Options
        ttk.Label(input_frame, text="Runtime & Config:").grid(row=8, column=0, sticky="w", padx=5, pady=3)
        opt_subframe = ttk.Frame(input_frame)
        opt_subframe.grid(row=8, column=1, sticky="ew", padx=5, pady=3)

        self.verbose_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            opt_subframe,
            text="Verbose Output (-v / Thorough Log)",
            variable=self.verbose_var
        ).pack(side=tk.LEFT, padx=(0, 16))

        self.use_conf_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            opt_subframe,
            text="Use yt-dlp.conf",
            variable=self.use_conf_var
        ).pack(side=tk.LEFT, padx=(0, 10))

        ttk.Button(opt_subframe, text="Edit yt-dlp.conf", command=self.open_config_editor).pack(side=tk.LEFT)

        input_frame.columnconfigure(1, weight=1)

        # 3. Action Buttons Frame
        btn_frame = ttk.Frame(self.root, padding=(10, 3))
        btn_frame.pack(fill=tk.X)

        self.btn_dl = ttk.Button(btn_frame, text="▶ Start Download / Execute", command=self.start_download)
        self.btn_dl.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 5))

        self.btn_cancel = ttk.Button(btn_frame, text="⏹ Cancel / Stop", command=self.cancel_task, state=tk.DISABLED)
        self.btn_cancel.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=5)

        self.btn_upd = ttk.Button(btn_frame, text="↻ Update yt-dlp", command=self.start_update)
        self.btn_upd.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(5, 0))

        # 4. Progress Bar & Real-Time Status Frame
        prog_frame = ttk.LabelFrame(self.root, text="Download & Processing Progress", padding=(10, 5))
        prog_frame.pack(fill=tk.X, padx=10, pady=3)

        status_row = ttk.Frame(prog_frame)
        status_row.pack(fill=tk.X, pady=(0, 3))

        self.pct_var = tk.StringVar(value="0.0%")
        self.pct_label = ttk.Label(status_row, textvariable=self.pct_var, font=("Consolas", 10, "bold"))
        self.pct_label.pack(side=tk.RIGHT, padx=(8, 0))

        self.status_var = tk.StringVar(value="Ready.")
        self.status_label = ttk.Label(
            status_row,
            textvariable=self.status_var,
            font=("Segoe UI", 9, "bold"),
            justify=tk.LEFT
        )
        self.status_label.pack(side=tk.LEFT, fill=tk.X, expand=True)
        status_row.bind(
            "<Configure>",
            lambda e: self.status_label.config(wraplength=max(250, e.width - 75))
        )

        self.progress_var = tk.DoubleVar(value=0.0)
        self.progress_bar = ttk.Progressbar(
            prog_frame,
            orient=tk.HORIZONTAL,
            mode="determinate",
            maximum=100.0,
            variable=self.progress_var
        )
        self.progress_bar.pack(fill=tk.X)

        # 5. Verbose Console Log Frame
        log_frame = ttk.LabelFrame(self.root, text="yt-dlp Verbose Output & Diagnostic Log", padding=(10, 5))
        log_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(3, 8))

        log_toolbar = ttk.Frame(log_frame)
        log_toolbar.pack(fill=tk.X, pady=(0, 4))

        ttk.Button(log_toolbar, text="Copy Log", width=10, command=self.copy_log).pack(side=tk.RIGHT, padx=(4, 0))
        ttk.Button(log_toolbar, text="Clear Log", width=10, command=self.clear_log).pack(side=tk.RIGHT, padx=(8, 0))

        self.cmd_preview_var = tk.StringVar(
            value="Supports YouTube (4K/2K/Playlists/Music), Twitter/X, Bilibili/Bstation, TikTok, Twitch, SoundCloud & 1,740+ sites."
        )
        self.cmd_preview_lbl = ttk.Label(
            log_toolbar,
            textvariable=self.cmd_preview_var,
            font=("Segoe UI", 8),
            justify=tk.LEFT
        )
        self.cmd_preview_lbl.pack(side=tk.LEFT, fill=tk.X, expand=True)
        log_toolbar.bind(
            "<Configure>",
            lambda e: self.cmd_preview_lbl.config(wraplength=max(250, e.width - 175))
        )

        self.log = scrolledtext.ScrolledText(
            log_frame,
            height=11,
            font=("Consolas", 9),
            bg="#1e1e1e",
            fg="#d4d4d4",
            insertbackground="#ffffff",
            selectbackground="#264f78"
        )
        self.log.pack(fill=tk.BOTH, expand=True)

        # Color tags for severity & stages
        self.log.tag_config("info", foreground="#4ec9b0")
        self.log.tag_config("debug", foreground="#9cdcfe")
        self.log.tag_config("download", foreground="#b5cea8")
        self.log.tag_config("ffmpeg", foreground="#dcdcaa")
        self.log.tag_config("warning", foreground="#ce9178", font=("Consolas", 9, "bold"))
        self.log.tag_config("error", foreground="#f44747", font=("Consolas", 9, "bold"))
        self.log.tag_config("fatal", foreground="#ff3333", background="#3a1111", font=("Consolas", 9, "bold"))
        self.log.tag_config("success", foreground="#6a9955", font=("Consolas", 9, "bold"))

        # Enforce responsive minimum size based on actual rendered widget widths so nothing can clip
        self.root.update_idletasks()
        req_w = max(860, self.root.winfo_reqwidth() + 24)
        req_h = max(680, self.root.winfo_reqheight() + 16)
        self.root.minsize(req_w, req_h)
        if self.root.winfo_width() < req_w or self.root.winfo_height() < req_h:
            self.root.geometry(f"{max(940, req_w)}x{max(785, req_h)}")

    def update_dependency_banner(self):
        ytdlp_ok = "OK" if os.path.isfile(self.yt_dlp_path) else "FATAL: MISSING"
        ffmpeg_ok = "OK" if self.has_ffmpeg else "WARN: MISSING"
        ffprobe_ok = "OK" if self.has_ffprobe else "WARN: MISSING"
        self.dep_status_var.set(
            f"yt-dlp.exe: [{ytdlp_ok}]  |  FFmpeg: [{ffmpeg_ok}]  |  FFprobe: [{ffprobe_ok}]  |  JS Runtime (EJS): [{self.js_runtime_label}]"
        )

    def on_mode_changed(self, event=None):
        choice = self.choice_var.get()
        preset = self.download_options.get(choice, {})
        if preset.get("playlist", False):
            self.playlist_var.set(True)
        elif choice != "Custom / Direct CLI Command":
            self.playlist_var.set(False)

    def on_cookies_mode_changed(self, event=None):
        """Enable Netscape cookies.txt path input and browse button only in file mode."""
        if self.cookies_mode_var.get() == "Cookies File (.txt)":
            self.cookies_file_entry.config(state=tk.NORMAL)
            self.btn_browse_cookies.config(state=tk.NORMAL)
        else:
            self.cookies_file_entry.config(state=tk.DISABLED)
            self.btn_browse_cookies.config(state=tk.DISABLED)

    def browse_cookies_file(self):
        """Prompt user to select a Netscape-format cookies.txt file."""
        chosen = filedialog.askopenfilename(
            parent=self.root,
            title="Select Netscape cookies.txt File",
            initialdir=self.app_dir,
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")]
        )
        if chosen:
            self.cookies_file_var.set(os.path.normpath(chosen))

    def get_cookies_args(self):
        """Build yt-dlp cookie CLI arguments from the Cookies (Auth) UI selector."""
        mode = self.cookies_mode_var.get()
        if mode == "None":
            return True, [], "None"
        if mode.startswith("Browser: "):
            browser_name = mode.split("Browser: ", 1)[1].strip()
            slug = browser_name.lower()
            return True, ["--cookies-from-browser", slug], f"Browser ({browser_name})"
        if mode == "Cookies File (.txt)":
            cookie_path = self.cookies_file_var.get().strip()
            if not cookie_path or not os.path.isfile(cookie_path):
                return (
                    False,
                    "Please select a valid Netscape cookies.txt file for 'Cookies File (.txt)' mode (or switch Cookies to None / a browser).",
                    "Missing File"
                )
            return True, ["--cookies", cookie_path], f"File ({os.path.basename(cookie_path)})"
        return True, [], "None"

    def is_youtube_url(self, url):
        """Return True when the target URL points to YouTube."""
        if not url:
            return False
        lowered = url.lower()
        return any(domain in lowered for domain in ("youtube.com/", "youtu.be/", "youtube-nocookie.com/"))

    def build_network_mitigation_args(self, url, custom_args, force_hls_fallback=False):
        """Build IPv4/chunking/retry/HLS-fallback flags while respecting explicit Custom Syntax overrides."""
        mode = "YouTube Anti-Stall (IPv4 + HLS m3u8 + 4x Frag)" if force_hls_fallback else self.net_mode_var.get()
        if mode == "Standard (OS Default IPv4/IPv6)":
            return []

        has_ip_flag = any(a in ("-4", "--force-ipv4", "-6", "--force-ipv6") for a in custom_args)
        has_timeout = any(a == "--socket-timeout" or a.startswith("--socket-timeout=") for a in custom_args)
        has_retries = any(a in ("-R", "--retries") or a.startswith("--retries=") for a in custom_args)
        has_frag_retries = any(a == "--fragment-retries" or a.startswith("--fragment-retries=") for a in custom_args)
        has_concurrent = any(a in ("-N", "--concurrent-fragments") or a.startswith("--concurrent-fragments=") for a in custom_args)
        has_chunk = any(a == "--http-chunk-size" or a.startswith("--http-chunk-size=") for a in custom_args)

        args = []
        if mode == "Force IPv6 Only (-6)":
            if not has_ip_flag:
                args.append("-6")
            if not has_timeout:
                args.extend(["--socket-timeout", "20"])
            if not has_retries:
                args.extend(["--retries", "15"])
            if not has_frag_retries:
                args.extend(["--fragment-retries", "15"])
            return args

        if not has_ip_flag:
            args.append("-4")

        if mode == "YouTube Anti-Stall (IPv4 + HLS m3u8 + 4x Frag)":
            if not has_timeout:
                args.extend(["--socket-timeout", "25"])
            if not has_retries:
                args.extend(["--retries", "15"])
            if not has_frag_retries:
                args.extend(["--fragment-retries", "15"])
            args.extend(["--retry-sleep", "http:exp=1:10", "--retry-sleep", "fragment:exp=1:10"])
            if not has_concurrent:
                args.extend(["-N", "4"])
            if self.is_youtube_url(url):
                args.extend(["--extractor-args", "youtube:player_client=default,-tv", "-S", "proto:m3u8"])
            return args

        # Default: "Recommended (Force IPv4 + Chunked CDN)"
        if not has_timeout:
            args.extend(["--socket-timeout", "20"])
        if not has_retries:
            args.extend(["--retries", "15"])
        if not has_frag_retries:
            args.extend(["--fragment-retries", "15"])
        args.extend(["--retry-sleep", "http:exp=1:10", "--retry-sleep", "fragment:exp=1:10"])
        if not has_concurrent:
            args.extend(["-N", "4"])
        if self.is_youtube_url(url) and not has_chunk:
            args.extend(["--http-chunk-size", "2M"])
        return args

    def paste_url(self):
        try:
            clip = self.root.clipboard_get().strip()
            if clip:
                self.url_entry.delete(0, tk.END)
                self.url_entry.insert(0, clip)
        except Exception:
            pass

    def browse_output_dir(self):
        initial = self.output_dir_var.get().strip() or self.default_download_dir
        if not os.path.isdir(initial):
            initial = self.app_dir
        chosen = filedialog.askdirectory(
            parent=self.root,
            title="Select Download Output Directory",
            initialdir=initial
        )
        if chosen:
            self.output_dir_var.set(os.path.normpath(chosen))

    def open_output_dir(self):
        target_dir = self.output_dir_var.get().strip() or self.default_download_dir
        try:
            os.makedirs(target_dir, exist_ok=True)
            if sys.platform == "win32":
                os.startfile(target_dir)
            else:
                subprocess.Popen(["xdg-open", target_dir])
        except Exception as e:
            messagebox.showerror("Simple Error: Cannot Open Folder", f"Failed to open output directory:\n{target_dir}\n\nReason: {e}")

    def reset_output_dir(self):
        self.ensure_default_download_dir()
        self.output_dir_var.set(self.default_download_dir)

    def clear_log(self):
        self.log.delete("1.0", tk.END)

    def copy_log(self):
        content = self.log.get("1.0", tk.END).strip()
        if not content:
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(content)
        messagebox.showinfo("Copied", "Console log copied to clipboard.")

    def classify_log_line(self, line):
        stripped = line.strip()
        if stripped.startswith("[FATAL]"):
            return "fatal"
        if stripped.startswith("ERROR:") or stripped.startswith("[ERROR]") or "yt-dlp.exe: error:" in stripped.lower():
            return "error"
        if stripped.startswith("WARNING:") or stripped.startswith("[WARNING]"):
            return "warning"
        if "[download] Got error:" in stripped and "Giving up after" in stripped:
            return "error"
        if "[download] Got error:" in stripped or "Retrying (" in stripped:
            return "warning"
        if stripped.startswith("[debug]"):
            return "debug"
        if stripped.startswith("[download]"):
            return "download"
        if any(stripped.startswith(prefix) for prefix in (
            "[Merger]", "[VideoRemuxer]", "[VideoConvertor]", "[ExtractAudio]",
            "[EmbedThumbnail]", "[EmbedSubtitle]", "[Metadata]", "[Fixup", "[ThumbnailsConvertor]"
        )):
            return "ffmpeg"
        if stripped.startswith("[Info]") or stripped.startswith("[OK]") or stripped.startswith("---"):
            return "info"
        return None

    def append_log(self, text, tag=None):
        if tag is None:
            tag = self.classify_log_line(text)
        if tag:
            self.log.insert(tk.END, text, tag)
        else:
            self.log.insert(tk.END, text)
        self.log.see(tk.END)

    def run_self_diagnostics(self, startup=False):
        """
        Lightweight, smart self-diagnostic procedure.
        Differentiates between:
        - FATAL ERROR: Core yt-dlp.exe is missing or broken (cannot run downloads at all).
        - SIMPLE ERROR: Selected output folder is unwritable or config file is corrupted.
        - WARNING: Optional helper (FFmpeg, FFprobe, or JS runtime) is missing.
        """
        self.detect_dependencies()
        self.update_dependency_banner()

        fatals = []
        errors = []
        warnings = []
        checks = []

        # 1. Check yt-dlp.exe (Fatal if missing)
        if os.path.isfile(self.yt_dlp_path):
            checks.append(f"[OK] yt-dlp Binary       : Found ({self.yt_dlp_path})")
        else:
            msg = f"yt-dlp.exe not found at {self.yt_dlp_path}. The application cannot download videos without yt-dlp.exe."
            fatals.append(msg)
            checks.append(f"[FATAL] yt-dlp Binary    : MISSING ({self.yt_dlp_path})")

        # 2. Check FFmpeg & FFprobe (Warning if missing)
        if self.has_ffmpeg and self.has_ffprobe:
            checks.append(f"[OK] FFmpeg & FFprobe    : Found ({self.ffmpeg_dir})")
        else:
            missing_parts = []
            if not self.has_ffmpeg:
                missing_parts.append("ffmpeg.exe")
            if not self.has_ffprobe:
                missing_parts.append("ffprobe.exe")
            w_msg = (
                f"Missing {', '.join(missing_parts)} in {self.ffmpeg_dir}. "
                "4K/2K/1080p stream merging, MP3 audio conversion, and subtitle/thumbnail embedding require FFmpeg."
            )
            warnings.append(w_msg)
            checks.append(f"[WARNING] FFmpeg Suite   : Missing {', '.join(missing_parts)}")

        # 3. Check EJS JavaScript Runtime (Warning if missing)
        if self.js_runtime_arg:
            checks.append(f"[OK] EJS JS Runtime      : {self.js_runtime_label}")
        else:
            w_msg = "No JavaScript runtime (qjs/deno/node) detected. YouTube high-res formats may be throttled or restricted."
            warnings.append(w_msg)
            checks.append("[WARNING] EJS JS Runtime : None detected")

        # 4. Check Output Directory write access (Simple Error if unwritable)
        out_dir = self.output_dir_var.get().strip() or self.default_download_dir
        try:
            os.makedirs(out_dir, exist_ok=True)
            test_file = os.path.join(out_dir, ".write_test.tmp")
            with open(test_file, "w", encoding="utf-8") as f:
                f.write("ok")
            os.remove(test_file)
            checks.append(f"[OK] Output Directory    : Writable ({out_dir})")
        except Exception as e:
            e_msg = f"Output directory is not writable ({out_dir}): {e}"
            errors.append(e_msg)
            checks.append(f"[ERROR] Output Directory : Not writable ({e})")

        # 5. Check yt-dlp.conf readability
        if os.path.isfile(self.conf_path):
            try:
                with open(self.conf_path, "r", encoding="utf-8") as f:
                    _ = f.read()
                checks.append(f"[OK] Config (yt-dlp.conf): Readable ({self.conf_path})")
            except Exception as e:
                warnings.append(f"yt-dlp.conf could not be read cleanly: {e}")
                checks.append(f"[WARNING] yt-dlp.conf    : Read issue ({e})")
        else:
            checks.append("[WARNING] yt-dlp.conf    : Not found (will be created when needed)")

        # Log diagnostic summary
        if startup:
            self.append_log(f"=== [{APP_NAME} v{APP_VERSION}] Startup Self-Diagnostic ===\n", "info")
        else:
            self.append_log(f"\n=== [{APP_NAME} v{APP_VERSION}] Manual Self-Diagnostic Report ===\n", "info")

        for line in checks:
            self.append_log(f"  {line}\n")

        if fatals:
            self.status_var.set("FATAL ERROR: yt-dlp.exe is missing!")
            self.append_log(f"  Result: FATAL ERROR ({len(fatals)} fatal, {len(errors)} error, {len(warnings)} warning)\n\n", "fatal")
            messagebox.showerror(
                "Fatal Error — Self-Diagnostic Failed",
                "A FATAL error prevents the application from running downloads:\n\n• " + "\n• ".join(fatals)
            )
        elif errors:
            self.status_var.set("ERROR: Output folder or configuration needs attention.")
            self.append_log(f"  Result: SIMPLE ERROR ({len(errors)} error, {len(warnings)} warning)\n\n", "error")
            messagebox.showerror(
                "Error Detected — Self-Diagnostic",
                "Please fix the following error before downloading:\n\n• " + "\n• ".join(errors)
            )
        elif warnings:
            self.status_var.set(f"Ready with {len(warnings)} warning(s). Check log for details.")
            self.append_log(f"  Result: WARNING ({len(warnings)} non-fatal warning(s))\n\n", "warning")
            if not startup:
                messagebox.showwarning(
                    "Self-Diagnostic: Warnings Found",
                    "Core app is functional, but some optional features may be limited:\n\n• "
                    + "\n• ".join(warnings)
                    + "\n\nFull Check Details:\n" + "\n".join(checks)
                )
        else:
            self.status_var.set("Self-Diagnostic OK — All dependencies & folders ready.")
            self.append_log("  Result: HEALTHY (0 Fatal, 0 Errors, 0 Warnings)\n\n", "success")
            if not startup:
                messagebox.showinfo(
                    "Self-Diagnostic Passed — All Systems Healthy",
                    "All dependencies, runtimes, and folders are verified and ready!\n\n" + "\n".join(checks)
                )

    def parse_progress_from_line(self, line):
        """Parse yt-dlp stdout line for download percentage, speed, ETA, or post-processing steps."""
        stripped = line.strip()
        if not stripped:
            return

        if stripped.startswith("[download] Got error:"):
            self.status_var.set(f"Network/CDN stall detected — {stripped.replace('[download] ', '')}")
            return

        # Check for playlist item progress
        item_match = re.search(r"\[download\]\s+Downloading item (\d+) of (\d+)", stripped)
        if item_match:
            cur_item, total_items = item_match.group(1), item_match.group(2)
            self.status_var.set(f"Downloading Playlist Item {cur_item} of {total_items}...")
            return

        # Check for download percentage line
        pct_match = re.search(r"\[download\]\s+(\d+(?:\.\d+)?)%\s+of\s+(.+)", stripped)
        if pct_match:
            try:
                pct = float(pct_match.group(1))
                details = pct_match.group(2)
                self.progress_var.set(min(max(pct, 0.0), 100.0))
                self.pct_var.set(f"{pct:.1f}%")
                self.status_var.set(f"Downloading: {pct:.1f}% of {details}")
            except ValueError:
                pass
            return

        # Check for 100% completion line
        if stripped.startswith("[download] 100%"):
            self.progress_var.set(100.0)
            self.pct_var.set("100.0%")
            self.status_var.set(stripped.replace("[download] ", "Download complete: "))
            return

        # Check for already downloaded message
        if "[download]" in stripped and "has already been downloaded" in stripped:
            self.progress_var.set(100.0)
            self.pct_var.set("100.0%")
            self.status_var.set("File has already been downloaded.")
            return

        # Check for FFmpeg post-processing stages
        for prefix, label in (
            ("[Merger]", "FFmpeg: Merging video and audio streams (e.g. 4K/2K/1080p)..."),
            ("[VideoRemuxer]", "FFmpeg: Remuxing video container..."),
            ("[VideoConvertor]", "FFmpeg: Converting / recoding video format..."),
            ("[ExtractAudio]", "FFmpeg: Extracting high-quality audio track..."),
            ("[EmbedSubtitle]", "FFmpeg: Embedding subtitles into media file..."),
            ("[EmbedThumbnail]", "FFmpeg: Embedding cover thumbnail..."),
            ("[ThumbnailsConvertor]", "FFmpeg: Saving thumbnail image file..."),
            ("[Metadata]", "FFmpeg: Writing media metadata..."),
        ):
            if stripped.startswith(prefix):
                self.status_var.set(label)
                return

    def validate_url(self, url):
        """Validate user URL input and return (is_valid, error_message)."""
        if not url:
            return False, "URL cannot be empty.\n\nPlease paste or enter a valid video or playlist URL (e.g. YouTube, Bilibili, TikTok, Twitch, etc.)."
        if " " in url:
            return False, "URL contains spaces.\n\nPlease enter a single valid URL without spaces (or use 'Custom yt-dlp Syntax' for extra flags)."
        if not re.match(r"^[a-zA-Z][a-zA-Z0-9+\-.]*://[^\s/$.?#].[^\s]*$", url):
            return False, (
                f"The entered URL does not appear to be valid:\n{url}\n\n"
                "Please include the full address starting with https:// or http://."
            )
        return True, ""

    def config_has_custom_output(self):
        """Check whether yt-dlp.conf contains an active (uncommented) -o/--output or -P/--paths rule."""
        if not self.use_conf_var.get() or not os.path.isfile(self.conf_path):
            return False, False
        has_o = False
        has_p = False
        try:
            with open(self.conf_path, "r", encoding="utf-8", errors="replace") as f:
                for raw_line in f:
                    line = raw_line.strip()
                    if not line or line.startswith("#"):
                        continue
                    if line.startswith("-o ") or line.startswith("--output ") or line.startswith("-o=") or line.startswith("--output="):
                        has_o = True
                    if line.startswith("-P ") or line.startswith("--paths ") or line.startswith("-P=") or line.startswith("--paths="):
                        has_p = True
        except Exception:
            pass
        return has_o, has_p

    def set_running_state(self, running):
        self.is_running = running
        if running:
            self.btn_dl.config(state=tk.DISABLED)
            self.btn_upd.config(state=tk.DISABLED)
            self.btn_cancel.config(state=tk.NORMAL)
        else:
            self.btn_dl.config(state=tk.NORMAL)
            self.btn_upd.config(state=tk.NORMAL)
            self.btn_cancel.config(state=tk.DISABLED)

    def parse_custom_syntax(self, raw_syntax):
        """Parse custom CLI syntax string safely into argument list."""
        if not raw_syntax:
            return True, []
        try:
            tokens = shlex.split(raw_syntax, posix=False)
            cleaned = [
                tok[1:-1] if (len(tok) >= 2 and tok[0] == tok[-1] and tok[0] in ('"', "'")) else tok
                for tok in tokens
            ]
            # Strip leading 'yt-dlp' or 'yt-dlp.exe' if user pasted a full command example
            if cleaned and cleaned[0].lower() in ("yt-dlp", "yt-dlp.exe"):
                cleaned = cleaned[1:]
            return True, cleaned
        except ValueError as e:
            return False, f"Syntax error in Custom yt-dlp Syntax:\n{e}\n\nPlease check for unclosed quotation marks."

    def _assemble_download_cmd(self, url, choice, preset, mode_type, output_dir, cookies_args, custom_args, force_hls_fallback=False):
        """Assemble full yt-dlp command list for primary execution or HLS stall fallback."""
        cmd = [self.yt_dlp_path, "--newline", "--encoding", "utf-8"]

        if self.verbose_var.get():
            cmd.append("-v")

        if self.ffmpeg_arg:
            cmd.extend(self.ffmpeg_arg)

        if self.js_runtime_arg:
            cmd.extend(self.js_runtime_arg)

        has_custom_cookies = any(
            arg == "--cookies"
            or arg.startswith("--cookies=")
            or arg == "--cookies-from-browser"
            or arg.startswith("--cookies-from-browser=")
            for arg in custom_args
        )
        if cookies_args and not has_custom_cookies:
            cmd.extend(cookies_args)

        # Configuration file handling
        if self.use_conf_var.get() and os.path.isfile(self.conf_path):
            cmd.extend(["--config-locations", self.conf_path])
        else:
            cmd.append("--ignore-config")

        has_custom_o, has_custom_p = self.config_has_custom_output()
        is_playlist = self.playlist_var.get() or preset.get("playlist", False)
        net_args = self.build_network_mitigation_args(url, custom_args, force_hls_fallback=force_hls_fallback)

        if mode_type == "custom":
            if net_args:
                cmd.extend(net_args)
            if not has_custom_p and "-P" not in custom_args and "--paths" not in custom_args:
                cmd.extend(["-P", output_dir])
            cmd.extend(custom_args)
            if url:
                cmd.append(url)
        else:
            # Playlist vs Single item handling
            if is_playlist:
                cmd.extend(["--yes-playlist", "--ignore-errors"])
            else:
                cmd.append("--no-playlist")

            # Preset format/quality args (applied BEFORE net_args so -S proto:m3u8 keeps H.264/res tie-breakers)
            cmd.extend(preset.get("args", []))

            if net_args:
                cmd.extend(net_args)

            # Always embed metadata on standard video/audio presets
            cmd.append("--embed-metadata")

            # Subtitle options (applicable primarily to video, or saving standalone subs)
            sub_langs = self.sub_langs_var.get().strip() or "en.*,en"
            want_embed_subs = self.embed_subs_var.get() and (mode_type == "video")
            want_write_subs = self.write_subs_var.get()

            if want_embed_subs or want_write_subs:
                cmd.extend(["--sub-langs", sub_langs])
                if self.auto_subs_var.get():
                    cmd.append("--write-auto-subs")
                if want_embed_subs:
                    cmd.append("--embed-subs")
                if want_write_subs:
                    cmd.extend(["--write-subs", "--convert-subs", "srt"])

            # Thumbnail options (embed and/or save thumbnail file in same directory as video)
            if self.embed_thumb_var.get() and "--recode-video" not in preset.get("args", []):
                cmd.append("--embed-thumbnail")
            if self.write_thumb_var.get():
                cmd.extend(["--write-thumbnail", "--convert-thumbnails", "png"])

            # Output directory & filename template (saves video, thumbnail, and subtitles in same folder)
            if not has_custom_p and "-P" not in custom_args and "--paths" not in custom_args:
                cmd.extend(["-P", output_dir])
            if not has_custom_o and "-o" not in custom_args and "--output" not in custom_args:
                if is_playlist:
                    cmd.extend(["-o", "%(playlist)s/%(playlist_index)02d - %(title)s.%(ext)s"])
                else:
                    cmd.extend(["-o", "%(title)s.%(ext)s"])

            # Append any extra flags from the Custom yt-dlp Syntax box
            if custom_args:
                cmd.extend(custom_args)

            cmd.append(url)

        return cmd

    def start_download(self):
        if self.is_running:
            return

        # Re-verify dependencies first
        self.detect_dependencies()
        self.update_dependency_banner()

        if not os.path.isfile(self.yt_dlp_path):
            msg = f"yt-dlp.exe was not found at:\n{self.yt_dlp_path}\n\nThis is a FATAL error: downloads cannot run without yt-dlp.exe."
            self.append_log(f"[FATAL] {msg}\n", "fatal")
            messagebox.showerror("Fatal Error — Missing yt-dlp.exe", msg)
            return

        choice = self.choice_var.get()
        preset = self.download_options.get(choice, {"args": [], "type": "video", "playlist": False})
        mode_type = preset.get("type", "video")

        # Parse always-visible Custom yt-dlp Syntax field
        raw_custom = self.custom_syntax_var.get().strip()
        ok_syntax, custom_args_or_err = self.parse_custom_syntax(raw_custom)
        if not ok_syntax:
            self.append_log(f"[ERROR] {custom_args_or_err}\n", "error")
            messagebox.showerror("Simple Error — Invalid Custom Syntax", custom_args_or_err)
            return
        custom_args = custom_args_or_err

        url = self.url_entry.get().strip()
        # In Custom / Direct CLI Command mode, allow running without URL entry if user provided URL/flags in custom syntax
        if mode_type == "custom" and not url and custom_args:
            pass
        else:
            is_valid_url, url_err = self.validate_url(url)
            if not is_valid_url:
                self.append_log(f"[ERROR] Invalid URL input - {url_err.splitlines()[0]}\n", "error")
                messagebox.showerror("Simple Error — Invalid URL Input", url_err)
                return

        # Validate & create output folder
        output_dir = self.output_dir_var.get().strip()
        if not output_dir:
            output_dir = self.default_download_dir
            self.output_dir_var.set(output_dir)

        try:
            os.makedirs(output_dir, exist_ok=True)
        except Exception as e:
            msg = f"Could not create or access the selected output folder:\n{output_dir}\n\nReason: {e}"
            self.append_log(f"[ERROR] {msg}\n", "error")
            messagebox.showerror("Simple Error — Output Directory Error", msg)
            return

        # Validate Cookies (Auth) selection
        ok_cookies, cookies_args_or_err, _ = self.get_cookies_args()
        if not ok_cookies:
            self.append_log(f"[ERROR] {cookies_args_or_err}\n", "error")
            messagebox.showerror("Simple Error — Cookies Configuration", cookies_args_or_err)
            return
        cookies_args = cookies_args_or_err

        cmd = self._assemble_download_cmd(
            url, choice, preset, mode_type, output_dir, cookies_args, custom_args, force_hls_fallback=False
        )

        fallback_cmd = None
        if (
            self.auto_fallback_var.get()
            and self.is_youtube_url(url)
            and self.net_mode_var.get() != "YouTube Anti-Stall (IPv4 + HLS m3u8 + 4x Frag)"
        ):
            fallback_cmd = self._assemble_download_cmd(
                url, choice, preset, mode_type, output_dir, cookies_args, custom_args, force_hls_fallback=True
            )

        self.progress_var.set(0.0)
        self.pct_var.set("0.0%")
        self.status_var.set("Starting yt-dlp...")
        self.cancel_requested = False
        self.set_running_state(True)

        threading.Thread(
            target=self.worker_run_cmd,
            args=(cmd, "download", fallback_cmd),
            daemon=True
        ).start()

    def start_update(self):
        if self.is_running:
            return

        self.detect_dependencies()
        if not os.path.isfile(self.yt_dlp_path):
            messagebox.showerror("Fatal Error — Missing yt-dlp.exe", f"Cannot find yt-dlp.exe at:\n{self.yt_dlp_path}")
            return

        # Extract yt-dlp.exe next to yt-dlp-gui.exe if running from single-file _MEIPASS so update persists
        external_ytdlp = os.path.join(self.app_dir, "yt-dlp.exe")
        if getattr(sys, "frozen", False) and os.path.normcase(self.yt_dlp_path) != os.path.normcase(external_ytdlp):
            try:
                shutil.copy2(self.yt_dlp_path, external_ytdlp)
                self.yt_dlp_path = external_ytdlp
            except Exception as e:
                messagebox.showwarning(
                    "Warning — Portable Update",
                    f"Could not copy yt-dlp.exe to the application directory for persistent update:\n{e}"
                )

        cmd = [self.yt_dlp_path, "--update", "--newline", "--encoding", "utf-8"]
        if self.verbose_var.get():
            cmd.append("-v")
        if self.ffmpeg_arg:
            cmd.extend(self.ffmpeg_arg)

        self.progress_var.set(0.0)
        self.pct_var.set("0.0%")
        self.status_var.set("Checking for yt-dlp updates...")
        self.cancel_requested = False
        self.set_running_state(True)

        threading.Thread(
            target=self.worker_run_cmd,
            args=(cmd, "update"),
            daemon=True
        ).start()

    def _terminate_process_tree(self, proc):
        """Terminate a subprocess and its child tree safely with bounded timeouts."""
        if proc is None:
            return
        try:
            if sys.platform == "win32":
                startupinfo = subprocess.STARTUPINFO()
                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                subprocess.run(
                    ["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    startupinfo=startupinfo,
                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000),
                    timeout=2
                )
            else:
                proc.terminate()
        except Exception:
            pass
        try:
            if proc.poll() is None:
                proc.kill()
            proc.wait(timeout=3)
        except Exception:
            pass

    def cancel_task(self):
        if not self.is_running or not self.current_process:
            return
        self.cancel_requested = True
        self.status_var.set("Cancelling process...")
        self._terminate_process_tree(self.current_process)

    def worker_run_cmd(self, cmd, task_type, fallback_cmd=None):
        """Background thread executing yt-dlp.exe and pushing events to self.msg_queue."""
        self.msg_queue.put(("clear_log", None))

        header_lines = [
            f"[Info] Task Started : {task_type.upper()}\n",
            f"[Info] Mode Selected: {self.choice_var.get()} (Playlist={'Yes' if self.playlist_var.get() else 'No'})\n",
            f"[Info] Output Folder: {self.output_dir_var.get()}\n",
            f"[Info] Cookies Auth : {self.cookies_mode_var.get()}\n",
            f"[Info] Network Mode : {self.net_mode_var.get()} (Auto-HLS Fallback={'Enabled' if fallback_cmd else 'Off'})\n",
            f"[Info] FFmpeg Suite : {'OK (' + self.ffmpeg_dir + ')' if self.has_ffmpeg else 'WARNING: NOT FOUND'}\n",
            f"[Info] JS Runtime   : {self.js_runtime_label}\n",
            f"[Info] Command Line : {' '.join(shlex.quote(c) for c in cmd)}\n",
            "-" * 88 + "\n"
        ]
        for hline in header_lines:
            self.msg_queue.put(("log", (hline, "info" if not hline.startswith("-") else "debug")))

        error_lines = []
        warning_lines = []
        fatal_lines = []
        returncode = -1

        def execute_attempt(attempt_cmd, allow_fallback):
            startupinfo = None
            creationflags = 0
            if sys.platform == "win32":
                startupinfo = subprocess.STARTUPINFO()
                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)

            env = os.environ.copy()
            env["PYTHONIOENCODING"] = "utf-8"
            env["PYTHONUTF8"] = "1"

            proc = subprocess.Popen(
                attempt_cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                bufsize=1,
                startupinfo=startupinfo,
                creationflags=creationflags,
                env=env,
                cwd=self.app_dir
            )
            self.current_process = proc

            cdn_stall_count = 0
            pending_bare_error = False
            for line in proc.stdout:
                self.msg_queue.put(("output_line", line))
                stripped = line.strip()
                lower_stripped = stripped.lower()
                if stripped == "ERROR:":
                    pending_bare_error = True
                elif pending_bare_error and stripped:
                    error_lines.append(f"ERROR: {stripped}")
                    pending_bare_error = False
                elif (
                    stripped.startswith("ERROR:")
                    or "yt-dlp.exe: error:" in lower_stripped
                    or ("got error:" in lower_stripped and "giving up after" in lower_stripped)
                ):
                    error_lines.append(stripped)
                elif stripped.startswith("WARNING:"):
                    warning_lines.append(stripped)

                if allow_fallback and not self.cancel_requested and "[download] got error:" in lower_stripped:
                    if any(tok in lower_stripped for tok in (
                        "timed out", "connectionreseterror", "connection aborted", "incompleteread", "remotedisconnected"
                    )):
                        cdn_stall_count += 1
                        if cdn_stall_count >= 2:
                            self._terminate_process_tree(proc)
                            try:
                                proc.stdout.close()
                            except Exception:
                                pass
                            return "fallback", 0

            if pending_bare_error:
                error_lines.append("ERROR: Execution failed.")
            proc.wait()
            return "done", proc.returncode

        try:
            outcome, returncode = execute_attempt(cmd, allow_fallback=(fallback_cmd is not None))
            if outcome == "fallback" and fallback_cmd is not None and not self.cancel_requested:
                error_lines.clear()
                warning_lines.clear()
                fatal_lines.clear()
                self.msg_queue.put(("status", "CDN timed out 2x — auto-switching to YouTube Anti-Stall HLS mode..."))
                self.msg_queue.put(("log", (
                    "\n[WARNING] Detected 2 consecutive CDN Read timed out stalls on direct stream.\n"
                    "[Info] Auto-switching to YouTube Anti-Stall HLS mode (IPv4 + m3u8 + 4x fragments)...\n"
                    f"[Info] Fallback Command: {' '.join(shlex.quote(c) for c in fallback_cmd)}\n"
                    + "-" * 88 + "\n",
                    "warning"
                )))
                _, returncode = execute_attempt(fallback_cmd, allow_fallback=False)
        except FileNotFoundError as e:
            f_text = f"[FATAL] Executable could not be launched (File Not Found): {e}"
            fatal_lines.append(f_text)
            self.msg_queue.put(("log", (f_text + "\n", "fatal")))
        except PermissionError as e:
            f_text = f"[FATAL] OS Permission denied when launching yt-dlp.exe: {e}"
            fatal_lines.append(f_text)
            self.msg_queue.put(("log", (f_text + "\n", "fatal")))
        except Exception as e:
            err_text = f"ERROR: Failed to execute process: {e}"
            error_lines.append(err_text)
            self.msg_queue.put(("log", (err_text + "\n", "error")))
        finally:
            self.current_process = None
            self.msg_queue.put(("finished", (task_type, returncode, fatal_lines, error_lines, warning_lines)))

    def process_queue(self):
        """Poll messages from the background thread safely on the main Tkinter loop."""
        try:
            while True:
                msg_type, payload = self.msg_queue.get_nowait()
                if msg_type == "clear_log":
                    self.log.delete("1.0", tk.END)
                elif msg_type == "status":
                    self.status_var.set(payload)
                elif msg_type == "log":
                    text, tag = payload
                    self.append_log(text, tag)
                elif msg_type == "output_line":
                    self.append_log(payload)
                    self.parse_progress_from_line(payload)
                elif msg_type == "finished":
                    task_type, returncode, fatal_lines, error_lines, warning_lines = payload
                    self.handle_task_finished(task_type, returncode, fatal_lines, error_lines, warning_lines)
        except queue.Empty:
            pass
        finally:
            self.root.after(50, self.process_queue)

    def handle_task_finished(self, task_type, returncode, fatal_lines, error_lines, warning_lines):
        """Classify task completion into Fatal Error, Simple Error, Warning, or Clean Success."""
        self.set_running_state(False)
        self.update_dependency_banner()

        if self.cancel_requested:
            self.status_var.set("Cancelled by user.")
            self.append_log("\n--- Cancelled by User ---\n", "warning")
            return

        # Tier 1: Fatal Error (binary missing/unlaunchable)
        if fatal_lines:
            self.status_var.set("FATAL ERROR: Binary execution failed!")
            self.append_log("\n--- FATAL ERROR: Process Could Not Run ---\n", "fatal")
            messagebox.showerror(
                "Fatal Error",
                "A fatal system/binary error occurred:\n\n" + "\n\n".join(fatal_lines)
            )
            return

        # Tier 2: Simple Error (non-zero exit code)
        if returncode != 0:
            self.status_var.set(f"Error (Exit Code: {returncode}) — Check message or log.")
            self.append_log(f"\n--- Process Exited with Error (Exit Code: {returncode}) ---\n", "error")
            summary = "\n\n".join(error_lines[:4]) if error_lines else (
                f"yt-dlp exited with code {returncode}.\nPlease check the verbose log for details."
            )
            joined_err = "\n".join(error_lines).lower()
            if any(k in joined_err for k in ("could not copy chrome cookie", "dpapi", "failed to decrypt", "cookie database")):
                summary += (
                    "\n\nTip: Chrome/Edge on Windows may lock or encrypt cookies while open. "
                    "Close the browser completely, try Firefox, or export a cookies.txt file and select 'Cookies File (.txt)' in Cookies (Auth)."
                )
            elif any(k in joined_err for k in ("could not authenticate", "nsfw", "age-restricted", "protected", "sign in", "log in", "twitter", "x.com", "guest token")):
                summary += (
                    "\n\nTip: Twitter/X and login-gated videos often require authentication. "
                    "Select your logged-in browser or a cookies.txt file in the 'Cookies (Auth)' dropdown above."
                )
            elif any(k in joined_err for k in ("timed out", "googlevideo.com", "connectionreseterror", "incompleteread")):
                summary += (
                    "\n\nTip: Connection to the media CDN timed out repeatedly. "
                    "Switch 'Network / CDN' to 'YouTube Anti-Stall (IPv4 + HLS m3u8 + 4x Frag)', "
                    "check if VPN/DPI tools (e.g. GoodbyeDPI/Zapret) are interfering, or click 'Update yt-dlp'."
                )
            messagebox.showerror(
                "Error Detected",
                f"The {task_type} could not be completed due to an error:\n\n{summary}"
            )
            return

        # Tier 3: Completed with non-fatal warnings/skipped playlist items
        self.progress_var.set(100.0)
        self.pct_var.set("100.0%")

        if error_lines:
            # e.g., playlist succeeded with --ignore-errors where 1 item was private
            self.status_var.set(f"Completed with {len(error_lines)} skipped/non-fatal error(s).")
            self.append_log(f"\n--- Finished with {len(error_lines)} Non-Fatal Error(s) (Exit Code: 0) ---\n", "warning")
            messagebox.showwarning(
                "Completed with Warnings / Skipped Items",
                "The task finished, but some items or post-processing steps reported issues:\n\n"
                + "\n\n".join(error_lines[:3])
            )
        elif warning_lines:
            self.status_var.set(f"Completed successfully (with {len(warning_lines)} minor warning(s) in log).")
            self.append_log(f"\n--- Finished Successfully with {len(warning_lines)} Warning(s) (Exit Code: 0) ---\n", "success")
        else:
            if task_type == "update":
                self.status_var.set("yt-dlp update check completed successfully.")
                self.append_log("\n--- Update Finished Successfully (Exit Code: 0) ---\n", "success")
            else:
                self.status_var.set("Download & post-processing completed successfully!")
                self.append_log("\n--- Finished Successfully (Exit Code: 0) ---\n", "success")

    def show_supported_sites_dialog(self):
        """Dialog to browse & search all 1,744+ websites supported by yt-dlp (including Bilibili, YouTube, etc.)."""
        dlg = tk.Toplevel(self.root)
        dlg.title(f"Supported Websites & Apps Explorer — {APP_NAME}")
        dlg.geometry("760x540")
        dlg.minsize(640, 420)
        dlg.transient(self.root)

        top = ttk.Frame(dlg, padding=(12, 8))
        top.pack(fill=tk.X)

        hdr_lbl = ttk.Label(
            top,
            text="Supported Websites & Apps (YouTube, Bilibili/Bstation, TikTok, Twitch, Twitter/X, SoundCloud & 1,740+ more)",
            font=("Segoe UI", 10, "bold"),
            justify=tk.LEFT
        )
        hdr_lbl.pack(anchor="w", fill=tk.X)
        tip_lbl = ttk.Label(
            top,
            text="Tip for Twitter/X, Bilibili & Member Videos: Use the 'Cookies (Auth)' dropdown in the main window (Browser or cookies.txt) when a post or high-res stream requires login.",
            font=("Segoe UI", 8),
            justify=tk.LEFT
        )
        tip_lbl.pack(anchor="w", fill=tk.X, pady=(2, 6))
        top.bind(
            "<Configure>",
            lambda e: (
                hdr_lbl.config(wraplength=max(300, e.width - 24)),
                tip_lbl.config(wraplength=max(300, e.width - 24))
            )
        )

        search_row = ttk.Frame(top)
        search_row.pack(fill=tk.X)
        count_var = tk.StringVar(value="Loading extractors from yt-dlp.exe...")
        ttk.Label(search_row, textvariable=count_var, font=("Segoe UI", 8, "bold")).pack(side=tk.RIGHT, padx=(8, 0))
        ttk.Label(search_row, text="Filter / Search Site:").pack(side=tk.LEFT, padx=(0, 6))
        search_var = tk.StringVar(value="")
        search_entry = ttk.Entry(search_row, textvariable=search_var)
        search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)

        body = ttk.Frame(dlg, padding=(12, 4))
        body.pack(fill=tk.BOTH, expand=True)

        site_text = scrolledtext.ScrolledText(body, font=("Consolas", 9))
        site_text.pack(fill=tk.BOTH, expand=True)

        all_extractors = []

        def render_filter(*_):
            query = search_var.get().strip().lower()
            filtered = [ex for ex in all_extractors if query in ex.lower()] if query else all_extractors
            site_text.config(state=tk.NORMAL)
            site_text.delete("1.0", tk.END)
            site_text.insert("1.0", "\n".join(filtered))
            site_text.config(state=tk.DISABLED)
            count_var.set(f"Showing {len(filtered)} of {len(all_extractors)} extractors")

        def load_extractors():
            nonlocal all_extractors
            try:
                startupinfo = None
                creationflags = 0
                if sys.platform == "win32":
                    startupinfo = subprocess.STARTUPINFO()
                    startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                    creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
                res = subprocess.run(
                    [self.yt_dlp_path, "--list-extractors"],
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    startupinfo=startupinfo,
                    creationflags=creationflags,
                    timeout=15
                )
                lines = [ln.strip() for ln in res.stdout.splitlines() if ln.strip()]
                all_extractors = lines
            except Exception as e:
                all_extractors = [f"Error loading extractors: {e}"]
            dlg.after(0, render_filter)

        search_var.trace_add("write", render_filter)
        threading.Thread(target=load_extractors, daemon=True).start()

        footer = ttk.Frame(dlg, padding=(12, 8))
        footer.pack(fill=tk.X)
        ttk.Button(footer, text="Filter: Twitter / X", command=lambda: search_var.set("twitter")).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(footer, text="Filter: Bilibili", command=lambda: search_var.set("bili")).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(footer, text="Filter: YouTube", command=lambda: search_var.set("youtube")).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(footer, text="Filter: TikTok / Twitch", command=lambda: search_var.set("tiktok")).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(footer, text="Show All", command=lambda: search_var.set("")).pack(side=tk.LEFT)
        ttk.Button(footer, text="Close", command=dlg.destroy).pack(side=tk.RIGHT)

    def open_config_editor(self):
        """Open an in-app modal editor to view/edit/reset yt-dlp.conf."""
        editor = tk.Toplevel(self.root)
        editor.title("Manage Custom Configuration (yt-dlp.conf)")
        editor.geometry("740x520")
        editor.minsize(600, 400)
        editor.transient(self.root)
        editor.grab_set()

        top_info = ttk.Frame(editor, padding=(10, 8))
        top_info.pack(fill=tk.X)
        path_lbl = ttk.Label(
            top_info,
            text=f"Configuration File Path: {self.conf_path}",
            font=("Segoe UI", 9, "bold"),
            justify=tk.LEFT
        )
        path_lbl.pack(anchor="w", fill=tk.X)
        desc_lbl = ttk.Label(
            top_info,
            text="Add any persistent custom yt-dlp options below (one option per line, '#' for comments).",
            font=("Segoe UI", 8),
            justify=tk.LEFT
        )
        desc_lbl.pack(anchor="w", fill=tk.X, pady=(2, 0))
        top_info.bind(
            "<Configure>",
            lambda e: (
                path_lbl.config(wraplength=max(300, e.width - 20)),
                desc_lbl.config(wraplength=max(300, e.width - 20))
            )
        )

        txt_frame = ttk.Frame(editor, padding=(10, 4))
        txt_frame.pack(fill=tk.BOTH, expand=True)

        conf_text = scrolledtext.ScrolledText(txt_frame, font=("Consolas", 10), wrap=tk.NONE)
        conf_text.pack(fill=tk.BOTH, expand=True)

        try:
            if os.path.isfile(self.conf_path):
                with open(self.conf_path, "r", encoding="utf-8", errors="replace") as f:
                    conf_text.insert("1.0", f.read())
            else:
                conf_text.insert("1.0", DEFAULT_CONF_CONTENT)
        except Exception as e:
            messagebox.showerror("Read Error", f"Failed to read yt-dlp.conf:\n{e}", parent=editor)

        btn_bar = ttk.Frame(editor, padding=(10, 8))
        btn_bar.pack(fill=tk.X)

        def save_conf():
            content = conf_text.get("1.0", tk.END)
            try:
                with open(self.conf_path, "w", encoding="utf-8") as f:
                    f.write(content.rstrip() + "\n")
                self.append_log(f"[Info] Saved custom configuration to {self.conf_path}\n", "info")
                messagebox.showinfo("Saved", "yt-dlp.conf saved successfully.", parent=editor)
                editor.destroy()
            except Exception as e:
                messagebox.showerror("Save Error", f"Failed to save yt-dlp.conf:\n{e}", parent=editor)

        def reset_conf():
            if messagebox.askyesno(
                "Reset Default Config",
                "Are you sure you want to reset yt-dlp.conf to the default template?",
                parent=editor
            ):
                conf_text.delete("1.0", tk.END)
                conf_text.insert("1.0", DEFAULT_CONF_CONTENT)

        def open_external():
            try:
                if not os.path.isfile(self.conf_path):
                    with open(self.conf_path, "w", encoding="utf-8") as f:
                        f.write(DEFAULT_CONF_CONTENT)
                if sys.platform == "win32":
                    os.startfile(self.conf_path)
            except Exception as e:
                messagebox.showerror("Error", f"Could not open external editor:\n{e}", parent=editor)

        ttk.Button(btn_bar, text="Save & Close", command=save_conf).pack(side=tk.RIGHT, padx=(5, 0))
        ttk.Button(btn_bar, text="Cancel", command=editor.destroy).pack(side=tk.RIGHT)
        ttk.Button(btn_bar, text="Reset to Default", command=reset_conf).pack(side=tk.LEFT)
        ttk.Button(btn_bar, text="Open in External Editor", command=open_external).pack(side=tk.LEFT, padx=(6, 0))

    def show_changelog_dialog(self):
        """Display the project & portable build changelog in a dialog."""
        dlg = tk.Toplevel(self.root)
        dlg.title(f"Changelog & Version Info — {APP_NAME} v{APP_VERSION}")
        dlg.geometry("760x540")
        dlg.transient(self.root)

        header = ttk.Frame(dlg, padding=(12, 8))
        header.pack(fill=tk.X)
        if self.header_logo_photo is not None:
            ttk.Label(header, image=self.header_logo_photo).pack(side=tk.LEFT, padx=(0, 10))
        h_text = ttk.Frame(header)
        h_text.pack(side=tk.LEFT, fill=tk.X, expand=True)
        ttk.Label(
            h_text,
            text=f"{APP_NAME} v{APP_VERSION} (Release Date: {APP_RELEASE_DATE})",
            font=("Segoe UI", 11, "bold")
        ).pack(anchor="w")
        ttk.Label(
            h_text,
            text="Portable Windows Edition • Priority Target: Windows 10 & Windows 11 (64-bit)",
            font=("Segoe UI", 9)
        ).pack(anchor="w", pady=(2, 0))

        body = ttk.Frame(dlg, padding=(12, 4))
        body.pack(fill=tk.BOTH, expand=True)

        changelog_view = scrolledtext.ScrolledText(body, font=("Consolas", 9), wrap=tk.WORD)
        changelog_view.pack(fill=tk.BOTH, expand=True)

        changelog_path = get_resource_path("CHANGELOG.md")
        content = FALLBACK_CHANGELOG
        if os.path.isfile(changelog_path):
            try:
                with open(changelog_path, "r", encoding="utf-8", errors="replace") as f:
                    content = f.read()
            except Exception:
                pass

        changelog_view.insert("1.0", content)
        changelog_view.config(state=tk.DISABLED)

        footer = ttk.Frame(dlg, padding=(12, 8))
        footer.pack(fill=tk.X)
        ttk.Button(footer, text="Close", command=dlg.destroy).pack(side=tk.RIGHT)

    def open_tutorial_file(self, parent=None):
        """Ensure HOW_TO_USE.txt exists next to the app and open it in the default text editor."""
        target_path = os.path.join(self.app_dir, "HOW_TO_USE.txt")
        try:
            if not os.path.isfile(target_path):
                bundled_tutorial = get_resource_path("HOW_TO_USE.txt")
                if os.path.isfile(bundled_tutorial) and os.path.normcase(bundled_tutorial) != os.path.normcase(target_path):
                    shutil.copy2(bundled_tutorial, target_path)
                else:
                    with open(target_path, "w", encoding="utf-8") as f:
                        f.write(FALLBACK_TUTORIAL)
            if sys.platform == "win32":
                os.startfile(target_path)
            else:
                subprocess.Popen(["xdg-open", target_path])
        except Exception as e:
            messagebox.showerror("Error", f"Could not open HOW_TO_USE.txt:\n{e}", parent=parent or self.root)

    def show_tutorial_dialog(self):
        """Display the quick-start tutorial & recipe guide in an in-app viewer."""
        dlg = tk.Toplevel(self.root)
        dlg.title(f"Quick Start & Tutorial — {APP_NAME} v{APP_VERSION}")
        dlg.geometry("780x580")
        dlg.minsize(640, 440)
        dlg.transient(self.root)

        header = ttk.Frame(dlg, padding=(12, 8))
        header.pack(fill=tk.X)
        if self.header_logo_photo is not None:
            ttk.Label(header, image=self.header_logo_photo).pack(side=tk.LEFT, padx=(0, 10))
        h_text = ttk.Frame(header)
        h_text.pack(side=tk.LEFT, fill=tk.X, expand=True)
        ttk.Label(
            h_text,
            text="How to Use Video Downloader GUI — Quick Start & Recipes",
            font=("Segoe UI", 11, "bold")
        ).pack(anchor="w")
        sub_lbl = ttk.Label(
            h_text,
            text="Press F1 anytime to open this guide, or read HOW_TO_USE.txt next to yt-dlp-gui.exe.",
            font=("Segoe UI", 9),
            justify=tk.LEFT
        )
        sub_lbl.pack(anchor="w", fill=tk.X, pady=(2, 0))
        h_text.bind(
            "<Configure>",
            lambda e: sub_lbl.config(wraplength=max(260, e.width - 10))
        )

        body = ttk.Frame(dlg, padding=(12, 4))
        body.pack(fill=tk.BOTH, expand=True)

        tutorial_view = scrolledtext.ScrolledText(body, font=("Consolas", 9), wrap=tk.WORD)
        tutorial_view.pack(fill=tk.BOTH, expand=True)

        tutorial_path = get_resource_path("HOW_TO_USE.txt")
        content = FALLBACK_TUTORIAL
        if os.path.isfile(tutorial_path):
            try:
                with open(tutorial_path, "r", encoding="utf-8", errors="replace") as f:
                    content = f.read()
            except Exception:
                pass

        tutorial_view.insert("1.0", content)
        tutorial_view.config(state=tk.DISABLED)

        footer = ttk.Frame(dlg, padding=(12, 8))
        footer.pack(fill=tk.X)
        ttk.Button(
            footer,
            text="Open HOW_TO_USE.txt in Notepad",
            command=lambda: self.open_tutorial_file(parent=dlg)
        ).pack(side=tk.LEFT)
        ttk.Button(footer, text="Close", command=dlg.destroy).pack(side=tk.RIGHT)

    def on_close(self):
        if self.is_running:
            if not messagebox.askyesno(
                "Download in Progress",
                "A download or update process is still running.\nDo you want to terminate it and exit?"
            ):
                return
            self.cancel_task()
        self.root.destroy()


if __name__ == "__main__":
    setup_windows_environment()
    root = tk.Tk()
    app = DownloaderApp(root)
    root.mainloop()
