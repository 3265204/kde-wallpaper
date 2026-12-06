#!/usr/bin/env python3
"""Install the matching Arch package from CaptSilver's official release."""
import argparse
from hashlib import sha256
from pathlib import Path
import platform
import shutil
import subprocess
import tempfile
import urllib.request

# v1.5 is the release verified against the current Plasma installation.
NAME = "wallpaper-engine-kde-plugin"
VERSION = "1.5-1"
ASSET = f"{NAME}-{VERSION}-x86_64.pkg.tar.zst"
URL = f"https://github.com/CaptSilver/wallpaper-engine-kde-plugin/releases/download/v1.5/{ASSET}"
DIGEST = "4fb90fa3cbff3cbf522002d01811573c5dfd2c9edd14e87718cf9846a134a7cd"
PLUGIN = Path("/usr/share/plasma/wallpapers/com.github.captsilver.wallpaperEngineKde/contents/ui/Common.qml")


def fetch_package(directory):
    if platform.machine() != "x86_64":
        raise RuntimeError("此预编译插件仅适用于 x86_64")
    path = directory / ASSET
    request = urllib.request.Request(URL, headers={"User-Agent": "kde-wallpaper-restore"})
    with urllib.request.urlopen(request, timeout=90) as response, path.open("wb") as file:
        shutil.copyfileobj(response, file)
    verify_package(path)
    return path


def verify_package(path):
    with path.open("rb") as file:
        digest = sha256(file.read()).hexdigest()
    if digest != DIGEST:
        raise RuntimeError("上游安装包 SHA-256 校验失败")
    info = subprocess.check_output(["pacman", "-Qp", str(path)], text=True).strip()
    if info != f"{NAME} {VERSION}":
        raise RuntimeError("安装包名称或版本与清单不符")


def main(apply=False, verify=False, package=None):
    if not apply and not verify:
        print(f"计划安装: {URL}")
        return
    if apply and PLUGIN.is_file():
        print("Wallpaper Engine 插件已安装，保留现有版本")
        return
    with tempfile.TemporaryDirectory(prefix="kde-wallpaper-package-") as directory:
        if package:
            path = package.expanduser().resolve()
            verify_package(path)
        else:
            path = fetch_package(Path(directory))
        print(f"上游安装包 SHA-256 / 包名 / 版本检查通过: {NAME} {VERSION}")
        if apply:
            subprocess.run(["sudo", "pacman", "-U", "--needed", str(path)], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--apply", action="store_true", help="下载、验证并安装")
    group.add_argument("--verify", action="store_true", help="只下载并验证安装包")
    parser.add_argument("--package", type=Path, help="使用已保存的同版本官方安装包")
    args = parser.parse_args()
    main(args.apply, args.verify, args.package)
