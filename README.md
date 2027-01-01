# Sony Hi-Res Audio Player 补丁

macOS 27 下，Core Audio 能正常识别 TA-ZH1ES，但 Sony 播放器枚举设备时读不到 USB VID/PID，设备列表就空了。补上 VID/PID 后，播 DSF 还是报“不可播放的文件”，这次是播放器没找到 USB AudioControl 接口。

补丁从 Core Audio 的设备 UID 识别 TA-ZH1ES，再用 UID 里的 location ID 匹配 AudioControl 接口。

仅在 macOS 27.0.1 和播放器 1.2.7 上测试过。

将 [Sony Hi-Res Audio Player 1.2.7](https://www.sony.com/electronics/support/software/00282554) 装到“应用程序”。需要 Python 3 和 Apple Command Line Tools，Apple 芯片的 Mac 还需要 Rosetta。

在仓库目录运行

```sh
python3 patch.py
open "Hi-Res Audio Player ZH1ES.app"
```

耳放切到 **PC (USB-B)**，播放器首选项里选 **TA-ZH1ES** 和 **DSD Native**。

脚本只修改副本，原版不变。副本仅保留 x86_64 架构，使用本机临时签名，未启用 Hardened Runtime。
