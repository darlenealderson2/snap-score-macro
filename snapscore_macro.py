"""Snap Score Macro — UI automation for Snapchat Web."""

import json
import os
import random
import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox

import keyboard
import pyautogui

VERSION = "7.2"
CONFIG_PATH = "snap_config.json"
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.10

DEFAULTS = {
    "shutter_xy": None,
    "send_to_xy": None,
    "select_all_xy": None,
    "send_xy": None,
    "extra_xy": [],
    "shortcuts": [],
    "duration_min": 30,
    "click_delay": 0.45,
    "cycle_delay": 2.0,
    "safe_mode": False,
}


def load_cfg():
    if os.path.exists(CONFIG_PATH):
        with open(CONFIG_PATH) as f:
            cfg = json.load(f)
        for k, v in DEFAULTS.items():
            cfg.setdefault(k, v)
        return cfg
    return dict(DEFAULTS)


def save_cfg(cfg):
    with open(CONFIG_PATH, "w") as f:
        json.dump(cfg, f, indent=2)


def slow_click(xy, base_delay, stop_check=None, safe=False):
    """Click a coordinate. In safe mode: longer move, extra settle, abort on stop."""
    if stop_check and stop_check():
        return False
    x = xy[0] + random.randint(-2, 2)
    y = xy[1] + random.randint(-2, 2)
    dur = random.uniform(0.55, 0.85) if safe else random.uniform(0.35, 0.55)
    pyautogui.moveTo(x, y, duration=dur)
    if stop_check and stop_check():
        return False
    if safe:
        time.sleep(0.15)
    pyautogui.click()
    settle = (0.25 if safe else 0.0)
    time.sleep(base_delay + settle + random.uniform(0.0, 0.12))
    if safe and stop_check and stop_check():
        return False
    return True


def send_one_cycle(cfg, shortcut_xy, stop_check):
    safe = bool(cfg.get("safe_mode"))
    cd = cfg["click_delay"] * (1.6 if safe else 1.0)

    # 1. shutter
    if not slow_click(cfg["shutter_xy"], cd, stop_check, safe):
        return False
    # 2. Send To — in safe mode wait longer before tapping shortcut
    if not slow_click(cfg["send_to_xy"], cd, stop_check, safe):
        return False
    if safe:
        time.sleep(0.50)
    # 3. shortcut
    if not slow_click(shortcut_xy, cd, stop_check, safe):
        return False
    if safe:
        time.sleep(0.40)
    # 4. Select All
    if not slow_click(cfg["select_all_xy"], cd, stop_check, safe):
        return False
    if safe:
        time.sleep(0.30)
    # 5. extra recipients
    for ex in cfg.get("extra_xy", []):
        if not slow_click(ex, cd * 0.8, stop_check, safe):
            return False
    # 6. final send — safe mode clicks 3 times with pause between
    if safe:
        if not slow_click(cfg["send_xy"], cd, stop_check, True):
            return False
        time.sleep(0.35)
        if not slow_click(cfg["send_xy"], cd, stop_check, True):
            return False
        time.sleep(0.35)
        if not slow_click(cfg["send_xy"], cd, stop_check, True):
            return False
    else:
        if not slow_click(cfg["send_xy"], cd + 0.25, stop_check, False):
            return False
    # 7. cycle delay
    end = time.time() + cfg["cycle_delay"] + random.uniform(0.0, 0.25)
    while time.time() < end:
        if stop_check():
            return False
        time.sleep(0.05)
    return True


