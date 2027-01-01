# Sony Hi-Res Audio Player 补丁

Sony Hi-Res Audio Player 1.2.7 枚举设备时要读取 USB VID/PID，播放 DSF 时还要打开 USB AudioControl 接口。旧版 macOS 上，播放器能从 Core Audio 设备查到对应的 USB 设备和接口。到了 macOS 27，Core Audio 仍能识别 TA-ZH1ES，但播放器沿用原来的查找方式，两处匹配都失败了。因此设备列表里看不到 TA-ZH1ES，单独修复设备识别后播放 DSF 仍会报“不可播放的文件”。

补丁从 Core Audio 的设备 UID 识别 TA-ZH1ES，再用 UID 里的 location ID 匹配 AudioControl 接口。

测试环境： macOS 27.0.1 、Sony Hi-Res Audio Player 1.2.7

将 [Sony Hi-Res Audio Player 1.2.7](https://www.sony.com/electronics/support/software/00282554) 装到“应用程序”。需要 Python 3 和 Apple Command Line Tools，Apple 芯片的 Mac 还需要 Rosetta。

在仓库目录运行

```sh
python3 patch.py
open "Hi-Res Audio Player ZH1ES.app"
```
