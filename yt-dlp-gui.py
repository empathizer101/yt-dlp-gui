import ctypes
import datetime
import json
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
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
import zipfile

APP_NAME = "Video Downloader GUI"
APP_VERSION = "1.3.1"
APP_RELEASE_DATE = "2026-12-07"
APP_AUTHOR = "empathizer101"
APP_REPO_URL = "https://github.com/empathizer101/yt-dlp-gui"
DEFAULT_DOWNLOAD_FOLDER_NAME = "yt-dlp-download"
FFMPEG_RELEASES_API = "https://api.github.com/repos/yt-dlp/FFmpeg-Builds/releases/latest"

THEME = {
    "bg_app": "#EBF0F6",
    "bg_card": "#F5F8FC",
    "bg_header": "#132238",
    "accent": "#98CCD3",
    "primary": "#364E68",
    "primary_hover": "#132238",
    "fg_dark": "#132238",
    "fg_muted": "#364E68",
    "fg_light": "#EBF0F6",
    "console_bg": "#132238",
    "console_fg": "#EBF0F6",
}

DEFAULT_CONF_CONTENT = """# ============================================================================
# yt-dlp Custom Configuration File (yt-dlp.conf)
# Managed by Video Downloader GUI (v1.3.1)
# ============================================================================
# Lines starting with # are comments. Add any custom yt-dlp CLI flags below
# (one option per line). These options are applied whenever "Use yt-dlp.conf"
# is enabled in Settings -> Advanced & Config.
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

## [v1.3.1] - 2026-12-07
- Added Session URL Download Status Indicator & Color Code Legend directly under the URL box (Blue: New Link, Amber: Downloading, Dark Green: Downloaded This Session, Red: Failed) so you immediately know whether a pasted URL has already been downloaded in the current session.
- Added comprehensive Step-by-Step Cookies & Login Setup Tutorial (Settings -> Auth & Network, Help menu) explaining why sites require cookies, Browser: Firefox vs. Windows Chrome/Edge DPAPI locks, and safe Incognito cookies.txt export.
- Upgraded authentication/cookie error popups with plain-English explanations and direct one-click buttons to open the Cookies Tutorial or Settings -> Auth & Network.
- Added pre-download existing-file detection: checks the resolved target filename before downloading and prompts you to Overwrite, save as Duplicate ('Name (1).ext'), or Cancel.

## [v1.3.0] - 2026-11-27
- Major UI/UX Rework with custom Light Arctic & Deep Navy theme (#EBF0F6, #98CCD3, #364E68, #132238).
- Streamlined Home screen: keeps only URL, Download Mode + Playlist toggle, Active Settings summary bar, action buttons, progress bar, and verbose console log up front.
- Added Menu bar (File, Tools, Help) and a dedicated 3-tab Settings modal (Output & Media, Auth & Network, Advanced & Config) with persistent gui-settings.json storage.
- Added built-in 'Update FFmpeg' button (checks yt-dlp/FFmpeg-Builds latest release, streams download with live progress, updates ffmpeg.exe & ffprobe.exe in ./ffmpeg/ while preserving QuickJS qjs.exe).
- Added dedicated 'About' page crediting @empathizer101 and upstream dependencies (yt-dlp, FFmpeg, QuickJS-NG, Python/Tkinter, PyInstaller).
- Published repository cleanly to GitHub (https://github.com/empathizer101/yt-dlp-gui).

## [v1.2.5] - 2026-11-25
- Fixed multi-line yt-dlp ERROR capture and tightened YouTube HTTP chunking to 2M with 2-timeout Auto-HLS fallback.

## [v1.2.4] - 2026-11-25
- Added Network / CDN mitigation selector (Recommended Force IPv4 + Chunked CDN, YouTube Anti-Stall HLS) and live Auto-Switch to HLS fallback.

## [v1.2.3] - 2026-11-24
- Added standalone HOW_TO_USE.txt manual and in-app Tutorial viewer (F1).

## [v1.2.2] - 2026-11-24
- Updated yt-dlp.exe to stable@2026.11.23 and added built-in Cookies (Auth) selector for Twitter/X and Bilibili.

## [v1.2.1] - 2026-10-21
- Fixed horizontal text clipping and enforced dynamic responsive minimum window sizing.

## [v1.2.0] - 2026-10-21
- Added 2K/4K presets, thumbnail/subtitle controls, audio-only music modes, playlists, custom logo, custom syntax field, and self-diagnostics.

## [v1.1.0] - 2026-10-21
- Bundled QuickJS-NG, added progress bar, verbose (-v) output, error popups, yt-dlp.conf manager, and yt-dlp-download folder.

## [v1.0.0] - 2026-02-02
- Initial release of Video Downloader GUI wrapper for yt-dlp.exe.
"""

FALLBACK_TUTORIAL = f"""================================================================================
  {APP_NAME} (v{APP_VERSION}) - QUICK START & TUTORIAL GUIDE
================================================================================

QUICK START (4 STEPS)
  1. Paste a video or playlist link into "Video / Playlist URL".
     Check the Link Status badge & Color Legend right below the URL box:
       * Blue       -> New link (not downloaded yet in this session)
       * Amber      -> Currently downloading
       * Dark Green -> Already downloaded during this session!
       * Red        -> Previous attempt in this session failed
  2. Pick a format in "Download Mode" (e.g. Video MP4, 4K, 2K, Audio MP3, Playlist).
  3. Click [▶ Start Download]. If a matching file already exists in your folder,
     a prompt lets you choose Overwrite, Duplicate ('Name (1).ext'), or Cancel.
  4. Click [Open Folder] to open yt-dlp-download\\ and view your saved media.

STREAMLINED SETTINGS (⚙ Settings or Ctrl+,)
  * Output & Media   : Change Output Folder, Subtitles (default English en.*,en),
                       and Thumbnails (Embed or Save .png file).
  * Auth & Network   : Select Browser/File Cookies for Twitter/X, Bilibili, or
                       YouTube login checks (includes Step-by-Step Cookies Guide),
                       or switch Network / CDN mitigation.
  * Advanced & Config: Add extra CLI flags, toggle Verbose (-v), edit yt-dlp.conf,
                       or launch Self-Diagnostic / Supported Sites Explorer.

UPDATING ENGINES & SHORTCUTS
  * [↻ Update yt-dlp] : Updates yt-dlp.exe persistently next to the app.
  * [↻ Update FFmpeg] : Downloads the latest win64-gpl FFmpeg & FFprobe builds
                        from yt-dlp/FFmpeg-Builds while keeping QuickJS intact.
  * Shortcuts         : F1 = Tutorial | Ctrl+, = Settings | Help menu = Cookies Guide
"""

COOKIES_TUTORIAL_TEXT = """================================================================================
  COOKIES & LOGIN AUTHENTICATION GUIDE (YouTube, Twitter/X, Bilibili & More)
================================================================================

--------------------------------------------------------------------------------
SECTION 1 — WHY DO SOME VIDEOS REQUIRE COOKIES? (AND SAFETY TIPS)
--------------------------------------------------------------------------------
Most public videos download with Cookies set to "None". However, some websites
block anonymous downloads unless they see an active signed-in browser session:

  * YouTube       : "Sign in to confirm you're not a bot", 18+ age-restricted
                    videos, Channel Members-only streams, or Private videos.
  * Twitter / X   : NSFW/sensitive media, protected accounts, or guest limits.
  * Bilibili      : High-bitrate streams (1080p60 / 4K) and login-gated clips.
  * Instagram / TikTok / Twitch / Patreon: Subscriber or login-only posts.

WHY COOKIES INSTEAD OF TYPING YOUR PASSWORD OR OAUTH?
  yt-dlp intentionally does NOT ask for your account password or OAuth login
  directly. YouTube retired its old OAuth device flow because Google blocked it
  for third-party downloaders. Instead, exporting or reading your browser's
  session cookies proves to the site that YOU are already signed in legitimately
  inside your own web browser.

SAFETY RULES BEFORE YOU START:
  1. Leave Cookies set to "None" for normal public downloads — only enable
     cookies when a site specifically asks for authentication or bot check.
  2. NEVER share your cookies.txt file with anyone else (it contains active
     session tokens for your signed-in account).
  3. Optional best practice: For heavy batch/playlist downloading on YouTube,
     consider using a secondary throwaway Google account to avoid rate limits.

--------------------------------------------------------------------------------
SECTION 2 — METHOD A (FASTEST, NO EXTENSION NEEDED): Browser: Firefox
--------------------------------------------------------------------------------
If you use Mozilla Firefox on Windows, this is the quickest 3-step setup:

  Step 1: Open Firefox, go to YouTube / Twitter(X) / Bilibili, and sign in.
  Step 2: In Video Downloader GUI, click [⚙ Settings...] -> "Auth & Network".
  Step 3: Under Cookies, pick "Browser: Firefox" and click [Save & Close].

WHY DO CHROME / EDGE / BRAVE OFTEN FAIL ON WINDOWS?
  Chromium browsers on Windows (Chrome, Edge, Brave, Opera, Vivaldi) lock the
  Cookies database while running and protect keys with Windows DPAPI encryption.
  That often causes:
    "ERROR: Could not copy Chrome cookie database" or "Failed to decrypt with DPAPI"
  If you prefer Chrome or Edge, use Method B below to export a cookies.txt file
  once — it never suffers from Windows database locking!

--------------------------------------------------------------------------------
SECTION 3 — METHOD B (MOST RELIABLE FOR CHROME/EDGE/BRAVE): Export cookies.txt
--------------------------------------------------------------------------------
Follow these 5 steps for a rock-solid Netscape cookies.txt file that keeps
working without getting invalidated by YouTube cookie rotation:

  Step 1: Install a trusted Netscape cookie-exporter extension in your browser:
            * Chrome / Edge / Brave / Opera / Vivaldi:
              Search the Chrome Web Store for "Get cookies.txt LOCALLY"
              (allow it to run in Incognito/InPrivate under Extension Details).
            * Firefox:
              Search Firefox Add-ons for "cookies.txt" (Netscape format).

  Step 2: Open a NEW Incognito / InPrivate window (Ctrl+Shift+N in Chrome/Edge,
          or Ctrl+Shift+P in Firefox), go to the target site (e.g. youtube.com
          or x.com or bilibili.com), and SIGN IN inside that Incognito window.
          (Using a fresh Incognito session prevents your normal browsing tab from
          rotating/invalidating the exported cookie session!)

  Step 3: Navigate to a static page on that same site (for YouTube, open
          https://www.youtube.com/robots.txt in that same Incognito tab; for
          Twitter/X or Bilibili, stay on the logged-in home feed).

  Step 4: Click the "Get cookies.txt LOCALLY" extension icon in the toolbar,
          ensure Format is "Netscape" (default), and click Export -> save the
          file as "cookies.txt" (for example inside your yt-dlp-gui folder).
          IMPORTANT: Immediately CLOSE the Incognito window — do NOT click
          "Sign Out", or the exported cookies will stop working!

  Step 5: Back in Video Downloader GUI:
            * Open [⚙ Settings...] (or press Ctrl+,) -> "Auth & Network" tab.
            * Change the Cookies dropdown to "Cookies File (.txt)".
            * Click [Browse .txt...] and select your saved cookies.txt file.
            * Click [Save & Close], then click [▶ Start Download]!

--------------------------------------------------------------------------------
SECTION 4 — TROUBLESHOOTING COMMON AUTH & COOKIE ERRORS
--------------------------------------------------------------------------------
  * "Could not copy Chrome cookie database" / "Failed to decrypt with DPAPI":
      Close ALL Chrome/Edge windows (check system tray), switch to Firefox, or
      export cookies.txt using Method B above.
  * "Sign in to confirm you're not a bot" persists even with cookies.txt:
      Your exported YouTube cookie was rotated/expired. Repeat Method B inside a
      fresh Incognito window (open youtube.com/robots.txt before exporting, then
      close Incognito immediately) to capture a fresh non-rotated session.
  * "cookies.txt does not look like a Netscape format cookies file":
      Make sure your extension exported Netscape text format (starts with
      "# Netscape HTTP Cookie File"), NOT JSON format.
================================================================================
"""


