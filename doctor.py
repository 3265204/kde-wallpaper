#!/usr/bin/env python3
"""Check KDE Wallpaper dependencies without modifying the desktop."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess

COMMANDS = (
    "python3", "qdbus6", "ffmpeg", "ffprobe", "kscreen-doctor",
    "kreadconfig6", "kwriteconfig6", "plasma-apply-colorscheme", "systemctl",
)
DBUS_METHODS = ("CurrentWorkshopId", "CurrentPlaylistId", "Pause", "Resume", "Next")
PLUGIN_PATH = Path("plasma/wallpapers/com.github.captsilver.wallpaperEngineKde/contents/ui/Common.qml")


def check(session=False):
    missing = []
    for command in COMMANDS:
        if not shutil.which(command):
            missing.append(command)
    if not shutil.which("matugen") and not os.access(Path.home() / ".local/bin/matugen", os.X_OK):
        missing.append("matugen")
    data_home = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share")
    data_dirs = [Path(p) for p in os.environ.get("XDG_DATA_DIRS", "/usr/local/share:/usr/share").split(":") if p]
    if not any((directory / PLUGIN_PATH).is_file() for directory in [data_home, *data_dirs]):
        missing.append("CaptSilver Wallpaper Engine for KDE")

    if session and "qdbus6" not in missing:
        try:
            result = subprocess.run(
                ["qdbus6", "com.github.captsilver.WallpaperEngine", "/WallpaperEngine"],
                capture_output=True, text=True, check=True, timeout=8,
            ).stdout
            missing.extend(f"Wallpaper Engine D-Bus: {method}" for method in DBUS_METHODS if f".{method}(" not in result)
        except (OSError, subprocess.SubprocessError):
            missing.append("正在运行的 Wallpaper Engine Plasma 壁纸会话")

    for item in missing:
        print(f"缺少: {item}")
    if not missing:
        print("依赖检查通过" + ("，D-Bus 接口正常" if session else ""))
    return not missing


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--session", action="store_true", help="同时检查当前 KDE 会话的 Wallpaper Engine D-Bus 接口")
    args = parser.parse_args()
    raise SystemExit(0 if check(args.session) else 1)
