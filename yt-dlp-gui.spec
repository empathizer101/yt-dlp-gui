# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['yt-dlp-gui.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('yt-dlp.exe', '.'),
        ('CHANGELOG.md', '.'),
        ('HOW_TO_USE.txt', '.'),
        ('assets/yt-dlp-gui-logo.ico', 'assets'),
        ('assets/yt-dlp-gui-logo.png', 'assets'),
        ('assets/yt-dlp-gui-logo-header.png', 'assets'),
        ('ffmpeg/ffmpeg.exe', 'ffmpeg'),
        ('ffmpeg/ffprobe.exe', 'ffmpeg'),
        ('ffmpeg/qjs.exe', 'ffmpeg'),
    ],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['PIL', 'numpy', 'torch', 'scipy', 'matplotlib', 'pandas'],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='yt-dlp-gui',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    version='version_info.txt',
    icon='assets/yt-dlp-gui-logo.ico',
)
