# Snap Score Macro v7

Automatically sends snaps in Snapchat Web by clicking through the real interface. No APIs, no login tricks — it just controls your mouse in your already logged-in browser.
![Snap Score Macro UI](screenshot.png)

## Requirements

- Windows 10 / 11
- Linux is supported
- Python 3.10+
- Snapchat Web open and logged in
- Display scaling at 100%

## Install

    pip install pyautogui keyboard

## How to use

1. Go to Snapchat Web and log in.
2. Open `snapscore_macro.py` and run it.
3. Click "Set" next to Shutter and move your mouse to the shutter icon, wait 3 seconds.
4. Click "Set" next to Send To and move your mouse to the Send To button, wait 3 seconds.
5. Click "Set" next to Select All and move your mouse to Select All, wait 3 seconds.
6. Click "Set" next to Final Send and move your mouse to the Send button, wait 3 seconds.
7. Click "+ Add Shortcut" and hover over a shortcut in the Send To panel. Repeat for more shortcuts.
8. Optionally click "+ Add Extra Point" and hover over extra people if Select All misses them.
9. Set Duration (minutes), Click delay, and Cycle delay.
10. Click Start or press F9.
11. Press F8 to stop at any time.

## What it does

One cycle: shutter → Send To → shortcut → Select All → extra points → final Send → wait → next shortcut. It rotates through all your shortcuts and runs for the duration you set.

## Hotkeys

- F9: start
- F8: stop immediately
- Move mouse to top-left corner: failsafe abort

## Config

`snap_config.json` is saved next to the script. Delete it to reset your coordinates.

## License

MIT — see LICENSE.
