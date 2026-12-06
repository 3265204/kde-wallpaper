# KDE Wallpaper

KDE Plasma 6 的壁纸联动工具。使用 Wallpaper Engine 插件的 Workshop 壁纸与播放列表，并通过 Matugen 生成 Material You 配色。

## 组成

| 脚本 | 功能 |
| --- | --- |
| `monet-wallpaper` | 提取当前壁纸的配色，缓存后应用到 KDE。可预缓存 Steam Workshop 壁纸的方案 |
| `wallpaper-workshop-sync` | 同步已完整下载的 Workshop 壁纸到指定播放列表 |
| `wallpaper-display-guard` | 熄屏期间暂停壁纸，唤醒后恢复轮播及延迟配色 |
| `wallpaper-health-guard` | 记录轮播变化，联动配色并检测 plasmashell 卡死，重启前二次探测及冷却 |

## 环境

本机已使用 Arch Linux、Plasma 6.8.3、Python 3.14、Wallpaper Engine 插件 1.5-1 及 Matugen 4.2.0。脚本依赖 `qdbus6`、`ffmpeg`、`ffprobe`、`kscreen-doctor`、`kreadconfig6`、`kwriteconfig6`、`plasma-apply-colorscheme` 与用户级 systemd。

- [Wallpaper Engine for KDE（CaptSilver）](https://github.com/CaptSilver/wallpaper-engine-kde-plugin) · 插件需要支持 D-Bus 的 CurrentWorkshopId、CurrentPlaylistId、Pause、Resume 与 Next。
- [Matugen](https://github.com/InioX/matugen) · 安装在 PATH 或 ~/.local/bin 中。
- Linux Steam 及合法安装/下载的 Wallpaper Engine Workshop 内容。

## 安装

在 Arch Linux 启用 multilib、升级系统后安装官方依赖。

```sh
sudo pacman -S --needed - < packages-arch.txt
```

对于 x86_64 Arch，可直接安装 [CaptSilver 官方 v1.5 发布包](https://github.com/CaptSilver/wallpaper-engine-kde-plugin/releases/tag/v1.5)，安装程序会校验 SHA-256、包名与版本。已有插件会保留。

```sh
python install_plugin.py --verify  # 仅下载并校验
python install_plugin.py --apply   # 安装
```

也可用 `--package /path/to/file.pkg.tar.zst` 指定已保存的同一官方包。若系统 ABI 和固定版本不再兼容，请按照 [插件上游说明](https://github.com/CaptSilver/wallpaper-engine-kde-plugin) 安装适用于新系统的版本。启用 Plasma 壁纸后可使用 `python doctor.py` 检查命令和插件，Plasma 会话内使用 `python doctor.py --session` 同时校验 D-Bus 接口。

```sh
python install.py           # 预览
python install.py --apply   # 复制文件并保留已有配置
```

在插件中建好希望自动同步的播放列表，再配置其 ID。

```sh
~/.local/bin/wallpaper-workshop-sync --list-playlists
~/.local/bin/wallpaper-workshop-sync --set-playlist ID
```

设置保存在 `~/.config/kde-wallpaper/workshop-sync.json`。尚未配置时同步服务安全退出。另一份设置 `~/.config/monet-wallpaper/settings.json` 默认使用 BreezeDark 方案，亦可使用已安装的 WhiteSurDark 等色彩方案。

检查依赖并一键启用四项主要触发器。

```sh
python install.py --apply --enable
```

也可以通过 [arch-dotfiles](https://github.com/3265204/arch-dotfiles) 的 `bootstrap.py --apply --full` 安装依赖，并在首次登录时自动启用壁纸服务。

两个 path 单元监听默认 Steam 库 ~/.local/share/Steam。使用其他库时可启用相应的 `monet-wallpaper.timer`、`wallpaper-workshop-sync.timer` 或调整 path 单元。健康守护检测到连续两次主线程无响应时可能重启 plasmashell，含五分钟冷却。

WhiteSur-Monet 标题栏为可选功能，使用已安装的 Aurorae 主题与既有 titlebar.svg、titlebar.rc 模板。此仓库不包含第三方主题文件、壁纸素材、个人播放列表及运行缓存。

## 验证与维护

```sh
systemctl --user status wallpaper-display-guard.service wallpaper-health-guard.timer
journalctl --user -u monet-wallpaper.service -u wallpaper-workshop-sync.service -u wallpaper-health-guard.service
systemctl --user stop wallpaper-display-guard.service wallpaper-health-guard.timer monet-wallpaper.path wallpaper-workshop-sync.path
```

四个脚本从本机已经使用的版本整理而来。独立项目增加了可配置播放列表、标准 KDE 配色方案查找和安装备份机制。已验证四个 Python 脚本语法、九个 systemd 单元、隔离目录安装与备份、指定播放列表同步，以及真实 FFmpeg + Matugen 对测试图片的取色、缓存和 BreezeDark 方案渲染。独立安装及触发器组合还需要在干净的 Plasma 会话做完整验证。

## 自检

```sh
python -m unittest discover -s tests -v
python doctor.py --session
```