class SnapBotGUI:
    def __init__(self, root):
        self.root = root
        self.root.title(f"Snap Score Macro v{VERSION}")
        self.root.geometry("500x860")
        self.root.resizable(False, False)
        self.cfg = load_cfg()
        self.running = False
        self.stop_flag = False
        self._build_ui()
        keyboard.add_hotkey("f8", self._f8_kill)
        keyboard.add_hotkey("f9", self._start_from_hotkey)

    def _build_ui(self):
        frm = ttk.Frame(self.root, padding=10)
        frm.pack(fill="both", expand=True)

        ttk.Label(frm, text="Fixed Positions", font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.coord_vars = {}
        for key, label in [
            ("shutter_xy", "Shutter (take snap)"),
            ("send_to_xy", "Send To button"),
            ("select_all_xy", "Select All"),
            ("send_xy", "Final Send"),
        ]:
            row = ttk.Frame(frm)
            row.pack(fill="x", pady=1)
            ttk.Label(row, text=label, width=20).pack(side="left")
            var = tk.StringVar()
            self.coord_vars[key] = var
            ttk.Label(row, textvariable=var, width=12).pack(side="left")
            ttk.Button(row, text="Set", width=5,
                       command=lambda k=key: self._calibrate_coord(k)).pack(side="right")
            ttk.Button(row, text="Clear", width=6,
                       command=lambda k=key: self._clear_coord(k)).pack(side="right", padx=2)

        ttk.Separator(frm, orient="horizontal").pack(fill="x", pady=5)

        ttk.Label(frm, text="Shortcuts (rotate through)", font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.shortcut_list = tk.Listbox(frm, height=4, width=55)
        self.shortcut_list.pack(fill="x", pady=2)
        r1 = ttk.Frame(frm)
        r1.pack(fill="x")
        ttk.Button(r1, text="+ Add Shortcut", command=self._add_shortcut).pack(side="left", padx=2)
        ttk.Button(r1, text="Remove", command=self._remove_shortcut).pack(side="left", padx=2)
        ttk.Button(r1, text="Clear", command=self._clear_shortcuts).pack(side="left", padx=2)

        ttk.Separator(frm, orient="horizontal").pack(fill="x", pady=5)

        ttk.Label(frm, text="Manual Extra Recipients (clicked after Select All)",
                  font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.extra_list = tk.Listbox(frm, height=4, width=55)
        self.extra_list.pack(fill="x", pady=2)
        r2 = ttk.Frame(frm)
        r2.pack(fill="x")
        ttk.Button(r2, text="+ Add Extra Point", command=self._add_extra).pack(side="left", padx=2)
        ttk.Button(r2, text="Remove", command=self._remove_extra).pack(side="left", padx=2)
        ttk.Button(r2, text="Clear", command=self._clear_extra).pack(side="left", padx=2)

        ttk.Separator(frm, orient="horizontal").pack(fill="x", pady=5)

        ttk.Label(frm, text="Run Control", font=("Segoe UI", 10, "bold")).pack(anchor="w")
        grid = ttk.Frame(frm)
        grid.pack(fill="x", pady=2)

        ttk.Label(grid, text="Duration (min):").grid(row=0, column=0, sticky="w")
        self.dur_var = tk.IntVar(value=self.cfg["duration_min"])
        ttk.Spinbox(grid, from_=1, to=1440, textvariable=self.dur_var, width=8).grid(row=0, column=1, padx=6)

        ttk.Label(grid, text="Click delay (s):").grid(row=1, column=0, sticky="w")
        self.delay_var = tk.DoubleVar(value=self.cfg["click_delay"])
        ttk.Spinbox(grid, from_=0.20, to=2.00, increment=0.05,
                    textvariable=self.delay_var, width=8).grid(row=1, column=1, padx=6)

        ttk.Label(grid, text="Cycle delay (s):").grid(row=2, column=0, sticky="w")
        self.cycle_var = tk.DoubleVar(value=self.cfg["cycle_delay"])
        ttk.Spinbox(grid, from_=0.5, to=60.0, increment=0.5,
                    textvariable=self.cycle_var, width=8).grid(row=2, column=1, padx=6)

        self.safe_var = tk.BooleanVar(value=bool(self.cfg.get("safe_mode")))
        ttk.Checkbutton(grid, text="Safe mode (slower, 3x final send, extra settle)",
                        variable=self.safe_var).grid(row=3, column=0, columnspan=2, sticky="w", pady=(6, 0))

        ttk.Separator(frm, orient="horizontal").pack(fill="x", pady=5)

        self.start_btn = ttk.Button(frm, text="Start (F9)", command=self._start)
        self.start_btn.pack(fill="x", pady=2)
        self.stop_btn = ttk.Button(frm, text="Stop (F8)", command=self._stop, state="disabled")
        self.stop_btn.pack(fill="x", pady=2)

        self.progress_var = tk.StringVar(value="Idle")
        ttk.Label(frm, textvariable=self.progress_var).pack(anchor="w", pady=4)

        ttk.Label(frm, text=f"v{VERSION}", foreground="gray").pack(side="bottom", anchor="e")

        self._refresh()

    def _refresh(self):
        for key, var in self.coord_vars.items():
            xy = self.cfg.get(key)
            var.set(f"({xy[0]},{xy[1]})" if xy else "not set")
        self.shortcut_list.delete(0, tk.END)
        for i, sc in enumerate(self.cfg.get("shortcuts", [])):
            self.shortcut_list.insert(tk.END, f"Shortcut {i+1}: ({sc[0]}, {sc[1]})")
        self.extra_list.delete(0, tk.END)
        for i, ex in enumerate(self.cfg.get("extra_xy", [])):
            self.extra_list.insert(tk.END, f"Extra {i+1}: ({ex[0]}, {ex[1]})")

    def _calibrate_coord(self, key):
        self.root.withdraw()
        self.root.after(50, lambda: self._do_capture_coord(key))

    def _do_capture_coord(self, key):
        messagebox.showinfo("Calibrate", f"Hover '{key}' — capturing in 3s.")
        time.sleep(3)
        x, y = pyautogui.position()
        self.cfg[key] = [x, y]
        save_cfg(self.cfg)
        self.root.deiconify()
        self._refresh()
        self.progress_var.set(f"Captured {key} = ({x},{y})")

    def _clear_coord(self, key):
        self.cfg[key] = None
        save_cfg(self.cfg)
        self._refresh()
        self.progress_var.set(f"Cleared {key}")

    def _add_shortcut(self):
        self.root.withdraw()
        self.root.after(50, self._do_capture_shortcut)

    def _do_capture_shortcut(self):
        messagebox.showinfo("Add Shortcut", "Hover shortcut — capturing in 3s.")
        time.sleep(3)
        x, y = pyautogui.position()
        self.cfg.setdefault("shortcuts", []).append([x, y])
        save_cfg(self.cfg)
        self.root.deiconify()
        self._refresh()

    def _remove_shortcut(self):
        sel = self.shortcut_list.curselection()
        if sel:
            del self.cfg["shortcuts"][sel[0]]
            save_cfg(self.cfg)
            self._refresh()

    def _clear_shortcuts(self):
        self.cfg["shortcuts"] = []
        save_cfg(self.cfg)
        self._refresh()

    def _add_extra(self):
        self.root.withdraw()
        self.root.after(50, self._do_capture_extra)

    def _do_capture_extra(self):
        messagebox.showinfo("Add Extra Point",
                            "Hover an additional recipient name/checkbox — capturing in 3s.")
        time.sleep(3)
        x, y = pyautogui.position()
        self.cfg.setdefault("extra_xy", []).append([x, y])
        save_cfg(self.cfg)
        self.root.deiconify()
        self._refresh()
        self.progress_var.set(f"Added extra ({x},{y}) — total {len(self.cfg['extra_xy'])}")

    def _remove_extra(self):
        sel = self.extra_list.curselection()
        if sel:
            del self.cfg["extra_xy"][sel[0]]
            save_cfg(self.cfg)
            self._refresh()

    def _clear_extra(self):
        self.cfg["extra_xy"] = []
        save_cfg(self.cfg)
        self._refresh()

    def _sync(self):
        self.cfg["duration_min"] = self.dur_var.get()
        self.cfg["click_delay"] = self.delay_var.get()
        self.cfg["cycle_delay"] = self.cycle_var.get()
        self.cfg["safe_mode"] = bool(self.safe_var.get())
        save_cfg(self.cfg)

    def _start(self):
        if self.running:
            return
        required = ["shutter_xy", "send_to_xy", "select_all_xy", "send_xy"]
        missing = [k for k in required if not self.cfg.get(k)]
        if missing:
            messagebox.showerror("Missing", f"Set first: {', '.join(missing)}")
            return
        if not self.cfg.get("shortcuts"):
            messagebox.showerror("Missing", "Add at least one shortcut.")
            return
        self._sync()
        self.running = True
        self.stop_flag = False
        self.start_btn.config(state="disabled")
        self.stop_btn.config(state="normal")
        threading.Thread(target=self._loop, daemon=True).start()

    def _start_from_hotkey(self):
        self.root.after(0, self._start)

    def _loop(self):
        total_sec = self.cfg["duration_min"] * 60
        start_ts = time.time()
        cycles = 0
        shortcuts = self.cfg["shortcuts"]

        while time.time() - start_ts < total_sec and not self.stop_flag:
            for sc in shortcuts:
                if self.stop_flag or time.time() - start_ts >= total_sec:
                    break
                try:
                    ok = send_one_cycle(self.cfg, sc, lambda: self.stop_flag)
                    if not ok:
                        break
                    cycles += 1
                    elapsed = int(time.time() - start_ts)
                    remain = total_sec - elapsed
                    tag = " [safe]" if self.cfg.get("safe_mode") else ""
                    self.root.after(0, lambda c=cycles, e=elapsed, r=remain, t=tag:
                                    self.progress_var.set(
                                        f"Cycles: {c}{t} | Elapsed: {e//60}m{e%60}s | Remain: {r//60}m{r%60}s"))
                except Exception as e:
                    self.root.after(0, lambda e=e: self.progress_var.set(f"Error: {e}"))
                    self.stop_flag = True
                    break
            time.sleep(random.uniform(0.6, 1.2))

        self.root.after(0, lambda c=cycles: self.progress_var.set(f"Done — {c} cycles"))
        self.root.after(0, self._finish)

    def _finish(self):
        self.running = False
        self.start_btn.config(state="normal")
        self.stop_btn.config(state="disabled")

    def _stop(self):
        self.stop_flag = True
        self.progress_var.set("Stopping...")

    def _f8_kill(self):
        self.stop_flag = True
        if self.running:
            self.root.after(0, lambda: self.progress_var.set("F8 kill"))
        else:
            os._exit(0)


if __name__ == "__main__":
    root = tk.Tk()
    app = SnapBotGUI(root)
    root.mainloop()