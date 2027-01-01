#!/usr/bin/env python3
"""Make an independent TA-ZH1ES-compatible copy of Sony's 1.2.7 Mac player."""

import argparse
import hashlib
import os
from pathlib import Path
import plistlib
import struct
import subprocess
import sys
import tempfile

ORIGINAL = Path("/Applications/Hi-Res Audio Player.app")
APP = "Hi-Res Audio Player ZH1ES.app"
EXE = "Contents/MacOS/Hi-Res Audio Player"
TOOLKIT = "Contents/Frameworks/AudioToolkit.framework/Versions/A/AudioToolkit"
LIB = "@executable_path/../Frameworks/ZH.dylib"
EXPECTED = {
    EXE: "70eb640e676c45dc0beffc08b57939ae8f927bf5f1bb071630153ae299b03658",
    TOOLKIT: "4450fd5f8d7518380b5d4a2c41277891f31d6fc86246e46515146aa70322170c",
}
SONY = ('identifier "jp.co.sony.Hi-Res Audio Player" and anchor apple generic '
        'and certificate leaf[subject.OU] = "VH49J2FYHE"')


def run(*args):
    subprocess.run([str(x) for x in args], check=True)


def check(source):
    info = plistlib.loads((source / "Contents/Info.plist").read_bytes())
    if info.get("CFBundleShortVersionString") != "1.2.7":
        raise ValueError("Expected Sony Hi-Res Audio Player 1.2.7.")
    run("/usr/bin/codesign", "--verify", "--strict", "--deep", "-R=" + SONY, source)
    for filename, digest in EXPECTED.items():
        if hashlib.sha256((source / filename).read_bytes()).hexdigest() != digest:
            raise ValueError("Unsupported Sony build: " + filename)


def link_compatibility_library(executable):
    # Add one LC_LOAD_DYLIB to the existing padding of the verified x86_64 slice.
    data = bytearray(executable.read_bytes())
    magic, cpu, _, kind, ncmds, size = struct.unpack_from("<6I", data)
    if (magic, cpu, kind) != (0xfeedfacf, 0x01000007, 2):
        raise ValueError("Expected an x86_64 Mach-O executable.")
    cursor = 32
    first = None
    for _ in range(ncmds):
        cmd, length = struct.unpack_from("<II", data, cursor)
        if length < 8 or cursor + length > 32 + size:
            raise ValueError("Invalid load command.")
        if cmd == 0x19 and data[cursor + 8:cursor + 24].rstrip(b"\0") == b"__TEXT":
            # offset field in the first section_64 of the text segment
            first, = struct.unpack_from("<I", data, cursor + 72 + 48)
        cursor += length
    payload = LIB.encode() + b"\0"
    length = (24 + len(payload) + 7) & ~7
    if (first is None or cursor != 32 + size or cursor + length > first
            or any(data[cursor:cursor + length]) or payload in data):
        raise ValueError("Unexpected Mach-O layout.")
    header = struct.pack("<6I", 0xc, length, 24, 0, 0, 0)
    data[cursor:cursor + length] = (header + payload).ljust(length, b"\0")
    struct.pack_into("<II", data, 16, ncmds + 1, size + length)
    executable.write_bytes(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=ORIGINAL)
    parser.add_argument("--output", type=Path, default=Path.cwd() / APP)
    parser.add_argument("--check", action="store_true", help="Only check the original application")
    args = parser.parse_args()
    source = args.source.expanduser().resolve(strict=True)
    check(source)
    if args.check:
        print("Supported Sony 1.2.7 build.")
        return
    dest = args.output.expanduser().absolute()
    if dest.suffix != ".app" or os.path.lexists(dest):
        raise ValueError("Choose a new .app path. Existing apps are never overwritten.")
    if source in dest.resolve().parents:
        raise ValueError("The output cannot be inside the original app.")
    with tempfile.TemporaryDirectory(prefix="zh1es-") as work:
        app = Path(work) / APP
        run("/usr/bin/ditto", "--norsrc", "--noextattr", source, app)
        check(app)
        thin = Path(work) / "player-x86_64"
        run("/usr/bin/lipo", app / EXE, "-thin", "x86_64", "-output", thin)
        link_compatibility_library(thin)
        thin.replace(app / EXE)
        run("/usr/bin/clang", "-arch", "x86_64", "-dynamiclib", Path(__file__).with_name("ZH.m"),
            "-framework", "Foundation", "-framework", "IOKit", "-framework", "CoreAudio",
            "-install_name", LIB, "-o", app / "Contents/Frameworks/ZH.dylib")
        run("/usr/bin/plutil", "-replace", "CFBundleIdentifier", "-string",
            "local.zh1es.HiResPlayer", app / "Contents/Info.plist")
        run("/usr/bin/codesign", "--force", "--deep", "--sign", "-", "--options", "0", app)
        run("/usr/bin/codesign", "--verify", "--deep", "--strict", app)
        # Stage beside the destination so the move is atomic on the destination volume.
        with tempfile.TemporaryDirectory(dir=dest.parent, prefix=".zh1es-") as target:
            staged = Path(target) / APP
            run("/usr/bin/ditto", "--noextattr", app, staged)
            run("/usr/bin/codesign", "--verify", "--deep", staged)
            if os.path.lexists(dest):
                raise FileExistsError(dest)
            staged.rename(dest)
    print("Created", dest)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        sys.exit(str(exc))
