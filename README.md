# Sony Hi-Res Audio Player · TA-ZH1ES

升级 macOS 27 后，系统能看到 TA-ZH1ES，Sony Hi-Res Audio Player 1.2.7 的设备列表却是空的。把设备找回来以后，播 DSF 又提示“不可播放的文件”。

这两个地方都用到了旧的 USB 查找方式。补丁在原来的查找失败时，通过 Core Audio 的设备 UID 和 USB 端口位置找到耳放及其 AudioControl 接口。解码和播放仍由 Sony 的播放器负责。

## 用法

先装好 [Sony Hi-Res Audio Player 1.2.7](https://www.sony.com/electronics/support/software/00282554)，放在“应用程序”里。需要 Python 3 和 Apple Command Line Tools。Apple Silicon 上还需要 Rosetta。

下载这个仓库，进到解压后的目录运行以下命令。

```sh
python3 patch.py
open "Hi-Res Audio Player ZH1ES.app"
```

在新播放器的首选项里选 **TA-ZH1ES** 和 **DSD Native**。耳放切到 **PC (USB-B)**，退出其他独占耳放的播放器。

脚本会检查原版签名和文件版本，在当前目录生成一份独立的播放器。原版不动，已有同名副本也不会覆盖。想撤销就删掉生成的副本。

副本使用本机临时签名，保留 x86_64 架构，不带 Sony 的开发者签名和原版 Hardened Runtime。仓库不包含 Sony 程序或固件。

如果播放器装在别处，可以先检查版本。

```sh
python3 patch.py --source "/path/to/Hi-Res Audio Player.app" --check
```

去掉 `--check` 就会生成副本。只测试过 macOS 27.0.1、Sony 1.2.7 和 TA-ZH1ES 这组搭配。
