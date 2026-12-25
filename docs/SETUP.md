# Development setup

No virtual machine is needed. Development runs on the CachyOS laptop or the Windows PC, with the phone and the G2 plugged in for testing.

| Tool | For |
| --- | --- |
| **Android Studio** | Installs the SDK and NDK, runs the emulator, debugger, Layout Inspector and profiler |
| **Claude Code** | Writes the code, from a terminal in the repo |
| **adb** | Puts builds on the phone and G2, and captures the look. Comes with Android Studio's platform-tools |
| **Python 3.9+ and Pillow** | `tools/keypad/capture.py` |
| **Android emulator** | Quick checks at sizes you don't own. Not for judging feel, haptics or controller timing |
| **GitHub Actions** | Runs the tests and builds an APK on every pull request |

One computer is enough. If in doubt use the laptop: every command in these docs is written for Linux. On Windows use `gradlew.bat`.

## Install

1. **Android Studio.** In SDK Manager install: SDK Platform 37, Build-Tools, Platform-Tools, Emulator, and under SDK Tools with "Show Package
   Details" ticked, NDK `28.0.13004108`.
2. **JDK 17**, to match what CI uses. CachyOS: `sudo pacman -S jdk17-openjdk`.
3. **Python with Pillow.** CachyOS: `sudo pacman -S python-pillow`. Windows: install Python, then `pip install pillow`.
4. Clone the repo, open it once in Android Studio and let it sync.
5. Check it works: `./gradlew testRunTestsUnitTest`, then `./gradlew assembleDebugNoMinify`.

## Phone and G2

1. Settings → About → tap Build number seven times. Then Developer options → USB debugging.
2. Plug in, accept the prompt, and check `adb devices` lists it.
3. With both plugged in, add `-s <serial>` to `adb`, or `--serial <serial>` to `capture.py`.

Debugging over Wi-Fi also works, and keeps the G2's USB port free.

## Emulators worth having

| Name | Setup | Checks |
| --- | --- | --- |
| G2 | 5.5", 1920 × 1080, landscape, Android 15 | Split and small panel sizes |
| Phone | 1080 × 2400, newest Android | The Gboard look |
| Old | Android 11 | Colours without Material You |

`adb shell input gamepad keyevent BUTTON_A` sends a controller button to an emulator. Sticks and triggers need the real G2, or the replay tests.

## Capturing Gboard

```sh
python tools/keypad/capture.py tour                  # guided, about ten minutes per device
python tools/keypad/capture.py video key-popup       # one per row in BEHAVIOUR.md
python tools/keypad/capture.py haptics               # guided: records every vibration (Android 15 and 16)
python tools/keypad/capture.py jank typing
python tools/keypad/capture.py compare <gboard>.json <keypad>.json
```

Run it once with Gboard selected and again with KeyPad. Results go in `/reference/`, which git ignores.
