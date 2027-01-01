# Sony Hi-Res Audio Player patch for TA-ZH1ES

Starting with [macOS Tahoe 26](https://developer.apple.com/documentation/technotes/tn3190-usb-audio-device-design-considerations), Apple stopped publishing `IOAudioEngine` entries for USB audio devices in the I/O Registry. Sony's player uses those entries to read the USB VID/PID and locate the AudioControl interface. Without them, the TA-ZH1ES disappears from the device list and DSF playback fails even if device detection is fixed.

The patch identifies the TA-ZH1ES by its Core Audio UID and uses the embedded location ID to find the USB AudioControl interface.

Tested on macOS 27.0.1 with Sony Hi-Res Audio Player 1.2.7.

## Usage

Install [Sony Hi-Res Audio Player 1.2.7](https://www.sony.com/electronics/support/software/00282554) in `/Applications`. You'll need Python 3, Apple's Command Line Tools and, on Apple silicon, Rosetta.

Run these commands from the repository directory:

```sh
python3 patch.py
open "Hi-Res Audio Player ZH1ES.app"
```
