# Snap Score Macro v9.4

Automatically sends snaps in Snapchat Web by clicking through the real interface. No APIs, no login tricks — it just controls your mouse in your already logged-in browser.

![Snap Score Macro UI](screenshot.png)

## Requirements

- Windows 10 / 11 or Linux (macOS is not supported)
- Python 3.10+
- Snapchat Web open and logged in
- Display scaling at 100%

## Install

### Windows (easiest)

1. Download the ZIP (green **Code** button → **Download ZIP**) and extract it.
2. Double-click `install.bat` — installs dependencies automatically.
3. Double-click `start.bat` to launch.

### Windows (manual)

    pip install pyautogui keyboard

    python snapscore_macro.py

### Linux

Install system packages first, then the Python deps.

**Debian / Ubuntu (apt)**

    sudo apt update
    sudo apt install python3 python3-pip python3-tk python3-dev scrot
    pip3 install pyautogui keyboard

**Fedora (dnf)**

    sudo dnf install python3 python3-pip python3-tkinter python3-devel scrot
    pip3 install pyautogui keyboard

**Arch (pacman)**

    sudo pacman -S python python-pip tk scrot
    pip3 install pyautogui keyboard

**Gentoo (emerge)**

    sudo emerge dev-lang/python dev-python/pip dev-tk/tk media-gfx/scrot
    pip3 install pyautogui keyboard

Then run:

    python3 snapscore_macro.py

> On Wayland, `pyautogui` may not work correctly. Use an X11 session.

## How to use

1. Go to Snapchat Web and log in.
2. Open `snapscore_macro.py` and run it (or use `start.bat` on Windows).
3. Under **Positions**, click **Set** next to **Camera** and hover over the camera button. Wait 3 seconds.
4. Click **Set** next to **Send To** and hover over the Send To button. Wait 3 seconds.
5. Click **Set** next to **Shortcut** and hover over your shortcut/group. Wait 3 seconds.
6. Click **Set** next to **Select All** and hover over Select All. Wait 3 seconds.
7. Click **Set** next to **Final Send** and hover over the Send button. Wait 3 seconds.
8. Optional: under **Extra recipients**, click **+ Add** and hover over extra people if Select All misses them.
9. Optional: under **Templates**, click **Capture templates** to save button images. Then tick **Use image detection** — the tool will find buttons by image instead of coordinates, which works in any Snapchat language.
10. Click **Settings** to set Duration, Click delay, Cycle delay, Safe mode and Fast mode.
11. Click **START** or press **F9**.
12. Press **F8** to stop at any time.

> **Safe mode is highly recommended for lower end devices.** It adds extra pauses and longer delays so Snapchat Web has time to process every click.

## What it does

One cycle: camera → Send To → shortcut → Select All → extra recipients → final Send → pre-load next camera → wait → next cycle starts directly at Send To.

It runs for the duration you set in Settings.

## Hotkeys

- F9: start
- F8: stop immediately (the app stays open)
- Move mouse to top-left corner: failsafe abort

## Templates

The `templates/` folder holds button screenshots used by image detection. The **Capture templates** button creates them automatically. Template detection works regardless of Snapchat's UI language, but screenshots must be recaptured if you change display scaling or browser zoom.

## Config

`snap_config.json` is saved next to the script. Delete it to reset your coordinates.

## Bugs

If there are any bugs, please report them in the **Issues** tab of this repository.

## License

MIT — see LICENSE.
