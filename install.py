#!/usr/bin/env python3
"""Install KDE wallpaper files into a user home, with backups."""
import argparse
from datetime import datetime
import filecmp
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent


def installation_files():
    for directory, destination in (
        ("bin", ".local/bin"),
        ("systemd", ".config/systemd/user"),
        ("config", ".config"),
    ):
        for source in sorted((ROOT / directory).rglob("*")):
            if source.is_file():
                yield source, Path(destination) / source.relative_to(ROOT / directory), directory == "config"


def install(home, apply=False):
    backup = None
    for source, relative, preserve in installation_files():
        destination = home / relative
        exists = destination.exists() or destination.is_symlink()
        if exists and preserve:
            print(f"保留配置  {relative}")
            continue
        if destination.is_symlink() or destination.is_dir():
            raise RuntimeError(f"拒绝覆盖非普通文件: {destination}")
        if exists and filecmp.cmp(source, destination, shallow=False):
            print(f"已一致    {relative}")
            continue
        print(f"{'更新' if exists else '安装'}      {relative}")
        if not apply:
            continue
        if exists:
            if backup is None:
                backup_root = home / ".local/state/kde-wallpaper/backups"
                backup_root.mkdir(parents=True, exist_ok=True)
                backup = Path(tempfile.mkdtemp(prefix=datetime.now().strftime("%Y%m%d-%H%M%S-"), dir=backup_root))
            saved = backup / relative
            saved.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(destination, saved)
        destination.parent.mkdir(parents=True, exist_ok=True)
        fd, name = tempfile.mkstemp(prefix=".kde-wallpaper-", dir=destination.parent)
        os.close(fd)
        temporary = Path(name)
        try:
            shutil.copy2(source, temporary)
            os.replace(temporary, destination)
        finally:
            temporary.unlink(missing_ok=True)
    if backup:
        print(f"原文件备份: {backup}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--home", type=Path, default=Path.home(), help="目标用户目录")
    parser.add_argument("--apply", action="store_true", help="实际写入文件（默认仅预览）")
    parser.add_argument("--enable", action="store_true", help="安装后检查当前 KDE 会话并启用四项触发器")
    args = parser.parse_args()
    home = args.home.expanduser().resolve()
    if args.enable and (not args.apply or home != Path.home().resolve()):
        parser.error("--enable 需要 --apply，且只能用于当前登录用户")
    install(home, args.apply)
    if args.enable:
        subprocess.run([sys.executable, str(ROOT / "doctor.py"), "--session"], check=True)
        subprocess.run(["systemctl", "--user", "daemon-reload"], check=True)
        subprocess.run(
            ["systemctl", "--user", "enable", "--now", "wallpaper-display-guard.service",
             "monet-wallpaper.path", "wallpaper-workshop-sync.path", "wallpaper-health-guard.timer"],
            check=True,
        )