def setup_windows_environment():
    """Enable High-DPI awareness and set explicit AppUserModelID so custom taskbar icon appears."""
    if sys.platform != "win32":
        return
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
            f"Empathizer101.YtDlpGui.Portable.{APP_VERSION}"
        )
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
        self.root.geometry("920x700")
        self.root.minsize(780, 580)

        self.app_dir = get_app_dir()
        self.default_download_dir = os.path.join(self.app_dir, DEFAULT_DOWNLOAD_FOLDER_NAME)
        self.conf_path = os.path.join(self.app_dir, "yt-dlp.conf")
        self.settings_path = os.path.join(self.app_dir, "gui-settings.json")

        # Keep references to PhotoImage objects to prevent garbage collection
        self.header_logo_photo = None
        self.about_logo_photo = None
        self.apply_window_icon()

        # Thread-safe communication queue and active process tracking
        self.msg_queue = queue.Queue()
        self.current_process = None
        self.is_running = False
        self.cancel_requested = False

        # Session URL tracking & indicator state
        self.session_url_history = {}
        self.active_download_url = ""
        self.url_var = tk.StringVar(value="")
        self.url_var.trace_add("write", lambda *_: self.update_url_session_indicator())

        # Download mode presets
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

        # Load persistent GUI settings before building UI variables
        saved = self.load_settings()
        self.output_dir_var = tk.StringVar(value=saved["output_dir"])
        self.embed_subs_var = tk.BooleanVar(value=saved["embed_subs"])
        self.write_subs_var = tk.BooleanVar(value=saved["write_subs"])
        self.auto_subs_var = tk.BooleanVar(value=saved["auto_subs"])
        self.sub_langs_var = tk.StringVar(value=saved["sub_langs"])
        self.embed_thumb_var = tk.BooleanVar(value=saved["embed_thumb"])
        self.write_thumb_var = tk.BooleanVar(value=saved["write_thumb"])
        self.cookies_mode_var = tk.StringVar(value=saved["cookies_mode"])
        self.cookies_file_var = tk.StringVar(value=saved["cookies_file"])
        self.net_mode_var = tk.StringVar(value=saved["net_mode"])
        self.auto_fallback_var = tk.BooleanVar(value=saved["auto_fallback"])
        self.custom_syntax_var = tk.StringVar(value=saved["custom_syntax"])
        self.verbose_var = tk.BooleanVar(value=saved["verbose"])
        self.use_conf_var = tk.BooleanVar(value=saved["use_conf"])
        self.ffmpeg_release_tag = saved["ffmpeg_release_tag"]

        # References for optional modal widgets (created when Settings dialog is open)
        self.cookies_file_entry = None
        self.btn_browse_cookies = None

        # Initialize folders, config file, theme, menu bar, and widgets
        self.ensure_default_download_dir()
        self.init_config_file()
        self.detect_dependencies()
        self.configure_styles()
        self.create_menu_bar()
        self.create_widgets()

        self.root.bind("<F1>", lambda e: self.show_tutorial_dialog())
        self.root.bind("<Control-comma>", lambda e: self.open_settings_dialog())
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self.root.after(50, self.process_queue)
        self.root.after(150, lambda: self.run_self_diagnostics(startup=True))

    def get_default_settings(self):
        return {
            "output_dir": self.default_download_dir,
            "embed_subs": True,
            "write_subs": False,
            "auto_subs": False,
            "sub_langs": "en.*,en",
            "embed_thumb": True,
            "write_thumb": False,
            "cookies_mode": "None",
            "cookies_file": "",
            "net_mode": "Recommended (Force IPv4 + Chunked CDN)",
            "auto_fallback": True,
            "custom_syntax": "",
            "verbose": True,
            "use_conf": True,
            "ffmpeg_release_tag": "",
        }

    def load_settings(self):
        """Load persistent GUI preferences from gui-settings.json, falling back safely to defaults."""
        defaults = self.get_default_settings()
        if not os.path.isfile(self.settings_path):
            return defaults
        try:
            with open(self.settings_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            if not isinstance(data, dict):
                return defaults
            merged = dict(defaults)
            for key, default_val in defaults.items():
                if key in data:
                    val = data[key]
                    if key == "output_dir":
                        merged[key] = str(val).strip() or self.default_download_dir
                    elif isinstance(default_val, bool):
                        merged[key] = bool(val)
                    else:
                        merged[key] = str(val)
            return merged
        except Exception:
            return defaults

    def save_settings(self):
        """Persist current GUI preferences to gui-settings.json."""
        payload = {
            "output_dir": self.output_dir_var.get().strip() or self.default_download_dir,
            "embed_subs": bool(self.embed_subs_var.get()),
            "write_subs": bool(self.write_subs_var.get()),
            "auto_subs": bool(self.auto_subs_var.get()),
            "sub_langs": self.sub_langs_var.get().strip() or "en.*,en",
            "embed_thumb": bool(self.embed_thumb_var.get()),
            "write_thumb": bool(self.write_thumb_var.get()),
            "cookies_mode": self.cookies_mode_var.get(),
            "cookies_file": self.cookies_file_var.get().strip(),
            "net_mode": self.net_mode_var.get(),
            "auto_fallback": bool(self.auto_fallback_var.get()),
            "custom_syntax": self.custom_syntax_var.get().strip(),
            "verbose": bool(self.verbose_var.get()),
            "use_conf": bool(self.use_conf_var.get()),
            "ffmpeg_release_tag": self.ffmpeg_release_tag,
        }
        try:
            with open(self.settings_path, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=2)
        except Exception:
            pass

    def configure_styles(self):
        """Apply the Light Arctic + Deep Navy ttk theme (#EBF0F6, #98CCD3, #364E68, #132238)."""
        self.root.configure(bg=THEME["bg_app"])
        self.root.option_add("*Menu.background", THEME["bg_card"])
        self.root.option_add("*Menu.foreground", THEME["fg_dark"])
        self.root.option_add("*Menu.activeBackground", THEME["primary"])
        self.root.option_add("*Menu.activeForeground", THEME["fg_light"])

        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except Exception:
            pass

        style.configure("TFrame", background=THEME["bg_app"])
        style.configure(
            "Card.TFrame",
            background=THEME["bg_card"],
            borderwidth=1,
            relief="solid",
            bordercolor=THEME["accent"],
        )
        style.configure("CardInner.TFrame", background=THEME["bg_card"])
        style.configure("Card.TLabel", background=THEME["bg_card"], foreground=THEME["fg_dark"])
        style.configure("CardMuted.TLabel", background=THEME["bg_card"], foreground=THEME["fg_muted"])
        style.configure("Card.TCheckbutton", background=THEME["bg_card"], foreground=THEME["fg_dark"])
        style.map("Card.TCheckbutton", background=[("active", THEME["bg_card"])])

        style.configure("TLabel", background=THEME["bg_app"], foreground=THEME["fg_dark"])
        style.configure(
            "TLabelframe",
            background=THEME["bg_app"],
            bordercolor=THEME["accent"],
            lightcolor=THEME["accent"],
            darkcolor=THEME["primary"],
        )
        style.configure(
            "TLabelframe.Label",
            background=THEME["bg_app"],
            foreground=THEME["fg_dark"],
            font=("Segoe UI", 9, "bold"),
        )

        # Top Header Styles (#132238 + #98CCD3 + #EBF0F6)
        style.configure("Header.TFrame", background=THEME["bg_header"])
        style.configure("HeaderTitle.TLabel", background=THEME["bg_header"], foreground=THEME["fg_light"])
        style.configure("HeaderSub.TLabel", background=THEME["bg_header"], foreground=THEME["accent"])

        # Button Styles
        style.configure(
            "TButton",
            background="#DCE5F0",
            foreground=THEME["fg_dark"],
            bordercolor=THEME["primary"],
            padding=(8, 4),
            font=("Segoe UI", 9),
        )
        style.map(
            "TButton",
            background=[("active", THEME["accent"]), ("disabled", "#D8DFE8")],
            foreground=[("disabled", "#7C8B9B")],
        )

        style.configure(
            "Primary.TButton",
            background=THEME["primary"],
            foreground=THEME["fg_light"],
            bordercolor=THEME["primary"],
            padding=(10, 6),
            font=("Segoe UI", 9, "bold"),
        )
        style.map(
            "Primary.TButton",
            background=[("active", THEME["primary_hover"]), ("disabled", "#9AAAB9")],
            foreground=[("active", THEME["fg_light"]), ("disabled", "#EBF0F6")],
        )

        style.configure(
            "Accent.TButton",
            background=THEME["accent"],
            foreground=THEME["fg_dark"],
            bordercolor=THEME["primary"],
            padding=(10, 6),
            font=("Segoe UI", 9, "bold"),
        )
        style.map(
            "Accent.TButton",
            background=[("active", THEME["primary"]), ("disabled", "#C9DCE0")],
            foreground=[("active", THEME["fg_light"]), ("disabled", "#5E7287")],
        )

        style.configure(
            "Header.TButton",
            background=THEME["primary"],
            foreground=THEME["fg_light"],
            bordercolor=THEME["accent"],
            padding=(10, 5),
            font=("Segoe UI", 9, "bold"),
        )
        style.map(
            "Header.TButton",
            background=[("active", THEME["accent"])],
            foreground=[("active", THEME["fg_dark"])],
        )

        style.configure(
            "Danger.TButton",
            background="#B83B3B",
            foreground=THEME["fg_light"],
            bordercolor="#8F2626",
            padding=(10, 6),
            font=("Segoe UI", 9, "bold"),
        )
        style.map(
            "Danger.TButton",
            background=[("active", "#8F2626"), ("disabled", "#C5CCD4")],
            foreground=[("active", THEME["fg_light"]), ("disabled", "#F5F8FC")],
        )

        style.configure("TCheckbutton", background=THEME["bg_app"], foreground=THEME["fg_dark"])
        style.map("TCheckbutton", background=[("active", THEME["bg_app"])])

        style.configure(
            "TEntry",
            fieldbackground="#FFFFFF",
            foreground=THEME["fg_dark"],
            bordercolor=THEME["primary"],
        )
        style.configure(
            "UrlEmpty.TEntry",
            fieldbackground="#FFFFFF",
            foreground=THEME["fg_dark"],
            bordercolor=THEME["primary"],
        )
        style.configure(
            "UrlNew.TEntry",
            fieldbackground="#F0F7FF",
            foreground="#0F3D75",
            bordercolor="#1D5FA7",
        )
        style.configure(
            "UrlActive.TEntry",
            fieldbackground="#FFFBEB",
            foreground="#78350F",
            bordercolor="#B45309",
        )
        style.configure(
            "UrlDownloaded.TEntry",
            fieldbackground="#E6F4EA",
            foreground="#1B5E20",
            bordercolor="#1B5E20",
        )
        style.configure(
            "UrlFailed.TEntry",
            fieldbackground="#FDE8E8",
            foreground="#9B1C1C",
            bordercolor="#9B1C1C",
        )
        style.configure(
            "TCombobox",
            fieldbackground="#FFFFFF",
            foreground=THEME["fg_dark"],
            bordercolor=THEME["primary"],
            arrowcolor=THEME["fg_dark"],
        )

        style.configure(
            "Horizontal.TProgressbar",
            troughcolor=THEME["bg_card"],
            background=THEME["primary"],
            bordercolor=THEME["accent"],
            lightcolor=THEME["accent"],
            darkcolor=THEME["primary"],
        )

        style.configure("TNotebook", background=THEME["bg_app"], tabmargins=[4, 4, 2, 0])
        style.configure(
            "TNotebook.Tab",
            background="#D6E1EE",
            foreground=THEME["fg_dark"],
            padding=[12, 6],
            font=("Segoe UI", 9, "bold"),
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", THEME["primary"]), ("active", THEME["accent"])],
            foreground=[("selected", THEME["fg_light"]), ("active", THEME["fg_dark"])],
        )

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

        # Detect JS Runtime for yt-dlp-ejs (always check bundled _MEIPASS/ffmpeg/qjs.exe as fallback)
        self.js_runtime_arg = []
        self.js_runtime_label = "Missing"
        bundled_qjs = os.path.join(self.ffmpeg_dir, "qjs.exe")
        meipass_qjs = os.path.join(get_bundled_dir(), "ffmpeg", "qjs.exe")
        local_qjs = get_resource_path("qjs.exe")
        local_deno = get_resource_path("deno.exe")

        if os.path.isfile(bundled_qjs):
            self.js_runtime_arg = ["--js-runtimes", f"quickjs:{bundled_qjs}"]
            self.js_runtime_label = "QuickJS (Bundled)"
        elif os.path.isfile(local_qjs):
            self.js_runtime_arg = ["--js-runtimes", f"quickjs:{local_qjs}"]
            self.js_runtime_label = "QuickJS (Local)"
        elif os.path.isfile(meipass_qjs):
            self.js_runtime_arg = ["--js-runtimes", f"quickjs:{meipass_qjs}"]
            self.js_runtime_label = "QuickJS (Bundled)"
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

    def create_menu_bar(self):
        """Create top application menu bar for File, Tools, and Help actions."""
        menubar = tk.Menu(self.root)

        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Open Download Folder", command=self.open_output_dir)
        file_menu.add_command(label="Change Output Folder...", command=lambda: self.browse_output_dir(save=True))
        file_menu.add_separator()
        file_menu.add_command(label="Edit yt-dlp.conf...", command=self.open_config_editor)
        file_menu.add_command(label="Settings...", accelerator="Ctrl+,", command=self.open_settings_dialog)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.on_close)
        menubar.add_cascade(label="File", menu=file_menu)

        tools_menu = tk.Menu(menubar, tearoff=0)
        tools_menu.add_command(label="Update yt-dlp", command=self.start_update)
        tools_menu.add_command(label="Update FFmpeg", command=self.start_ffmpeg_update)
        tools_menu.add_separator()
        tools_menu.add_command(label="Run Self-Diagnostic", command=lambda: self.run_self_diagnostics(startup=False))
        tools_menu.add_command(label="Supported Sites Explorer (1,740+)", command=self.show_supported_sites_dialog)
        menubar.add_cascade(label="Tools", menu=tools_menu)

        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="Quick Start & Tutorial", accelerator="F1", command=self.show_tutorial_dialog)
        help_menu.add_command(label="Cookies & Login Setup Guide...", command=self.show_cookies_tutorial_dialog)
        help_menu.add_command(label="Changelog", command=self.show_changelog_dialog)
        help_menu.add_separator()
        help_menu.add_command(label=f"About {APP_NAME}", command=self.show_about_dialog)
        menubar.add_cascade(label="Help", menu=help_menu)

        self.root.config(menu=menubar)
        self.menubar = menubar

    def create_widgets(self):
        """Build the streamlined Arctic & Deep Navy Home screen."""
        # 1. Deep Midnight Navy Top Banner (#132238)
        top_frame = ttk.Frame(self.root, style="Header.TFrame", padding=(14, 10))
        top_frame.pack(fill=tk.X)

        if self.header_logo_photo is not None:
            logo_lbl = ttk.Label(top_frame, image=self.header_logo_photo, style="HeaderTitle.TLabel")
            logo_lbl.pack(side=tk.LEFT, padx=(0, 12))

        # Pack right-side navigation buttons first so they never clip
        top_btns = ttk.Frame(top_frame, style="Header.TFrame")
        top_btns.pack(side=tk.RIGHT, padx=(10, 0))

        ttk.Button(
            top_btns,
            text="⚙ Settings",
            style="Header.TButton",
            command=self.open_settings_dialog
        ).pack(side=tk.LEFT, padx=3)

        ttk.Button(
            top_btns,
            text="📖 Tutorial",
            style="Header.TButton",
            command=self.show_tutorial_dialog
        ).pack(side=tk.LEFT, padx=3)

        ttk.Button(
            top_btns,
            text="ℹ About",
            style="Header.TButton",
            command=self.show_about_dialog
        ).pack(side=tk.LEFT, padx=(3, 0))

        title_subframe = ttk.Frame(top_frame, style="Header.TFrame")
        title_subframe.pack(side=tk.LEFT, fill=tk.X, expand=True)

        ttk.Label(
            title_subframe,
            text=f"{APP_NAME} v{APP_VERSION}",
            style="HeaderTitle.TLabel",
            font=("Segoe UI", 12, "bold")
        ).pack(anchor="w")

        self.dep_status_var = tk.StringVar()
        self.update_dependency_banner()
        self.dep_status_lbl = ttk.Label(
            title_subframe,
            textvariable=self.dep_status_var,
            style="HeaderSub.TLabel",
            font=("Segoe UI", 8),
            justify=tk.LEFT
        )
        self.dep_status_lbl.pack(anchor="w", fill=tk.X)
        title_subframe.bind(
            "<Configure>",
            lambda e: self.dep_status_lbl.config(wraplength=max(260, e.width - 10))
        )

        # Thin Arctic Accent Divider Bar (#98CCD3)
        tk.Frame(self.root, bg=THEME["accent"], height=3).pack(fill=tk.X)

        # 2. Clean Download Card (Only Essential Front-Page Controls)
        card_frame = ttk.Frame(self.root, style="Card.TFrame", padding=(14, 10))
        card_frame.pack(fill=tk.X, padx=12, pady=(10, 6))

        # Row 0: URL Input
        ttk.Label(
            card_frame,
            text="Video / Playlist URL:",
            style="Card.TLabel",
            font=("Segoe UI", 9, "bold")
        ).grid(row=0, column=0, sticky="w", padx=(0, 8), pady=4)

        url_subframe = ttk.Frame(card_frame, style="CardInner.TFrame")
        url_subframe.grid(row=0, column=1, sticky="ew", pady=4)

        ttk.Button(
            url_subframe,
            text="Clear",
            width=7,
            command=lambda: self.url_var.set("")
        ).pack(side=tk.RIGHT, padx=(4, 0))
        ttk.Button(url_subframe, text="Paste", width=8, command=self.paste_url).pack(side=tk.RIGHT, padx=(6, 0))

        self.url_entry = ttk.Entry(
            url_subframe,
            textvariable=self.url_var,
            font=("Segoe UI", 10),
            style="UrlEmpty.TEntry"
        )
        self.url_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)

        # Row 1: Session URL Status Indicator & Color Code Legend
        ttk.Label(
            card_frame,
            text="Link Status:",
            style="CardMuted.TLabel",
            font=("Segoe UI", 8, "bold")
        ).grid(row=1, column=0, sticky="w", padx=(0, 8), pady=(0, 4))

        url_status_row = ttk.Frame(card_frame, style="CardInner.TFrame")
        url_status_row.grid(row=1, column=1, sticky="ew", pady=(0, 4))

        self.url_status_badge = tk.Label(
            url_status_row,
            text="○ Waiting for Link",
            font=("Segoe UI", 8, "bold"),
            bg="#DCE5F0",
            fg="#364E68",
            padx=8,
            pady=2,
        )
        self.url_status_badge.pack(side=tk.LEFT)

        legend_frame = ttk.Frame(url_status_row, style="CardInner.TFrame")
        legend_frame.pack(side=tk.LEFT, padx=(10, 0))
        ttk.Label(legend_frame, text="Legend:", style="CardMuted.TLabel", font=("Segoe UI", 8)).pack(side=tk.LEFT, padx=(0, 4))
        for dot_txt, dot_fg in (
            ("■ Blue: New", "#1D5FA7"),
            ("■ Amber: Active", "#B45309"),
            ("■ Dark Green: Downloaded", "#1B5E20"),
            ("■ Red: Failed", "#9B1C1C"),
        ):
            tk.Label(
                legend_frame,
                text=dot_txt,
                bg=THEME["bg_card"],
                fg=dot_fg,
                font=("Segoe UI", 8, "bold")
            ).pack(side=tk.LEFT, padx=(0, 7))

        # Row 2: Download Mode + Playlist Toggle
        ttk.Label(
            card_frame,
            text="Download Mode:",
            style="Card.TLabel",
            font=("Segoe UI", 9, "bold")
        ).grid(row=2, column=0, sticky="w", padx=(0, 8), pady=4)

        mode_subframe = ttk.Frame(card_frame, style="CardInner.TFrame")
        mode_subframe.grid(row=2, column=1, sticky="ew", pady=4)

        self.playlist_var = tk.BooleanVar(value=False)
        self.chk_playlist = ttk.Checkbutton(
            mode_subframe,
            text="Download Entire Playlist",
            style="Card.TCheckbutton",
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
        self.choice_menu.current(0)
        self.choice_menu.bind("<<ComboboxSelected>>", self.on_mode_changed)

        # Row 3 (Conditional): Shown only when "Custom / Direct CLI Command" is selected
        self.custom_cmd_lbl = ttk.Label(
            card_frame,
            text="Custom CLI Command:",
            style="Card.TLabel",
            font=("Segoe UI", 9, "bold")
        )
        self.custom_cmd_row = ttk.Frame(card_frame, style="CardInner.TFrame")
        ttk.Button(
            self.custom_cmd_row,
            text="Clear",
            width=7,
            command=lambda: self.custom_syntax_var.set("")
        ).pack(side=tk.RIGHT, padx=(4, 0))
        self.home_custom_entry = ttk.Entry(self.custom_cmd_row, textvariable=self.custom_syntax_var)
        self.home_custom_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)

        # Row 4: Active Settings Summary Bar
        ttk.Label(
            card_frame,
            text="Active Settings:",
            style="CardMuted.TLabel",
            font=("Segoe UI", 9)
        ).grid(row=4, column=0, sticky="w", padx=(0, 8), pady=(6, 2))

        summary_subframe = ttk.Frame(card_frame, style="CardInner.TFrame")
        summary_subframe.grid(row=4, column=1, sticky="ew", pady=(6, 2))

        ttk.Button(
            summary_subframe,
            text="⚙ Settings...",
            command=self.open_settings_dialog
        ).pack(side=tk.RIGHT, padx=(4, 0))
        ttk.Button(
            summary_subframe,
            text="Open Folder",
            command=self.open_output_dir
        ).pack(side=tk.RIGHT, padx=(6, 0))

        self.settings_summary_var = tk.StringVar()
        self.settings_summary_lbl = ttk.Label(
            summary_subframe,
            textvariable=self.settings_summary_var,
            style="CardMuted.TLabel",
            font=("Segoe UI", 8),
            justify=tk.LEFT,
            wraplength=540
        )
        self.settings_summary_lbl.pack(side=tk.LEFT, fill=tk.X, expand=True)
        summary_subframe.bind(
            "<Configure>",
            lambda e: self.settings_summary_lbl.config(wraplength=max(240, e.width - 195))
        )
        self.update_settings_summary()

        card_frame.columnconfigure(1, weight=1)

        # 3. Primary Action Buttons Row
        btn_frame = ttk.Frame(self.root, padding=(12, 4))
        btn_frame.pack(fill=tk.X)

        self.btn_dl = ttk.Button(
            btn_frame,
            text="▶ Start Download",
            style="Primary.TButton",
            command=self.start_download
        )
        self.btn_dl.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 5))

        self.btn_cancel = ttk.Button(
            btn_frame,
            text="⏹ Cancel / Stop",
            style="Danger.TButton",
            command=self.cancel_task,
            state=tk.DISABLED
        )
        self.btn_cancel.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=5)

        self.btn_upd = ttk.Button(
            btn_frame,
            text="↻ Update yt-dlp",
            style="Accent.TButton",
            command=self.start_update
        )
        self.btn_upd.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=5)

        self.btn_upd_ffmpeg = ttk.Button(
            btn_frame,
            text="↻ Update FFmpeg",
            style="Accent.TButton",
            command=self.start_ffmpeg_update
        )
        self.btn_upd_ffmpeg.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(5, 0))

        # 4. Progress Bar & Real-Time Status Frame
        prog_frame = ttk.LabelFrame(self.root, text="Download & Processing Progress", padding=(10, 6))
        prog_frame.pack(fill=tk.X, padx=12, pady=4)

        status_row = ttk.Frame(prog_frame)
        status_row.pack(fill=tk.X, pady=(0, 4))

        self.pct_var = tk.StringVar(value="0.0%")
        self.pct_label = ttk.Label(
            status_row,
            textvariable=self.pct_var,
            font=("Consolas", 10, "bold"),
            foreground=THEME["fg_dark"]
        )
        self.pct_label.pack(side=tk.RIGHT, padx=(8, 0))

        self.status_var = tk.StringVar(value="Ready.")
        self.status_label = ttk.Label(
            status_row,
            textvariable=self.status_var,
            font=("Segoe UI", 9, "bold"),
            foreground=THEME["primary"],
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
            variable=self.progress_var,
            style="Horizontal.TProgressbar"
        )
        self.progress_bar.pack(fill=tk.X)

        # 5. Deep Navy Verbose Output & Execution Log Frame
        log_frame = ttk.LabelFrame(self.root, text="Verbose Output & Execution Log", padding=(10, 6))
        log_frame.pack(fill=tk.BOTH, expand=True, padx=12, pady=(4, 10))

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
            foreground=THEME["fg_muted"],
            justify=tk.LEFT,
            wraplength=540
        )
        self.cmd_preview_lbl.pack(side=tk.LEFT, fill=tk.X, expand=True)
        log_toolbar.bind(
            "<Configure>",
            lambda e: self.cmd_preview_lbl.config(wraplength=max(250, e.width - 175))
        )

        self.log = scrolledtext.ScrolledText(
            log_frame,
            height=13,
            font=("Consolas", 9),
            bg=THEME["console_bg"],
            fg=THEME["console_fg"],
            insertbackground=THEME["accent"],
            selectbackground=THEME["primary"],
            selectforeground=THEME["fg_light"],
            relief="flat",
            borderwidth=2
        )
        self.log.pack(fill=tk.BOTH, expand=True)

        # Palette-tailored log tags
        self.log.tag_config("info", foreground="#98CCD3")
        self.log.tag_config("debug", foreground="#B8D4E8")
        self.log.tag_config("download", foreground="#A8E6CF")
        self.log.tag_config("ffmpeg", foreground="#FFE699")
        self.log.tag_config("warning", foreground="#FFB86C", font=("Consolas", 9, "bold"))
        self.log.tag_config("error", foreground="#FF6B6B", font=("Consolas", 9, "bold"))
        self.log.tag_config("fatal", foreground="#FF4D4D", background="#401218", font=("Consolas", 9, "bold"))
        self.log.tag_config("success", foreground="#8CE99A", font=("Consolas", 9, "bold"))

        # Enforce responsive minimum size so no widgets or buttons can clip
        self.root.update_idletasks()
        req_w = max(840, self.root.winfo_reqwidth() + 24)
        req_h = max(620, self.root.winfo_reqheight() + 16)
        self.root.minsize(req_w, req_h)
        if self.root.winfo_width() < req_w or self.root.winfo_height() < req_h:
            self.root.geometry(f"{max(920, req_w)}x{max(700, req_h)}")

    def update_dependency_banner(self):
        ytdlp_ok = "OK" if os.path.isfile(self.yt_dlp_path) else "MISSING"
        ffmpeg_ok = "OK" if self.has_ffmpeg else "MISSING"
        ffprobe_ok = "OK" if self.has_ffprobe else "MISSING"
        self.dep_status_var.set(
            f"yt-dlp: [{ytdlp_ok}]  |  FFmpeg: [{ffmpeg_ok}]  |  FFprobe: [{ffprobe_ok}]  |  JS Runtime: [{self.js_runtime_label}]"
        )

    def update_settings_summary(self):
        """Refresh the compact one-line summary of settings shown on the streamlined Home screen."""
        out_dir = self.output_dir_var.get().strip() or self.default_download_dir
        if os.path.normcase(out_dir) == os.path.normcase(self.default_download_dir):
            out_label = f".\\{DEFAULT_DOWNLOAD_FOLDER_NAME}"
        else:
            out_label = out_dir if len(out_dir) <= 32 else "..." + out_dir[-29:]

        subs_parts = []
        if self.embed_subs_var.get():
            subs_parts.append("Embed")
        if self.write_subs_var.get():
            subs_parts.append(".srt")
        subs_str = f"{'+'.join(subs_parts)} ({self.sub_langs_var.get().strip() or 'en'})" if subs_parts else "Off"

        thumb_parts = []
        if self.embed_thumb_var.get():
            thumb_parts.append("Embed")
        if self.write_thumb_var.get():
            thumb_parts.append(".png")
        thumb_str = "+".join(thumb_parts) if thumb_parts else "Off"

        cookies_str = self.cookies_mode_var.get()
        if cookies_str == "Cookies File (.txt)":
            cfile = self.cookies_file_var.get().strip()
            cookies_str = os.path.basename(cfile) if cfile else "File (Unset)"

        net_map = {
            "Recommended (Force IPv4 + Chunked CDN)": "IPv4 + 2M Chunk",
            "YouTube Anti-Stall (IPv4 + HLS m3u8 + 4x Frag)": "Anti-Stall HLS",
            "Standard (OS Default IPv4/IPv6)": "OS Default",
            "Force IPv6 Only (-6)": "IPv6 Only",
        }
        net_str = net_map.get(self.net_mode_var.get(), self.net_mode_var.get())
        if self.auto_fallback_var.get() and net_str != "Anti-Stall HLS":
            net_str += " + Auto-HLS"

        self.settings_summary_var.set(
            f"Output: {out_label}  |  Subs: {subs_str}  |  Thumb: {thumb_str}  |  Cookies: {cookies_str}  |  CDN: {net_str}"
        )

    def normalize_session_url(self, raw_url):
        """Normalize a URL for reliable session-history lookup while preserving case-sensitive IDs."""
        text = (raw_url or "").strip()
        if not text:
            return ""
        try:
            parts = urllib.parse.urlsplit(text)
            if parts.scheme and parts.netloc:
                return urllib.parse.urlunsplit((
                    parts.scheme.lower(),
                    parts.netloc.lower(),
                    parts.path,
                    parts.query,
                    parts.fragment,
                ))
        except Exception:
            pass
        return text

    def update_url_session_indicator(self):
        """Update the URL entry style and status badge from session download history."""
        if not hasattr(self, "url_status_badge") or not hasattr(self, "url_entry"):
            return
        norm = self.normalize_session_url(self.url_var.get())
        if not norm:
            self.url_status_badge.config(text="○ Waiting for Link", bg="#DCE5F0", fg="#364E68")
            self.url_entry.config(style="UrlEmpty.TEntry")
            return
        if self.is_running and norm == self.active_download_url:
            self.url_status_badge.config(text="● Downloading Now...", bg="#B45309", fg="#FFFFFF")
            self.url_entry.config(style="UrlActive.TEntry")
            return
        entry = self.session_url_history.get(norm)
        if entry:
            if entry.get("status") == "downloaded":
                cnt = int(entry.get("count", 1))
                label = f"✓ Downloaded This Session ({cnt}x)" if cnt > 1 else "✓ Downloaded This Session"
                self.url_status_badge.config(text=label, bg="#1B5E20", fg="#FFFFFF")
                self.url_entry.config(style="UrlDownloaded.TEntry")
                return
            if entry.get("status") == "failed":
                self.url_status_badge.config(text="✕ Failed This Session", bg="#9B1C1C", fg="#FFFFFF")
                self.url_entry.config(style="UrlFailed.TEntry")
                return
        self.url_status_badge.config(text="● New Link (Not Downloaded)", bg="#1D5FA7", fg="#FFFFFF")
        self.url_entry.config(style="UrlNew.TEntry")

    def on_mode_changed(self, event=None):
        choice = self.choice_var.get()
        preset = self.download_options.get(choice, {})
        if preset.get("playlist", False):
            self.playlist_var.set(True)
        elif choice != "Custom / Direct CLI Command":
            self.playlist_var.set(False)

        if choice == "Custom / Direct CLI Command":
            self.custom_cmd_lbl.grid(row=3, column=0, sticky="w", padx=(0, 8), pady=4)
            self.custom_cmd_row.grid(row=3, column=1, sticky="ew", pady=4)
        else:
            self.custom_cmd_lbl.grid_forget()
            self.custom_cmd_row.grid_forget()

    def on_cookies_mode_changed(self, event=None):
        """Enable Netscape cookies.txt path input and browse button when Settings dialog is open."""
        is_file_mode = self.cookies_mode_var.get() == "Cookies File (.txt)"
        new_state = tk.NORMAL if is_file_mode else tk.DISABLED
        if self.cookies_file_entry is not None and self.cookies_file_entry.winfo_exists():
            self.cookies_file_entry.config(state=new_state)
        if self.btn_browse_cookies is not None and self.btn_browse_cookies.winfo_exists():
            self.btn_browse_cookies.config(state=new_state)

    def browse_cookies_file(self, parent=None):
        """Prompt user to select a Netscape-format cookies.txt file."""
        chosen = filedialog.askopenfilename(
            parent=parent or self.root,
            title="Select Netscape cookies.txt File",
            initialdir=self.app_dir,
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")]
        )
        if chosen:
            self.cookies_file_var.set(os.path.normpath(chosen))

    def get_cookies_args(self):
        """Build yt-dlp cookie CLI arguments from the Cookies (Auth) selector."""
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
                    "Please select a valid Netscape cookies.txt file in Settings -> Auth & Network (or switch Cookies to None / a browser).",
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
                self.url_var.set(clip)
        except Exception:
            pass

    def browse_output_dir(self, parent=None, save=False):
        initial = self.output_dir_var.get().strip() or self.default_download_dir
        if not os.path.isdir(initial):
            initial = self.app_dir
        chosen = filedialog.askdirectory(
            parent=parent or self.root,
            title="Select Download Output Directory",
            initialdir=initial
        )
        if chosen:
            self.output_dir_var.set(os.path.normpath(chosen))
            if save:
                self.save_settings()
                self.update_settings_summary()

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
        """Run diagnostic check differentiating Fatal Errors, Simple Errors, and Warnings."""
        self.detect_dependencies()
        self.update_dependency_banner()

        fatals = []
        errors = []
        warnings = []
        checks = []

        if os.path.isfile(self.yt_dlp_path):
            checks.append(f"[OK] yt-dlp Binary       : Found ({self.yt_dlp_path})")
        else:
            msg = f"yt-dlp.exe not found at {self.yt_dlp_path}. The application cannot download videos without yt-dlp.exe."
            fatals.append(msg)
            checks.append(f"[FATAL] yt-dlp Binary    : MISSING ({self.yt_dlp_path})")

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

        if self.js_runtime_arg:
            checks.append(f"[OK] EJS JS Runtime      : {self.js_runtime_label}")
        else:
            w_msg = "No JavaScript runtime (qjs/deno/node) detected. YouTube high-res formats may be throttled or restricted."
            warnings.append(w_msg)
            checks.append("[WARNING] EJS JS Runtime : None detected")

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

        item_match = re.search(r"\[download\]\s+Downloading item (\d+) of (\d+)", stripped)
        if item_match:
            cur_item, total_items = item_match.group(1), item_match.group(2)
            self.status_var.set(f"Downloading Playlist Item {cur_item} of {total_items}...")
            return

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

        if stripped.startswith("[download] 100%"):
            self.progress_var.set(100.0)
            self.pct_var.set("100.0%")
            self.status_var.set(stripped.replace("[download] ", "Download complete: "))
            return

        if "[download]" in stripped and "has already been downloaded" in stripped:
            self.progress_var.set(100.0)
            self.pct_var.set("100.0%")
            self.status_var.set("File has already been downloaded.")
            return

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
            return False, "URL cannot be empty.\n\nPlease paste or enter a valid video or playlist URL (e.g. YouTube, Twitter/X, Bilibili, TikTok, Twitch, etc.)."
        if " " in url:
            return False, "URL contains spaces.\n\nPlease enter a single valid URL without spaces (or use Custom Syntax in Settings)."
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
            self.btn_upd_ffmpeg.config(state=tk.DISABLED)
            self.btn_cancel.config(state=tk.NORMAL)
        else:
            self.btn_dl.config(state=tk.NORMAL)
            self.btn_upd.config(state=tk.NORMAL)
            self.btn_upd_ffmpeg.config(state=tk.NORMAL)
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
            if cleaned and cleaned[0].lower() in ("yt-dlp", "yt-dlp.exe"):
                cleaned = cleaned[1:]
            return True, cleaned
        except ValueError as e:
            return False, f"Syntax error in Custom yt-dlp Syntax:\n{e}\n\nPlease check for unclosed quotation marks."

    def get_config_output_template(self):
        """Return active uncommented -o/--output template from yt-dlp.conf if present."""
        if not self.use_conf_var.get() or not os.path.isfile(self.conf_path):
            return None
        try:
            with open(self.conf_path, "r", encoding="utf-8", errors="replace") as f:
                for raw_line in f:
                    line = raw_line.strip()
                    if not line or line.startswith("#"):
                        continue
                    for prefix in ("--output=", "-o="):
                        if line.startswith(prefix):
                            val = line[len(prefix):].strip()
                            return val.strip('"').strip("'")
                    for prefix in ("--output ", "-o "):
                        if line.startswith(prefix):
                            val = line[len(prefix):].strip()
                            return val.strip('"').strip("'")
        except Exception:
            pass
        return None

    def _apply_duplicate_to_template(self, template_str, dup_idx):
        """Insert ' (N)' before '.%(ext)s' (or append) in a yt-dlp output template."""
        if not template_str:
            return f"%(title)s ({dup_idx}).%(ext)s"
        suffix_token = ".%(ext)s"
        idx = template_str.rfind(suffix_token)
        if idx != -1:
            return f"{template_str[:idx]} ({dup_idx}){template_str[idx:]}"
        return f"{template_str} ({dup_idx})"

    def _rewrite_output_flag_in_args(self, args, dup_idx):
        """Rewrite any -o/--output value inside an arg list with a duplicate suffix."""
        rewritten = []
        did_rewrite = False
        i = 0
        while i < len(args):
            arg = args[i]
            if arg in ("-o", "--output") and i + 1 < len(args):
                rewritten.append(arg)
                rewritten.append(self._apply_duplicate_to_template(args[i + 1], dup_idx))
                did_rewrite = True
                i += 2
                continue
            if arg.startswith("--output=") or arg.startswith("-o="):
                flag, val = arg.split("=", 1)
                rewritten.append(f"{flag}={self._apply_duplicate_to_template(val, dup_idx)}")
                did_rewrite = True
                i += 1
                continue
            rewritten.append(arg)
            i += 1
        return rewritten, did_rewrite

    def _assemble_download_cmd(
        self,
        url,
        choice,
        preset,
        mode_type,
        output_dir,
        cookies_args,
        custom_args,
        force_hls_fallback=False,
        overwrite_mode=None,
        duplicate_index=None,
    ):
        """Assemble full yt-dlp command list for primary execution or HLS stall fallback."""
        cmd = [self.yt_dlp_path, "--newline", "--encoding", "utf-8"]

        if self.verbose_var.get():
            cmd.append("-v")

        if self.ffmpeg_arg:
            cmd.extend(self.ffmpeg_arg)

        if self.js_runtime_arg:
            cmd.extend(self.js_runtime_arg)

        eff_custom_args = list(custom_args)
        did_rewrite_o = False
        if overwrite_mode == "duplicate" and duplicate_index:
            eff_custom_args, did_rewrite_o = self._rewrite_output_flag_in_args(eff_custom_args, duplicate_index)

        has_custom_cookies = any(
            arg == "--cookies"
            or arg.startswith("--cookies=")
            or arg == "--cookies-from-browser"
            or arg.startswith("--cookies-from-browser=")
            for arg in eff_custom_args
        )
        if cookies_args and not has_custom_cookies:
            cmd.extend(cookies_args)

        if self.use_conf_var.get() and os.path.isfile(self.conf_path):
            cmd.extend(["--config-locations", self.conf_path])
        else:
            cmd.append("--ignore-config")

        has_custom_o, has_custom_p = self.config_has_custom_output()
        is_playlist = self.playlist_var.get() or preset.get("playlist", False)
        net_args = self.build_network_mitigation_args(url, eff_custom_args, force_hls_fallback=force_hls_fallback)

        if mode_type == "custom":
            if net_args:
                cmd.extend(net_args)
            if not has_custom_p and "-P" not in eff_custom_args and "--paths" not in eff_custom_args:
                cmd.extend(["-P", output_dir])
            cmd.extend(eff_custom_args)
            if overwrite_mode == "duplicate" and duplicate_index and not did_rewrite_o:
                if has_custom_o:
                    cfg_tpl = self.get_config_output_template() or "%(title)s [%(id)s].%(ext)s"
                    cmd.extend(["-o", self._apply_duplicate_to_template(cfg_tpl, duplicate_index)])
                else:
                    cmd.extend(["-o", f"%(title)s [%(id)s] ({duplicate_index}).%(ext)s"])
            if overwrite_mode in ("overwrite", "duplicate"):
                cmd.extend(["--force-overwrites", "--post-overwrites"])
            if url:
                cmd.append(url)
        else:
            if is_playlist:
                cmd.extend(["--yes-playlist", "--ignore-errors"])
            else:
                cmd.append("--no-playlist")

            # Preset format/quality args before net_args so -S proto:m3u8 keeps H.264/res tie-breakers
            cmd.extend(preset.get("args", []))

            if net_args:
                cmd.extend(net_args)

            cmd.append("--embed-metadata")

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

            if self.embed_thumb_var.get() and "--recode-video" not in preset.get("args", []):
                cmd.append("--embed-thumbnail")
            if self.write_thumb_var.get():
                cmd.extend(["--write-thumbnail", "--convert-thumbnails", "png"])

            if not has_custom_p and "-P" not in eff_custom_args and "--paths" not in eff_custom_args:
                cmd.extend(["-P", output_dir])
            if not has_custom_o and "-o" not in eff_custom_args and "--output" not in eff_custom_args:
                if is_playlist:
                    if overwrite_mode == "duplicate" and duplicate_index:
                        cmd.extend(["-o", f"%(playlist)s/%(playlist_index)02d - %(title)s ({duplicate_index}).%(ext)s"])
                    else:
                        cmd.extend(["-o", "%(playlist)s/%(playlist_index)02d - %(title)s.%(ext)s"])
                else:
                    if overwrite_mode == "duplicate" and duplicate_index:
                        cmd.extend(["-o", f"%(title)s ({duplicate_index}).%(ext)s"])
                    else:
                        cmd.extend(["-o", "%(title)s.%(ext)s"])

            if eff_custom_args:
                cmd.extend(eff_custom_args)

            if overwrite_mode == "duplicate" and duplicate_index and has_custom_o and not did_rewrite_o:
                cfg_tpl = self.get_config_output_template() or "%(title)s.%(ext)s"
                cmd.extend(["-o", self._apply_duplicate_to_template(cfg_tpl, duplicate_index)])

            if overwrite_mode in ("overwrite", "duplicate"):
                cmd.extend(["--force-overwrites", "--post-overwrites"])

            cmd.append(url)

        return cmd

    def resolve_expected_output_paths(self, printed_path, preset, mode_type, custom_args):
        """Return possible final media output paths after post-processing (remux/audio extraction)."""
        stem, _ = os.path.splitext(printed_path)
        eff_args = list(preset.get("args", [])) + list(custom_args)

        def dedupe(paths):
            out = []
            seen = set()
            for p in paths:
                norm = os.path.normcase(p)
                if norm not in seen:
                    seen.add(norm)
                    out.append(p)
            return out

        is_audio = (mode_type == "audio") or ("-x" in eff_args) or ("--extract-audio" in eff_args)
        if is_audio:
            audio_fmt = None
            for idx, tok in enumerate(eff_args):
                if tok == "--audio-format" and idx + 1 < len(eff_args):
                    audio_fmt = eff_args[idx + 1]
                elif tok.startswith("--audio-format="):
                    audio_fmt = tok.split("=", 1)[1]
            if audio_fmt and audio_fmt.lower() != "best":
                ext = ".ogg" if audio_fmt.lower() == "vorbis" else f".{audio_fmt.lower().lstrip('.')}"
                return [f"{stem}{ext}"]
            return dedupe([printed_path] + [f"{stem}.{e}" for e in ("opus", "m4a", "mp3", "ogg", "aac", "flac", "wav")])

        # Check explicit MP4 or MKV container targets
        target_ext = None
        for idx, tok in enumerate(eff_args):
            if tok in ("-t", "--preset-alias", "--merge-output-format", "--remux-video", "--recode-video") and idx + 1 < len(eff_args):
                val = eff_args[idx + 1].lower()
                if val in ("mp4", "mkv", "webm"):
                    target_ext = f".{val}"
            elif any(tok.startswith(p) for p in ("--merge-output-format=", "--remux-video=", "--recode-video=")):
                val = tok.split("=", 1)[1].lower()
                if val in ("mp4", "mkv", "webm"):
                    target_ext = f".{val}"

        if target_ext in (".mp4", ".mkv"):
            return dedupe([f"{stem}{target_ext}", printed_path])
        return dedupe([printed_path, f"{stem}.mp4", f"{stem}.mkv", f"{stem}.webm"])

    def compute_next_duplicate_path(self, existing_path, candidate_paths=None):
        """Find the next unused 'Name (N).ext' duplicate number not conflicting with any candidate extension."""
        folder = os.path.dirname(existing_path)
        stem, primary_ext = os.path.splitext(os.path.basename(existing_path))
        exts = [primary_ext] if primary_ext else []
        for cand in (candidate_paths or []):
            _, ext = os.path.splitext(cand)
            if ext and ext not in exts:
                exts.append(ext)
        if not exts:
            exts = [""]

        n = 1
        while True:
            conflict = False
            for ext in exts:
                probe_cand = os.path.join(folder, f"{stem} ({n}){ext}")
                if os.path.exists(probe_cand):
                    conflict = True
                    break
            if not conflict:
                return n, os.path.join(folder, f"{stem} ({n}){primary_ext}")
            n += 1

    def _probe_existing_output_files(self, download_ctx):
        """Simulate filename resolution via yt-dlp to detect if the target media file already exists."""
        url = download_ctx.get("url", "")
        custom_args = download_ctx.get("custom_args", [])
        if not url:
            return None, []

        skip_flags = {
            "-s", "--simulate", "-F", "--list-formats", "--list-subs",
            "--version", "--help", "-j", "-J", "--dump-json", "--print", "-O",
        }
        if any(tok in skip_flags or tok.startswith("--print=") for tok in custom_args):
            return None, []

        preset = download_ctx["preset"]
        mode_type = download_ctx["mode_type"]
        output_dir = download_ctx["output_dir"]
        cookies_args = download_ctx["cookies_args"]
        is_playlist = self.playlist_var.get() or preset.get("playlist", False)
        has_custom_o, has_custom_p = self.config_has_custom_output()

        probe_cmd = [
            self.yt_dlp_path,
            "--simulate",
            "--quiet",
            "--no-warnings",
            "--encoding",
            "utf-8",
            "--print",
            "filename",
        ]
        if self.ffmpeg_arg:
            probe_cmd.extend(self.ffmpeg_arg)
        if self.js_runtime_arg:
            probe_cmd.extend(self.js_runtime_arg)

        has_custom_cookies = any(
            arg == "--cookies"
            or arg.startswith("--cookies=")
            or arg == "--cookies-from-browser"
            or arg.startswith("--cookies-from-browser=")
            for arg in custom_args
        )
        if cookies_args and not has_custom_cookies:
            probe_cmd.extend(cookies_args)

        if self.use_conf_var.get() and os.path.isfile(self.conf_path):
            probe_cmd.extend(["--config-locations", self.conf_path])
        else:
            probe_cmd.append("--ignore-config")

        probe_cmd.extend(["-4", "--socket-timeout", "15"])
        if is_playlist:
            probe_cmd.extend(["--playlist-items", "1"])
        else:
            probe_cmd.append("--no-playlist")

        if mode_type != "custom":
            probe_cmd.extend(preset.get("args", []))

        if not has_custom_p and "-P" not in custom_args and "--paths" not in custom_args:
            probe_cmd.extend(["-P", output_dir])
        if mode_type != "custom" and not has_custom_o and "-o" not in custom_args and "--output" not in custom_args:
            if is_playlist:
                probe_cmd.extend(["-o", "%(playlist)s/%(playlist_index)02d - %(title)s.%(ext)s"])
            else:
                probe_cmd.extend(["-o", "%(title)s.%(ext)s"])

        filtered_custom = [
            tok for tok in custom_args
            if tok not in ("-v", "--verbose", "--newline", "--no-simulate")
        ]
        if filtered_custom:
            probe_cmd.extend(filtered_custom)
        probe_cmd.append(url)

        startupinfo = None
        creationflags = 0
        if sys.platform == "win32":
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)

        env = os.environ.copy()
        env["PYTHONIOENCODING"] = "utf-8"
        env["PYTHONUTF8"] = "1"

        probe_proc = None
        try:
            probe_proc = subprocess.Popen(
                probe_cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                text=True,
                encoding="utf-8",
                errors="replace",
                startupinfo=startupinfo,
                creationflags=creationflags,
                env=env,
                cwd=self.app_dir,
            )
            self.current_process = probe_proc
            stdout_data, _ = probe_proc.communicate(timeout=25)
        except subprocess.TimeoutExpired:
            self._terminate_process_tree(probe_proc)
            return None, []
        except Exception:
            return None, []
        finally:
            if self.current_process is probe_proc:
                self.current_process = None

        if self.cancel_requested or not stdout_data:
            return None, []

        for raw_line in stdout_data.splitlines():
            line = raw_line.strip()
            if not line or line.startswith("["):
                continue
            printed_path = line if os.path.isabs(line) else os.path.join(output_dir, line)
            candidates = self.resolve_expected_output_paths(printed_path, preset, mode_type, custom_args)
            for cand in candidates:
                if os.path.isfile(cand):
                    return cand, candidates
        return None, []

    def start_download(self):
        if self.is_running:
            return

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

        raw_custom = self.custom_syntax_var.get().strip()
        ok_syntax, custom_args_or_err = self.parse_custom_syntax(raw_custom)
        if not ok_syntax:
            self.append_log(f"[ERROR] {custom_args_or_err}\n", "error")
            messagebox.showerror("Simple Error — Invalid Custom Syntax", custom_args_or_err)
            return
        custom_args = custom_args_or_err

        url = self.url_var.get().strip()
        if mode_type == "custom" and not url and custom_args:
            pass
        else:
            is_valid_url, url_err = self.validate_url(url)
            if not is_valid_url:
                self.append_log(f"[ERROR] Invalid URL input - {url_err.splitlines()[0]}\n", "error")
                messagebox.showerror("Simple Error — Invalid URL Input", url_err)
                return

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

        ok_cookies, cookies_args_or_err, _ = self.get_cookies_args()
        if not ok_cookies:
            self.append_log(f"[ERROR] {cookies_args_or_err}\n", "error")
            self.show_auth_error_dialog("download", cookies_args_or_err, is_cookie_lock=False)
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

        norm_url = self.normalize_session_url(url)
        download_ctx = {
            "url": url,
            "choice": choice,
            "preset": preset,
            "mode_type": mode_type,
            "output_dir": output_dir,
            "cookies_args": cookies_args,
            "custom_args": custom_args,
        }

        self.progress_var.set(0.0)
        self.pct_var.set("0.0%")
        self.status_var.set("Checking target file & starting yt-dlp...")
        self.cancel_requested = False
        self.active_download_url = norm_url
        self.set_running_state(True)
        self.update_url_session_indicator()

        threading.Thread(
            target=self.worker_run_cmd,
            args=(cmd, "download", fallback_cmd, download_ctx, {"url": norm_url}),
            daemon=True
        ).start()

    def start_update(self):
        if self.is_running:
            return

        self.detect_dependencies()
        if not os.path.isfile(self.yt_dlp_path):
            messagebox.showerror("Fatal Error — Missing yt-dlp.exe", f"Cannot find yt-dlp.exe at:\n{self.yt_dlp_path}")
            return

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

    def get_local_ffmpeg_version(self):
        """Return the first line of 'ffmpeg.exe -version' or 'Not installed'."""
        if not self.has_ffmpeg or not os.path.isfile(self.ffmpeg_exe):
            return "Not installed"
        try:
            startupinfo = None
            creationflags = 0
            if sys.platform == "win32":
                startupinfo = subprocess.STARTUPINFO()
                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
            res = subprocess.run(
                [self.ffmpeg_exe, "-version"],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                startupinfo=startupinfo,
                creationflags=creationflags,
                timeout=10
            )
            lines = [ln.strip() for ln in res.stdout.splitlines() if ln.strip()]
            return lines[0] if lines else "Installed (version unknown)"
        except Exception as e:
            return f"Unknown ({e})"

    def select_ffmpeg_zip_asset(self, release_data):
        """Select the Windows 64-bit static GPL zip asset from yt-dlp/FFmpeg-Builds release JSON."""
        assets = release_data.get("assets", []) if isinstance(release_data, dict) else []
        for asset in assets:
            name = str(asset.get("name", ""))
            if name == "ffmpeg-master-latest-win64-gpl.zip":
                return name, asset.get("browser_download_url", ""), int(asset.get("size") or 0)
        for asset in assets:
            name = str(asset.get("name", ""))
            lower = name.lower()
            if lower.endswith(".zip") and "win64-gpl" in lower and "shared" not in lower:
                return name, asset.get("browser_download_url", ""), int(asset.get("size") or 0)
        return None

    def start_ffmpeg_update(self):
        """Check yt-dlp/FFmpeg-Builds for the latest Windows GPL FFmpeg & FFprobe and update persistently."""
        if self.is_running:
            return
        self.detect_dependencies()
        self.progress_var.set(0.0)
        self.pct_var.set("0.0%")
        self.status_var.set("Checking yt-dlp/FFmpeg-Builds for latest FFmpeg...")
        self.cancel_requested = False
        self.set_running_state(True)

        threading.Thread(target=self.worker_update_ffmpeg, daemon=True).start()

    def worker_update_ffmpeg(self, api_url=FFMPEG_RELEASES_API):
        """Background worker that fetches, downloads, and extracts FFmpeg & FFprobe safely."""
        self.msg_queue.put(("clear_log", None))
        local_ver = self.get_local_ffmpeg_version()
        target_ffmpeg_dir = os.path.join(self.app_dir, "ffmpeg")

        for line in (
            "[Info] Task Started   : FFMPEG_UPDATE\n",
            f"[Info] Local FFmpeg   : {local_ver}\n",
            f"[Info] Local Location : {self.ffmpeg_dir}\n",
            f"[Info] Target Folder  : {target_ffmpeg_dir}\n",
            f"[Info] Release Source : {api_url}\n",
            "-" * 88 + "\n",
        ):
            self.msg_queue.put(("log", (line, "info" if not line.startswith("-") else "debug")))

        error_lines = []
        warning_lines = []
        fatal_lines = []
        returncode = -1
        tmp_zip_path = None

        try:
            req = urllib.request.Request(
                api_url,
                headers={"User-Agent": f"yt-dlp-gui/{APP_VERSION}", "Accept": "application/vnd.github+json"}
            )
            with urllib.request.urlopen(req, timeout=20) as resp:
                release_data = json.loads(resp.read().decode("utf-8", errors="replace"))

            tag_name = str(release_data.get("tag_name") or "latest")
            published_at = str(release_data.get("published_at") or "unknown")
            asset_info = self.select_ffmpeg_zip_asset(release_data)
            if not asset_info or not asset_info[1]:
                raise RuntimeError("Could not find a Windows 64-bit GPL FFmpeg .zip asset in the latest GitHub release.")

            asset_name, download_url, expected_size = asset_info
            self.msg_queue.put(("log", (
                f"[Info] Latest Release : {tag_name} (Published: {published_at})\n"
                f"[Info] Selected Asset : {asset_name}\n",
                "info"
            )))

            local_ffmpeg_exe = os.path.join(target_ffmpeg_dir, "ffmpeg.exe")
            local_ffprobe_exe = os.path.join(target_ffmpeg_dir, "ffprobe.exe")
            if (
                os.path.isfile(local_ffmpeg_exe)
                and os.path.isfile(local_ffprobe_exe)
                and self.ffmpeg_release_tag == tag_name
            ):
                self.msg_queue.put(("log", (
                    f"[OK] FFmpeg & FFprobe are already up to date ({tag_name}).\n",
                    "success"
                )))
                returncode = 0
                return

            self.msg_queue.put(("status", f"Downloading {asset_name}..."))
            self.msg_queue.put(("log", (f"[download] Downloading {download_url}\n", "download")))

            fd, tmp_zip_path = tempfile.mkstemp(prefix="ffmpeg_update_", suffix=".zip")
            os.close(fd)

            dl_req = urllib.request.Request(download_url, headers={"User-Agent": f"yt-dlp-gui/{APP_VERSION}"})
            downloaded = 0
            last_reported_pct = -1
            with urllib.request.urlopen(dl_req, timeout=60) as dl_resp, open(tmp_zip_path, "wb") as out_f:
                total_bytes = expected_size or int(dl_resp.headers.get("Content-Length") or 0)
                while True:
                    if self.cancel_requested:
                        self.msg_queue.put(("log", ("[WARNING] FFmpeg update cancelled by user.\n", "warning")))
                        returncode = 0
                        return
                    chunk = dl_resp.read(65536)
                    if not chunk:
                        break
                    out_f.write(chunk)
                    downloaded += len(chunk)
                    if total_bytes > 0:
                        pct = min(99.0, (downloaded / total_bytes) * 100.0)
                        if int(pct) >= last_reported_pct + 2 or downloaded == total_bytes:
                            last_reported_pct = int(pct)
                            mb_done = downloaded / (1024 * 1024)
                            mb_tot = total_bytes / (1024 * 1024)
                            self.msg_queue.put(("progress", (pct, f"Downloading FFmpeg: {pct:.1f}% ({mb_done:.1f} / {mb_tot:.1f} MiB)")))

            self.msg_queue.put(("progress", (99.0, "Extracting ffmpeg.exe & ffprobe.exe...")))
            self.msg_queue.put(("log", ("[Merger] Extracting ffmpeg.exe and ffprobe.exe...\n", "ffmpeg")))

            os.makedirs(target_ffmpeg_dir, exist_ok=True)
            extracted_files = []
            with zipfile.ZipFile(tmp_zip_path, "r") as zf:
                for member in zf.infolist():
                    lower_name = member.filename.lower().replace("\\", "/")
                    if lower_name.endswith("/ffmpeg.exe") or lower_name == "ffmpeg.exe":
                        target_name = "ffmpeg.exe"
                    elif lower_name.endswith("/ffprobe.exe") or lower_name == "ffprobe.exe":
                        target_name = "ffprobe.exe"
                    else:
                        continue
                    dest_path = os.path.join(target_ffmpeg_dir, target_name)
                    tmp_dest = dest_path + ".new"
                    with zf.open(member) as src_f, open(tmp_dest, "wb") as dst_f:
                        shutil.copyfileobj(src_f, dst_f)
                    os.replace(tmp_dest, dest_path)
                    extracted_files.append(target_name)

            if "ffmpeg.exe" not in extracted_files or "ffprobe.exe" not in extracted_files:
                raise RuntimeError("Archive did not contain both ffmpeg.exe and ffprobe.exe.")

            # Preserve bundled QuickJS runtime alongside updated FFmpeg binaries
            target_qjs = os.path.join(target_ffmpeg_dir, "qjs.exe")
            bundled_qjs = os.path.join(get_bundled_dir(), "ffmpeg", "qjs.exe")
            if not os.path.isfile(target_qjs) and os.path.isfile(bundled_qjs):
                shutil.copy2(bundled_qjs, target_qjs)
                self.msg_queue.put(("log", ("[Info] Preserved bundled qjs.exe alongside updated FFmpeg.\n", "info")))

            self.detect_dependencies()
            new_ver = self.get_local_ffmpeg_version()
            self.ffmpeg_release_tag = tag_name
            self.save_settings()
            self.msg_queue.put(("log", (f"[OK] Updated FFmpeg: {new_ver}\n", "success")))
            returncode = 0
        except urllib.error.URLError as e:
            err_text = f"ERROR: Network error while checking/downloading FFmpeg: {e}"
            error_lines.append(err_text)
            self.msg_queue.put(("log", (err_text + "\n", "error")))
        except Exception as e:
            err_text = f"ERROR: Failed to update FFmpeg: {e}"
            error_lines.append(err_text)
            self.msg_queue.put(("log", (err_text + "\n", "error")))
        finally:
            if tmp_zip_path and os.path.isfile(tmp_zip_path):
                try:
                    os.remove(tmp_zip_path)
                except Exception:
                    pass
            self.msg_queue.put(("finished", ("ffmpeg_update", returncode, fatal_lines, error_lines, warning_lines)))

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
        if not self.is_running:
            return
        self.cancel_requested = True
        self.status_var.set("Cancelling process...")
        if self.current_process is not None:
            self._terminate_process_tree(self.current_process)

    def worker_run_cmd(self, cmd, task_type, fallback_cmd=None, download_ctx=None, task_meta=None):
        """Background thread executing yt-dlp.exe and pushing events to self.msg_queue."""
        self.msg_queue.put(("clear_log", None))

        error_lines = []
        warning_lines = []
        fatal_lines = []
        returncode = -1
        existing_file_note = None

        if task_type == "download" and download_ctx is not None:
            self.msg_queue.put(("status", "Checking if target output file already exists..."))
            self.msg_queue.put(("log", ("[Info] Pre-flight check: Checking if target file already exists...\n", "info")))
            existing_file, candidates = self._probe_existing_output_files(download_ctx)
            if self.cancel_requested:
                returncode = 0
                self.msg_queue.put(("finished", (task_type, returncode, fatal_lines, error_lines, warning_lines, task_meta)))
                return
            if existing_file:
                dup_idx, dup_preview = self.compute_next_duplicate_path(existing_file, candidates)
                decision_event = threading.Event()
                decision_holder = {"choice": "cancel"}
                self.msg_queue.put(("status", f"Existing file found: {os.path.basename(existing_file)} — waiting for user choice..."))
                self.msg_queue.put((
                    "prompt_existing_file",
                    (existing_file, dup_idx, dup_preview, decision_holder, decision_event),
                ))
                while not decision_event.wait(timeout=0.1):
                    if self.cancel_requested:
                        break
                choice_taken = "cancel" if self.cancel_requested else decision_holder.get("choice", "cancel")
                if choice_taken == "cancel":
                    self.cancel_requested = True
                    self.msg_queue.put(("log", ("[Info] Download cancelled — existing file kept untouched.\n", "info")))
                    returncode = 0
                    self.msg_queue.put(("finished", (task_type, returncode, fatal_lines, error_lines, warning_lines, task_meta)))
                    return
                if choice_taken == "overwrite":
                    existing_file_note = f"OVERWRITE ({os.path.basename(existing_file)})"
                    cmd = self._assemble_download_cmd(
                        download_ctx["url"],
                        download_ctx["choice"],
                        download_ctx["preset"],
                        download_ctx["mode_type"],
                        download_ctx["output_dir"],
                        download_ctx["cookies_args"],
                        download_ctx["custom_args"],
                        force_hls_fallback=False,
                        overwrite_mode="overwrite",
                    )
                    if fallback_cmd is not None:
                        fallback_cmd = self._assemble_download_cmd(
                            download_ctx["url"],
                            download_ctx["choice"],
                            download_ctx["preset"],
                            download_ctx["mode_type"],
                            download_ctx["output_dir"],
                            download_ctx["cookies_args"],
                            download_ctx["custom_args"],
                            force_hls_fallback=True,
                            overwrite_mode="overwrite",
                        )
                elif choice_taken == "duplicate":
                    existing_file_note = f"DUPLICATE -> {os.path.basename(dup_preview)}"
                    cmd = self._assemble_download_cmd(
                        download_ctx["url"],
                        download_ctx["choice"],
                        download_ctx["preset"],
                        download_ctx["mode_type"],
                        download_ctx["output_dir"],
                        download_ctx["cookies_args"],
                        download_ctx["custom_args"],
                        force_hls_fallback=False,
                        overwrite_mode="duplicate",
                        duplicate_index=dup_idx,
                    )
                    if fallback_cmd is not None:
                        fallback_cmd = self._assemble_download_cmd(
                            download_ctx["url"],
                            download_ctx["choice"],
                            download_ctx["preset"],
                            download_ctx["mode_type"],
                            download_ctx["output_dir"],
                            download_ctx["cookies_args"],
                            download_ctx["custom_args"],
                            force_hls_fallback=True,
                            overwrite_mode="duplicate",
                            duplicate_index=dup_idx,
                        )

        header_lines = [
            f"[Info] Task Started : {task_type.upper()}\n",
            f"[Info] Mode Selected: {self.choice_var.get()} (Playlist={'Yes' if self.playlist_var.get() else 'No'})\n",
            f"[Info] Output Folder: {self.output_dir_var.get()}\n",
            f"[Info] Cookies Auth : {self.cookies_mode_var.get()}\n",
            f"[Info] Network Mode : {self.net_mode_var.get()} (Auto-HLS Fallback={'Enabled' if fallback_cmd else 'Off'})\n",
        ]
        if existing_file_note:
            header_lines.append(f"[Info] Existing File: {existing_file_note}\n")
        header_lines.extend([
            f"[Info] FFmpeg Suite : {'OK (' + self.ffmpeg_dir + ')' if self.has_ffmpeg else 'WARNING: NOT FOUND'}\n",
            f"[Info] JS Runtime   : {self.js_runtime_label}\n",
            f"[Info] Command Line : {' '.join(shlex.quote(c) for c in cmd)}\n",
            "-" * 88 + "\n"
        ])
        for hline in header_lines:
            self.msg_queue.put(("log", (hline, "info" if not hline.startswith("-") else "debug")))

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
            self.msg_queue.put(("finished", (task_type, returncode, fatal_lines, error_lines, warning_lines, task_meta)))

    def process_queue(self):
        """Poll messages from background threads safely on the main Tkinter loop."""
        try:
            while True:
                msg_type, payload = self.msg_queue.get_nowait()
                if msg_type == "clear_log":
                    self.log.delete("1.0", tk.END)
                elif msg_type == "status":
                    self.status_var.set(payload)
                elif msg_type == "progress":
                    pct, status_text = payload
                    self.progress_var.set(min(max(pct, 0.0), 100.0))
                    self.pct_var.set(f"{pct:.1f}%")
                    self.status_var.set(status_text)
                elif msg_type == "log":
                    text, tag = payload
                    self.append_log(text, tag)
                elif msg_type == "output_line":
                    self.append_log(payload)
                    self.parse_progress_from_line(payload)
                elif msg_type == "prompt_existing_file":
                    existing_file, dup_idx, dup_preview, decision_holder, decision_event = payload
                    self.prompt_existing_file_dialog(existing_file, dup_idx, dup_preview, decision_holder, decision_event)
                elif msg_type == "finished":
                    if len(payload) == 6:
                        task_type, returncode, fatal_lines, error_lines, warning_lines, task_meta = payload
                    else:
                        task_type, returncode, fatal_lines, error_lines, warning_lines = payload
                        task_meta = None
                    self.handle_task_finished(task_type, returncode, fatal_lines, error_lines, warning_lines, task_meta)
        except queue.Empty:
            pass
        finally:
            self.root.after(50, self.process_queue)

    def is_auth_or_cookie_error(self, error_text):
        """Return (is_auth_error, is_cookie_lock) for error output strings."""
        lower = (error_text or "").lower()
        is_cookie_lock = any(
            k in lower
            for k in ("could not copy chrome cookie", "dpapi", "failed to decrypt", "cookie database")
        )
        auth_tokens = (
            "sign in to confirm",
            "not a bot",
            "could not authenticate",
            "requires authentication",
            "oauth",
            "nsfw",
            "age-restricted",
            "inappropriate for some users",
            "members-only",
            "join this channel",
            "channel's members",
            "private video",
            "protected",
            "sign in",
            "log in",
            "login required",
            "logged-in",
            "guest token",
            "use --cookies",
            "netscape format",
        )
        is_auth_err = is_cookie_lock or any(tok in lower for tok in auth_tokens)
        return is_auth_err, is_cookie_lock

    def show_auth_error_dialog(self, task_type, error_summary, is_cookie_lock=False):
        """Show an actionable authentication/cookie guidance popup with direct Tutorial & Settings buttons."""
        dlg = tk.Toplevel(self.root)
        dlg.title(f"Authentication / Cookies Needed — {APP_NAME} v{APP_VERSION}")
        dlg.geometry("690x490")
        dlg.minsize(580, 420)
        dlg.configure(bg=THEME["bg_app"])
        dlg.transient(self.root)
        dlg.grab_set()
        dlg._is_auth_error_dialog = True

        hdr = ttk.Frame(dlg, style="Header.TFrame", padding=(14, 10))
        hdr.pack(fill=tk.X)
        ttk.Label(
            hdr,
            text="🔒 Authentication / Cookies Setup Needed",
            style="HeaderTitle.TLabel",
            font=("Segoe UI", 11, "bold")
        ).pack(anchor="w")
        ttk.Label(
            hdr,
            text="Why this happened & how to authenticate safely with browser cookies or cookies.txt",
            style="HeaderSub.TLabel",
            font=("Segoe UI", 8)
        ).pack(anchor="w", pady=(2, 0))

        card = ttk.Frame(dlg, style="Card.TFrame", padding=12)
        card.pack(fill=tk.X, padx=12, pady=(10, 6))

        if is_cookie_lock:
            why_title = "Windows Browser Cookie Database Lock Detected (Chrome / Edge / Brave):"
            why_body = (
                "Chromium browsers on Windows lock the cookie database while open and encrypt keys with DPAPI.\n\n"
                "Recommended fixes (no password sharing needed):\n"
                "  1. Switch Cookies to 'Browser: Firefox' in Settings -> Auth & Network (if signed in on Firefox), OR\n"
                "  2. Export a Netscape cookies.txt once in an Incognito window and pick 'Cookies File (.txt)', OR\n"
                "  3. Close ALL Chrome/Edge windows completely (including background tray icons) before retrying."
            )
        else:
            why_title = "This video requires signed-in session cookies (or bot/age verification):"
            why_body = (
                "yt-dlp does not ask for your password or OAuth login directly — Google/Twitter/Bilibili require\n"
                "cookies from a browser session where you are already logged in.\n\n"
                "Quick 3-step fix:\n"
                "  1. Click [📖 Step-by-Step Cookies Guide] below for exact screenshots/steps (takes ~1 minute).\n"
                "  2. Use 'Browser: Firefox' OR export a Netscape cookies.txt file using Incognito mode.\n"
                "  3. Open [⚙ Open Auth & Network Settings] and select your browser or cookies.txt file."
            )

        ttk.Label(card, text=why_title, style="Card.TLabel", font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(0, 4))
        why_lbl = ttk.Label(card, text=why_body, style="CardMuted.TLabel", font=("Segoe UI", 8), justify=tk.LEFT)
        why_lbl.pack(anchor="w", fill=tk.X)
        card.bind("<Configure>", lambda e: why_lbl.config(wraplength=max(300, e.width - 28)))

        err_lf = ttk.LabelFrame(dlg, text=f"Technical Error Output ({task_type})", padding=8)
        err_lf.pack(fill=tk.BOTH, expand=True, padx=12, pady=(4, 6))
        err_txt = scrolledtext.ScrolledText(
            err_lf,
            height=6,
            font=("Consolas", 8),
            wrap=tk.WORD,
            bg=THEME["console_bg"],
            fg="#FF9999"
        )
        err_txt.pack(fill=tk.BOTH, expand=True)
        err_txt.insert("1.0", error_summary)
        err_txt.config(state=tk.DISABLED)

        footer = ttk.Frame(dlg, padding=(12, 8))
        footer.pack(fill=tk.X)
        ttk.Button(
            footer,
            text="📖 Step-by-Step Cookies Guide",
            style="Accent.TButton",
            command=lambda: self.show_cookies_tutorial_dialog(parent=dlg)
        ).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(
            footer,
            text="⚙ Open Auth & Network Settings",
            style="Primary.TButton",
            command=lambda: (dlg.destroy(), self.open_settings_dialog(initial_tab=1))
        ).pack(side=tk.LEFT)
        ttk.Button(footer, text="Close", command=dlg.destroy).pack(side=tk.RIGHT)

    def show_cookies_tutorial_dialog(self, parent=None):
        """Open the dedicated Step-by-Step Cookies & Login Setup Tutorial dialog."""
        dlg = tk.Toplevel(parent or self.root)
        dlg.title(f"Step-by-Step Cookies & Login Guide — {APP_NAME} v{APP_VERSION}")
        dlg.geometry("790x590")
        dlg.minsize(640, 440)
        dlg.configure(bg=THEME["bg_app"])
        dlg.transient(parent or self.root)
        if parent is not None:
            dlg.grab_set()

        hdr = ttk.Frame(dlg, style="Header.TFrame", padding=(12, 8))
        hdr.pack(fill=tk.X)
        if self.header_logo_photo is not None:
            ttk.Label(hdr, image=self.header_logo_photo, style="HeaderTitle.TLabel").pack(side=tk.LEFT, padx=(0, 10))
        h_text = ttk.Frame(hdr, style="Header.TFrame")
        h_text.pack(side=tk.LEFT, fill=tk.X, expand=True)
        ttk.Label(
            h_text,
            text="Step-by-Step Cookies & Login Authentication Guide",
            style="HeaderTitle.TLabel",
            font=("Segoe UI", 11, "bold")
        ).pack(anchor="w")
        sub_lbl = ttk.Label(
            h_text,
            text="Learn why cookies are needed, why Chrome/Edge lock databases on Windows, and how to export cookies.txt safely.",
            style="HeaderSub.TLabel",
            font=("Segoe UI", 8),
            justify=tk.LEFT
        )
        sub_lbl.pack(anchor="w", fill=tk.X, pady=(2, 0))
        h_text.bind("<Configure>", lambda e: sub_lbl.config(wraplength=max(280, e.width - 12)))

        body = ttk.Frame(dlg, padding=(12, 8))
        body.pack(fill=tk.BOTH, expand=True)

        guide_view = scrolledtext.ScrolledText(
            body,
            font=("Consolas", 9),
            wrap=tk.WORD,
            bg=THEME["console_bg"],
            fg=THEME["console_fg"]
        )
        guide_view.pack(fill=tk.BOTH, expand=True)
        guide_view.tag_config("section", foreground="#98CCD3", font=("Consolas", 9, "bold"))
        guide_view.tag_config("step", foreground="#8CE99A", font=("Consolas", 9, "bold"))
        guide_view.tag_config("important", foreground="#FFB86C", font=("Consolas", 9, "bold"))

        for line in COOKIES_TUTORIAL_TEXT.splitlines(keepends=True):
            stripped = line.strip()
            if stripped.startswith("===") or stripped.startswith("---") or stripped.startswith("SECTION ") or stripped.startswith("WHY "):
                guide_view.insert(tk.END, line, "section")
            elif stripped.startswith("Step ") or stripped.startswith("Quick ") or stripped.startswith("Method "):
                guide_view.insert(tk.END, line, "step")
            elif any(k in stripped for k in ("IMPORTANT:", "SAFETY RULES", "NEVER ", "ERROR:")):
                guide_view.insert(tk.END, line, "important")
            else:
                guide_view.insert(tk.END, line)
        guide_view.config(state=tk.DISABLED)

        def go_to_auth_settings():
            if parent is not None and getattr(parent, "_is_settings_dialog", False):
                dlg.destroy()
                if hasattr(parent, "_settings_notebook"):
                    parent._settings_notebook.select(1)
                parent.focus_force()
            else:
                dlg.destroy()
                if parent is not None and getattr(parent, "_is_auth_error_dialog", False):
                    parent.destroy()
                self.open_settings_dialog(initial_tab=1)

        footer = ttk.Frame(dlg, padding=(12, 8))
        footer.pack(fill=tk.X)
        ttk.Button(
            footer,
            text="⚙ Open Auth & Network Settings",
            style="Accent.TButton",
            command=go_to_auth_settings
        ).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(
            footer,
            text="Open HOW_TO_USE.txt in Notepad",
            command=lambda: self.open_tutorial_file(parent=dlg)
        ).pack(side=tk.LEFT)
        ttk.Button(footer, text="Close", style="Primary.TButton", command=dlg.destroy).pack(side=tk.RIGHT)

    def prompt_existing_file_dialog(self, existing_file, dup_idx, dup_preview, decision_holder, decision_event):
        """Show a thread-blocking modal prompt asking the user to Overwrite, Duplicate, or Cancel."""
        dlg = tk.Toplevel(self.root)
        dlg.title(f"File Already Exists — {APP_NAME} v{APP_VERSION}")
        dlg.geometry("630x360")
        dlg.minsize(540, 310)
        dlg.configure(bg=THEME["bg_app"])
        dlg.transient(self.root)
        dlg.grab_set()

        hdr = ttk.Frame(dlg, style="Header.TFrame", padding=(14, 10))
        hdr.pack(fill=tk.X)
        ttk.Label(
            hdr,
            text="⚠ File Already Downloaded",
            style="HeaderTitle.TLabel",
            font=("Segoe UI", 11, "bold")
        ).pack(anchor="w")
        ttk.Label(
            hdr,
            text="A matching media file already exists in your destination folder.",
            style="HeaderSub.TLabel",
            font=("Segoe UI", 8)
        ).pack(anchor="w", pady=(2, 0))

        card = ttk.Frame(dlg, style="Card.TFrame", padding=14)
        card.pack(fill=tk.BOTH, expand=True, padx=12, pady=(10, 6))

        fname = os.path.basename(existing_file)
        folder = os.path.dirname(existing_file)
        dup_name = os.path.basename(dup_preview)
        try:
            st = os.stat(existing_file)
            size_mb = st.st_size / (1024 * 1024)
            mtime = datetime.datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M:%S")
            meta_str = f"{size_mb:.2f} MB  •  Modified {mtime}"
        except Exception:
            meta_str = "Existing local file"

        ttk.Label(card, text="Existing File:", style="CardMuted.TLabel", font=("Segoe UI", 8, "bold")).pack(anchor="w")
        fname_lbl = ttk.Label(card, text=fname, style="Card.TLabel", font=("Segoe UI", 10, "bold"), justify=tk.LEFT)
        fname_lbl.pack(anchor="w", fill=tk.X, pady=(2, 2))
        ttk.Label(card, text=meta_str, style="CardMuted.TLabel", font=("Segoe UI", 8)).pack(anchor="w")
        folder_lbl = ttk.Label(card, text=f"Folder: {folder}", style="CardMuted.TLabel", font=("Segoe UI", 8), justify=tk.LEFT)
        folder_lbl.pack(anchor="w", fill=tk.X, pady=(2, 10))

        hint_text = (
            f"Choose how you want to proceed:\n"
            f"  • Overwrite File: Replaces '{fname}' with a fresh download.\n"
            f"  • Duplicate ({dup_idx}): Keeps the existing file and saves as '{dup_name}'.\n"
            f"  • Cancel: Stops now and leaves the existing file untouched."
        )
        hint_lbl = ttk.Label(card, text=hint_text, style="Card.TLabel", font=("Segoe UI", 8), justify=tk.LEFT)
        hint_lbl.pack(anchor="w", fill=tk.X)

        card.bind(
            "<Configure>",
            lambda e: (
                fname_lbl.config(wraplength=max(300, e.width - 32)),
                folder_lbl.config(wraplength=max(300, e.width - 32)),
                hint_lbl.config(wraplength=max(300, e.width - 32)),
            )
        )

        def finish_choice(choice_val):
            decision_holder["choice"] = choice_val
            try:
                dlg.destroy()
            finally:
                decision_event.set()

        footer = ttk.Frame(dlg, padding=(12, 8))
        footer.pack(fill=tk.X)
        ttk.Button(
            footer,
            text="↻ Overwrite File",
            style="Danger.TButton",
            command=lambda: finish_choice("overwrite")
        ).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(
            footer,
            text=f"➕ Duplicate ({dup_idx})",
            style="Primary.TButton",
            command=lambda: finish_choice("duplicate")
        ).pack(side=tk.LEFT)
        ttk.Button(
            footer,
            text="Cancel",
            command=lambda: finish_choice("cancel")
        ).pack(side=tk.RIGHT)

        dlg.bind("<Escape>", lambda e: finish_choice("cancel"))
        dlg.protocol("WM_DELETE_WINDOW", lambda: finish_choice("cancel"))

    def handle_task_finished(self, task_type, returncode, fatal_lines, error_lines, warning_lines, task_meta=None):
        """Classify task completion into Fatal Error, Simple Error, Warning, or Clean Success."""
        self.active_download_url = ""
        self.set_running_state(False)
        self.update_dependency_banner()

        task_norm_url = ""
        if isinstance(task_meta, dict):
            task_norm_url = task_meta.get("url", "") or ""

        if self.cancel_requested:
            self.status_var.set("Cancelled by user.")
            self.append_log("\n--- Cancelled by User ---\n", "warning")
            self.update_url_session_indicator()
            return

        if fatal_lines:
            if task_type == "download" and task_norm_url:
                if self.session_url_history.get(task_norm_url, {}).get("status") != "downloaded":
                    self.session_url_history[task_norm_url] = {"status": "failed", "count": 0, "last_file": ""}
            self.update_url_session_indicator()
            self.status_var.set("FATAL ERROR: Binary execution failed!")
            self.append_log("\n--- FATAL ERROR: Process Could Not Run ---\n", "fatal")
            messagebox.showerror(
                "Fatal Error",
                "A fatal system/binary error occurred:\n\n" + "\n\n".join(fatal_lines)
            )
            return

        if returncode != 0:
            if task_type == "download" and task_norm_url:
                if self.session_url_history.get(task_norm_url, {}).get("status") != "downloaded":
                    self.session_url_history[task_norm_url] = {"status": "failed", "count": 0, "last_file": ""}
            self.update_url_session_indicator()
            self.status_var.set(f"Error (Exit Code: {returncode}) — Check message or log.")
            self.append_log(f"\n--- Process Exited with Error (Exit Code: {returncode}) ---\n", "error")
            summary = "\n\n".join(error_lines[:4]) if error_lines else (
                f"Operation exited with code {returncode}.\nPlease check the verbose log for details."
            )
            joined_err = "\n".join(error_lines).lower()
            is_auth_err, is_cookie_lock = self.is_auth_or_cookie_error(joined_err)
            if is_auth_err:
                self.show_auth_error_dialog(task_type, summary, is_cookie_lock=is_cookie_lock)
                return
            if any(k in joined_err for k in ("timed out", "googlevideo.com", "connectionreseterror", "incompleteread")):
                summary += (
                    "\n\nTip: Connection to the media CDN timed out repeatedly. "
                    "Open Settings -> Auth & Network and switch Network / CDN to 'YouTube Anti-Stall (IPv4 + HLS m3u8 + 4x Frag)'."
                )
            messagebox.showerror(
                "Error Detected",
                f"The {task_type} could not be completed due to an error:\n\n{summary}"
            )
            return

        if task_type == "download" and task_norm_url:
            prev_cnt = int(self.session_url_history.get(task_norm_url, {}).get("count", 0))
            self.session_url_history[task_norm_url] = {
                "status": "downloaded",
                "count": prev_cnt + 1,
                "last_file": "",
            }
        self.update_url_session_indicator()

        self.progress_var.set(100.0)
        self.pct_var.set("100.0%")

        if error_lines:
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
                self.append_log("\n--- yt-dlp Update Finished Successfully (Exit Code: 0) ---\n", "success")
            elif task_type == "ffmpeg_update":
                self.status_var.set("FFmpeg & FFprobe updated successfully!")
                self.append_log("\n--- FFmpeg Update Finished Successfully (Exit Code: 0) ---\n", "success")
            else:
                self.status_var.set("Download & post-processing completed successfully!")
                self.append_log("\n--- Finished Successfully (Exit Code: 0) ---\n", "success")

    def open_settings_dialog(self, initial_tab=0):
        """Open the dedicated 3-tab Settings modal window (Output & Media, Auth & Network, Advanced & Config)."""
        dlg = tk.Toplevel(self.root)
        dlg.title(f"Settings — {APP_NAME} v{APP_VERSION}")
        dlg.geometry("760x555")
        dlg.minsize(660, 480)
        dlg.configure(bg=THEME["bg_app"])
        dlg.transient(self.root)
        dlg.grab_set()
        dlg._is_settings_dialog = True

        # Header
        hdr = ttk.Frame(dlg, style="Header.TFrame", padding=(14, 10))
        hdr.pack(fill=tk.X)
        ttk.Label(
            hdr,
            text="⚙ Application & Downloader Settings",
            style="HeaderTitle.TLabel",
            font=("Segoe UI", 11, "bold")
        ).pack(anchor="w")
        ttk.Label(
            hdr,
            text="Configure output folder, subtitles, thumbnails, cookies, CDN mitigation, and yt-dlp.conf.",
            style="HeaderSub.TLabel",
            font=("Segoe UI", 8)
        ).pack(anchor="w", pady=(2, 0))

        notebook = ttk.Notebook(dlg)
        notebook.pack(fill=tk.BOTH, expand=True, padx=12, pady=(10, 6))
        dlg._settings_notebook = notebook

        # --- TAB 1: Output & Media ---
        tab_media = ttk.Frame(notebook, padding=12)
        notebook.add(tab_media, text="Output & Media")

        out_lf = ttk.LabelFrame(tab_media, text="Output Folder", padding=10)
        out_lf.pack(fill=tk.X, pady=(0, 10))
        out_row = ttk.Frame(out_lf)
        out_row.pack(fill=tk.X)
        ttk.Button(out_row, text="Default", width=8, command=self.reset_output_dir).pack(side=tk.RIGHT, padx=(4, 0))
        ttk.Button(out_row, text="Open Folder", width=11, command=self.open_output_dir).pack(side=tk.RIGHT, padx=(4, 0))
        ttk.Button(out_row, text="Browse...", width=9, command=lambda: self.browse_output_dir(parent=dlg)).pack(side=tk.RIGHT, padx=(6, 0))
        ttk.Entry(out_row, textvariable=self.output_dir_var).pack(side=tk.LEFT, fill=tk.X, expand=True)

        subs_lf = ttk.LabelFrame(tab_media, text="Subtitles", padding=10)
        subs_lf.pack(fill=tk.X, pady=(0, 10))
        subs_row1 = ttk.Frame(subs_lf)
        subs_row1.pack(fill=tk.X, pady=(0, 6))
        ttk.Checkbutton(subs_row1, text="Embed Subtitles (Default)", variable=self.embed_subs_var).pack(side=tk.LEFT, padx=(0, 16))
        ttk.Checkbutton(subs_row1, text="Save Subtitle File (.srt)", variable=self.write_subs_var).pack(side=tk.LEFT, padx=(0, 16))
        ttk.Checkbutton(subs_row1, text="Auto-Subs Fallback", variable=self.auto_subs_var).pack(side=tk.LEFT)

        subs_row2 = ttk.Frame(subs_lf)
        subs_row2.pack(fill=tk.X)
        ttk.Label(subs_row2, text="Subtitle Languages (yt-dlp --sub-langs):").pack(side=tk.LEFT, padx=(0, 8))
        ttk.Entry(subs_row2, textvariable=self.sub_langs_var, width=24).pack(side=tk.LEFT)

        thumb_lf = ttk.LabelFrame(tab_media, text="Thumbnails", padding=10)
        thumb_lf.pack(fill=tk.X)
        ttk.Checkbutton(
            thumb_lf,
            text="Embed Thumbnail in Media (--embed-thumbnail)",
            variable=self.embed_thumb_var
        ).pack(anchor="w", pady=(0, 4))
        ttk.Checkbutton(
            thumb_lf,
            text="Save Thumbnail File (.png — same folder as video)",
            variable=self.write_thumb_var
        ).pack(anchor="w")

        # --- TAB 2: Auth & Network ---
        tab_net = ttk.Frame(notebook, padding=12)
        notebook.add(tab_net, text="Auth & Network")

        cook_lf = ttk.LabelFrame(tab_net, text="Cookies (Authentication for Twitter/X, Bilibili & Login-Gated Media)", padding=10)
        cook_lf.pack(fill=tk.X, pady=(0, 10))
        cook_row = ttk.Frame(cook_lf)
        cook_row.pack(fill=tk.X)

        self.btn_browse_cookies = ttk.Button(
            cook_row,
            text="Browse .txt...",
            width=13,
            command=lambda: self.browse_cookies_file(parent=dlg),
            state=tk.DISABLED
        )
        self.btn_browse_cookies.pack(side=tk.RIGHT, padx=(5, 0))

        cook_combo = ttk.Combobox(
            cook_row,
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
        cook_combo.pack(side=tk.LEFT, padx=(0, 6))
        cook_combo.bind("<<ComboboxSelected>>", self.on_cookies_mode_changed)

        self.cookies_file_entry = ttk.Entry(cook_row, textvariable=self.cookies_file_var, state=tk.DISABLED)
        self.cookies_file_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.on_cookies_mode_changed()

        cook_tip = ttk.Label(
            cook_lf,
            text="Tip: On Windows, Chrome/Edge lock cookies while open. Close Chrome/Edge, use Firefox, or export a Netscape cookies.txt file.",
            font=("Segoe UI", 8),
            foreground=THEME["fg_muted"],
            justify=tk.LEFT
        )
        cook_tip.pack(anchor="w", fill=tk.X, pady=(6, 0))
        cook_lf.bind("<Configure>", lambda e: cook_tip.config(wraplength=max(260, e.width - 24)))

        cook_help_row = ttk.Frame(cook_lf)
        cook_help_row.pack(fill=tk.X, pady=(6, 0))
        ttk.Button(
            cook_help_row,
            text="📖 Step-by-Step Cookies & Login Tutorial...",
            style="Accent.TButton",
            command=lambda: self.show_cookies_tutorial_dialog(parent=dlg)
        ).pack(side=tk.LEFT)

        net_lf = ttk.LabelFrame(tab_net, text="Network / CDN Timeout Mitigation", padding=10)
        net_lf.pack(fill=tk.X)
        net_row = ttk.Frame(net_lf)
        net_row.pack(fill=tk.X)
        ttk.Combobox(
            net_row,
            textvariable=self.net_mode_var,
            values=[
                "Recommended (Force IPv4 + Chunked CDN)",
                "YouTube Anti-Stall (IPv4 + HLS m3u8 + 4x Frag)",
                "Standard (OS Default IPv4/IPv6)",
                "Force IPv6 Only (-6)",
            ],
            state="readonly",
            width=42
        ).pack(side=tk.LEFT, padx=(0, 12))
        ttk.Checkbutton(
            net_row,
            text="Auto-Switch to HLS if CDN Times Out",
            variable=self.auto_fallback_var
        ).pack(side=tk.LEFT)

        net_tip = ttk.Label(
            net_lf,
            text="Recommended mode forces IPv4 (-4), 2M YouTube HTTP chunking, and 4x concurrent fragments. Auto-Switch retries via segmented HLS m3u8 after 2 consecutive Read timed out stalls.",
            font=("Segoe UI", 8),
            foreground=THEME["fg_muted"],
            justify=tk.LEFT
        )
        net_tip.pack(anchor="w", fill=tk.X, pady=(6, 0))
        net_lf.bind("<Configure>", lambda e: net_tip.config(wraplength=max(260, e.width - 24)))

        # --- TAB 3: Advanced & Config ---
        tab_adv = ttk.Frame(notebook, padding=12)
        notebook.add(tab_adv, text="Advanced & Config")

        syn_lf = ttk.LabelFrame(tab_adv, text="Extra Custom yt-dlp Syntax", padding=10)
        syn_lf.pack(fill=tk.X, pady=(0, 10))
        syn_row = ttk.Frame(syn_lf)
        syn_row.pack(fill=tk.X)
        ttk.Button(syn_row, text="Clear", width=8, command=lambda: self.custom_syntax_var.set("")).pack(side=tk.RIGHT, padx=(5, 0))
        ttk.Entry(syn_row, textvariable=self.custom_syntax_var).pack(side=tk.LEFT, fill=tk.X, expand=True)
        syn_tip = ttk.Label(
            syn_lf,
            text="Extra flags typed here are appended to every download (e.g. --playlist-items 1-5 or --limit-rate 5M).",
            font=("Segoe UI", 8),
            foreground=THEME["fg_muted"],
            justify=tk.LEFT
        )
        syn_tip.pack(anchor="w", fill=tk.X, pady=(6, 0))
        syn_lf.bind("<Configure>", lambda e: syn_tip.config(wraplength=max(260, e.width - 24)))

        conf_lf = ttk.LabelFrame(tab_adv, text="Logging & yt-dlp.conf", padding=10)
        conf_lf.pack(fill=tk.X, pady=(0, 10))
        conf_row = ttk.Frame(conf_lf)
        conf_row.pack(fill=tk.X)
        ttk.Checkbutton(conf_row, text="Verbose Output (-v / Thorough Log)", variable=self.verbose_var).pack(side=tk.LEFT, padx=(0, 16))
        ttk.Checkbutton(conf_row, text="Use yt-dlp.conf", variable=self.use_conf_var).pack(side=tk.LEFT, padx=(0, 12))
        ttk.Button(conf_row, text="Edit yt-dlp.conf...", command=self.open_config_editor).pack(side=tk.LEFT)

        tools_lf = ttk.LabelFrame(tab_adv, text="Diagnostics & Utilities", padding=10)
        tools_lf.pack(fill=tk.X)
        ttk.Button(
            tools_lf,
            text="🩺 Run Self-Diagnostic",
            command=lambda: self.run_self_diagnostics(startup=False)
        ).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(
            tools_lf,
            text="🌐 Supported Sites Explorer (1,740+)",
            command=self.show_supported_sites_dialog
        ).pack(side=tk.LEFT)

        # Footer Buttons
        footer = ttk.Frame(dlg, padding=(12, 8))
        footer.pack(fill=tk.X)

        def reset_all_defaults():
            if messagebox.askyesno("Reset Settings", "Reset all GUI settings to defaults?", parent=dlg):
                defs = self.get_default_settings()
                self.output_dir_var.set(defs["output_dir"])
                self.embed_subs_var.set(defs["embed_subs"])
                self.write_subs_var.set(defs["write_subs"])
                self.auto_subs_var.set(defs["auto_subs"])
                self.sub_langs_var.set(defs["sub_langs"])
                self.embed_thumb_var.set(defs["embed_thumb"])
                self.write_thumb_var.set(defs["write_thumb"])
                self.cookies_mode_var.set(defs["cookies_mode"])
                self.cookies_file_var.set(defs["cookies_file"])
                self.net_mode_var.set(defs["net_mode"])
                self.auto_fallback_var.set(defs["auto_fallback"])
                self.custom_syntax_var.set(defs["custom_syntax"])
                self.verbose_var.set(defs["verbose"])
                self.use_conf_var.set(defs["use_conf"])
                self.on_cookies_mode_changed()

        def save_and_close():
            self.save_settings()
            self.update_settings_summary()
            dlg.destroy()

        ttk.Button(footer, text="Reset Defaults", command=reset_all_defaults).pack(side=tk.LEFT)
        ttk.Button(footer, text="Save & Close", style="Primary.TButton", command=save_and_close).pack(side=tk.RIGHT)
        if isinstance(initial_tab, int) and 0 <= initial_tab < 3:
            notebook.select(initial_tab)
        dlg.protocol("WM_DELETE_WINDOW", save_and_close)

    def show_about_dialog(self):
        """Display the dedicated About page with creator credits and upstream dependencies."""
        dlg = tk.Toplevel(self.root)
        dlg.title(f"About — {APP_NAME} v{APP_VERSION}")
        dlg.geometry("740x550")
        dlg.minsize(710, 490)
        dlg.configure(bg=THEME["bg_app"])
        dlg.transient(self.root)

        hdr = ttk.Frame(dlg, style="Header.TFrame", padding=(16, 12))
        hdr.pack(fill=tk.X)
        if self.header_logo_photo is not None:
            ttk.Label(hdr, image=self.header_logo_photo, style="HeaderTitle.TLabel").pack(side=tk.LEFT, padx=(0, 12))
        h_text = ttk.Frame(hdr, style="Header.TFrame")
        h_text.pack(side=tk.LEFT, fill=tk.X, expand=True)
        ttk.Label(
            h_text,
            text=f"{APP_NAME} v{APP_VERSION} (Portable)",
            style="HeaderTitle.TLabel",
            font=("Segoe UI", 12, "bold")
        ).pack(anchor="w")
        ttk.Label(
            h_text,
            text=f"Created & Maintained by @{APP_AUTHOR}  •  Release {APP_RELEASE_DATE}",
            style="HeaderSub.TLabel",
            font=("Segoe UI", 9)
        ).pack(anchor="w", pady=(2, 0))

        body = ttk.Frame(dlg, style="Card.TFrame", padding=14)
        body.pack(fill=tk.BOTH, expand=True, padx=14, pady=(12, 6))

        def add_link(parent_frame, text, url):
            lbl = tk.Label(
                parent_frame,
                text=text,
                bg=THEME["bg_card"],
                fg=THEME["primary"],
                font=("Segoe UI", 9, "underline"),
                cursor="hand2",
                anchor="w"
            )
            lbl.pack(anchor="w")
            lbl.bind("<Button-1>", lambda e: webbrowser.open(url))
            return lbl

        ttk.Label(
            body,
            text="A clean, portable Windows GUI wrapper built around the yt-dlp engine.",
            style="Card.TLabel",
            font=("Segoe UI", 9, "bold")
        ).pack(anchor="w", pady=(0, 4))
        add_link(body, f"Project GitHub: {APP_REPO_URL}", APP_REPO_URL)

        ttk.Separator(body, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)

        ttk.Label(
            body,
            text="Credits & Upstream Dependencies",
            style="Card.TLabel",
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w", pady=(0, 6))

        credits = [
            ("yt-dlp", "Core video/audio extraction & download engine", "https://github.com/yt-dlp/yt-dlp"),
            ("FFmpeg & yt-dlp/FFmpeg-Builds", "Video/audio merging, MP4/MP3 conversion, subtitle & thumbnail embedding", "https://github.com/yt-dlp/FFmpeg-Builds"),
            ("QuickJS-NG", "Standalone JavaScript runtime for yt-dlp-ejs YouTube challenges", "https://github.com/quickjs-ng/quickjs"),
            ("Python & Tkinter", "Cross-platform GUI runtime", "https://www.python.org"),
            ("PyInstaller", "Portable Windows single-file executable bundler", "https://pyinstaller.org"),
        ]
        for name, role, url in credits:
            row = ttk.Frame(body, style="CardInner.TFrame")
            row.pack(fill=tk.X, pady=3)
            ttk.Label(row, text=f"• {name} — {role}", style="Card.TLabel", font=("Segoe UI", 9, "bold")).pack(anchor="w")
            add_link(row, f"   {url}", url)

        footer = ttk.Frame(dlg, padding=(14, 8))
        footer.pack(fill=tk.X)
        ttk.Button(
            footer,
            text="Open GitHub Repo",
            style="Accent.TButton",
            command=lambda: webbrowser.open(APP_REPO_URL)
        ).pack(side=tk.LEFT)
        ttk.Button(
            footer,
            text="View Changelog",
            command=self.show_changelog_dialog
        ).pack(side=tk.LEFT, padx=(6, 0))
        ttk.Button(footer, text="Close", style="Primary.TButton", command=dlg.destroy).pack(side=tk.RIGHT)

    def show_supported_sites_dialog(self):
        """Dialog to browse & search all 1,744+ websites supported by yt-dlp."""
        dlg = tk.Toplevel(self.root)
        dlg.title(f"Supported Websites & Apps Explorer — {APP_NAME}")
        dlg.geometry("760x540")
        dlg.minsize(640, 420)
        dlg.configure(bg=THEME["bg_app"])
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
            text="Tip for Twitter/X, Bilibili & Member Videos: Open Settings -> Auth & Network to select Browser or cookies.txt authentication.",
            font=("Segoe UI", 8),
            foreground=THEME["fg_muted"],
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
        ttk.Entry(search_row, textvariable=search_var).pack(side=tk.LEFT, fill=tk.X, expand=True)

        body = ttk.Frame(dlg, padding=(12, 4))
        body.pack(fill=tk.BOTH, expand=True)

        site_text = scrolledtext.ScrolledText(
            body,
            font=("Consolas", 9),
            bg=THEME["console_bg"],
            fg=THEME["console_fg"]
        )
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
                all_extractors = [ln.strip() for ln in res.stdout.splitlines() if ln.strip()]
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
        ttk.Button(footer, text="Close", style="Primary.TButton", command=dlg.destroy).pack(side=tk.RIGHT)

    def open_config_editor(self):
        """Open an in-app modal editor to view/edit/reset yt-dlp.conf."""
        editor = tk.Toplevel(self.root)
        editor.title("Manage Custom Configuration (yt-dlp.conf)")
        editor.geometry("740x520")
        editor.minsize(600, 400)
        editor.configure(bg=THEME["bg_app"])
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
            foreground=THEME["fg_muted"],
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

        ttk.Button(btn_bar, text="Save & Close", style="Primary.TButton", command=save_conf).pack(side=tk.RIGHT, padx=(5, 0))
        ttk.Button(btn_bar, text="Cancel", command=editor.destroy).pack(side=tk.RIGHT)
        ttk.Button(btn_bar, text="Reset to Default", command=reset_conf).pack(side=tk.LEFT)
        ttk.Button(btn_bar, text="Open in External Editor", command=open_external).pack(side=tk.LEFT, padx=(6, 0))

    def show_changelog_dialog(self):
        """Display the project & portable build changelog in a dialog."""
        dlg = tk.Toplevel(self.root)
        dlg.title(f"Changelog & Version Info — {APP_NAME} v{APP_VERSION}")
        dlg.geometry("760x540")
        dlg.configure(bg=THEME["bg_app"])
        dlg.transient(self.root)

        header = ttk.Frame(dlg, style="Header.TFrame", padding=(12, 8))
        header.pack(fill=tk.X)
        if self.header_logo_photo is not None:
            ttk.Label(header, image=self.header_logo_photo, style="HeaderTitle.TLabel").pack(side=tk.LEFT, padx=(0, 10))
        h_text = ttk.Frame(header, style="Header.TFrame")
        h_text.pack(side=tk.LEFT, fill=tk.X, expand=True)
        ttk.Label(
            h_text,
            text=f"{APP_NAME} v{APP_VERSION} (Release Date: {APP_RELEASE_DATE})",
            style="HeaderTitle.TLabel",
            font=("Segoe UI", 11, "bold")
        ).pack(anchor="w")
        ttk.Label(
            h_text,
            text="Portable Windows Edition • Priority Target: Windows 10 & Windows 11 (64-bit)",
            style="HeaderSub.TLabel",
            font=("Segoe UI", 9)
        ).pack(anchor="w", pady=(2, 0))

        body = ttk.Frame(dlg, padding=(12, 8))
        body.pack(fill=tk.BOTH, expand=True)

        changelog_view = scrolledtext.ScrolledText(
            body,
            font=("Consolas", 9),
            wrap=tk.WORD,
            bg=THEME["console_bg"],
            fg=THEME["console_fg"]
        )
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
        ttk.Button(footer, text="Close", style="Primary.TButton", command=dlg.destroy).pack(side=tk.RIGHT)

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
        dlg.configure(bg=THEME["bg_app"])
        dlg.transient(self.root)

        header = ttk.Frame(dlg, style="Header.TFrame", padding=(12, 8))
        header.pack(fill=tk.X)
        if self.header_logo_photo is not None:
            ttk.Label(header, image=self.header_logo_photo, style="HeaderTitle.TLabel").pack(side=tk.LEFT, padx=(0, 10))
        h_text = ttk.Frame(header, style="Header.TFrame")
        h_text.pack(side=tk.LEFT, fill=tk.X, expand=True)
        ttk.Label(
            h_text,
            text="How to Use Video Downloader GUI — Quick Start & Recipes",
            style="HeaderTitle.TLabel",
            font=("Segoe UI", 11, "bold")
        ).pack(anchor="w")
        sub_lbl = ttk.Label(
            h_text,
            text="Press F1 anytime for Tutorial, Ctrl+, for Settings, or open HOW_TO_USE.txt in Notepad.",
            style="HeaderSub.TLabel",
            font=("Segoe UI", 9),
            justify=tk.LEFT
        )
        sub_lbl.pack(anchor="w", fill=tk.X, pady=(2, 0))
        h_text.bind(
            "<Configure>",
            lambda e: sub_lbl.config(wraplength=max(260, e.width - 10))
        )

        body = ttk.Frame(dlg, padding=(12, 8))
        body.pack(fill=tk.BOTH, expand=True)

        tutorial_view = scrolledtext.ScrolledText(
            body,
            font=("Consolas", 9),
            wrap=tk.WORD,
            bg=THEME["console_bg"],
            fg=THEME["console_fg"]
        )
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
            style="Accent.TButton",
            command=lambda: self.open_tutorial_file(parent=dlg)
        ).pack(side=tk.LEFT)
        ttk.Button(footer, text="Close", style="Primary.TButton", command=dlg.destroy).pack(side=tk.RIGHT)

    def on_close(self):
        if self.is_running:
            if not messagebox.askyesno(
                "Task in Progress",
                "A download or update process is still running.\nDo you want to terminate it and exit?"
            ):
                return
            self.cancel_task()
        self.save_settings()
        self.root.destroy()


if __name__ == "__main__":
    setup_windows_environment()
    root = tk.Tk()
    app = DownloaderApp(root)
    root.mainloop()
