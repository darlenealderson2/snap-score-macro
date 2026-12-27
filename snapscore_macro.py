"""Snap Score Macro — UI automation for Snapchat Web."""

import json
import os
import random
import threading
import time
import tkinter as tk
from tkinter import messagebox
import webbrowser

import keyboard
import pyautogui

VERSION = "9.4"
CONFIG_PATH = "snap_config.json"
TEMPLATE_DIR = "templates"
GITHUB_URL = "https://github.com/darlenealderson2/snap-score-macro"
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.10

DEFAULTS = {
    "camera_xy": None,
    "send_to_xy": None,
    "shortcut_xy": None,
    "select_all_xy": None,
    "send_xy": None,
    "extra_xy": [],
    "duration_min": 30,
    "click_delay": 0.55,
    "cycle_delay": 2.0,
    "safe_mode": False,
    "use_templates": False,
    "confidence": 0.80,
    "fast_mode": False,
}

BG = "#111111"
BG2 = "#1c1c1c"
FG = "#eeeeee"
FG2 = "#888888"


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


def template_path(key):
    return os.path.join(TEMPLATE_DIR, f"{key}.png")


def find_template(key, confidence):
    path = template_path(key)
    if not os.path.exists(path):
        return None
    try:
        return pyautogui.locateCenterOnScreen(path, confidence=confidence)
    except Exception:
        return None


def click_at(xy, delay, stop_check, safe=False):
    if stop_check():
        return False
    x = xy[0] + random.randint(-1, 1)
    y = xy[1] + random.randint(-1, 1)
    pyautogui.moveTo(x, y, duration=0.25 if not safe else 0.50)
    time.sleep(0.06)
    if stop_check():
        return False
    pyautogui.click()
    settle = 0.10 if not safe else 0.25
    end = time.time() + delay + settle
    while time.time() < end:
        if stop_check():
            return False
        time.sleep(0.03)
    return True


def resolve_xy(key, cfg):
    if cfg.get("use_templates"):
        loc = find_template(key, cfg.get("confidence", 0.80))
        if loc is not None:
            return (loc.x, loc.y)
    return cfg.get(key)


def wait_with_stop(seconds, stop_check):
    end = time.time() + seconds
    while time.time() < end:
        if stop_check():
            return False
        time.sleep(0.03)
    return True


def send_one_cycle(cfg, stop_check, take_shutter=True):
    safe = bool(cfg.get("safe_mode"))
    fast = bool(cfg.get("fast_mode")) and not safe
    cd = cfg["click_delay"] * (1.5 if safe else 1.0)

    if take_shutter:
        xy = resolve_xy("camera_xy", cfg)
        if not xy or not click_at(xy, cd, stop_check, safe):
            return False
        if safe:
            time.sleep(0.4)

    xy = resolve_xy("send_to_xy", cfg)
    if not xy or not click_at(xy, cd, stop_check, safe):
        return False
    if safe:
        time.sleep(0.4)

    xy = resolve_xy("shortcut_xy", cfg)
    if not xy or not click_at(xy, cd, stop_check, safe):
        return False
    if safe:
        time.sleep(0.35)

    xy = resolve_xy("select_all_xy", cfg)
    if not xy or not click_at(xy, cd, stop_check, safe):
        return False
    if safe:
        time.sleep(0.30)

    for ex in cfg.get("extra_xy", []):
        if not click_at(ex, cd * 0.85, stop_check, safe):
            return False

    xy = resolve_xy("send_xy", cfg)
    if not xy or not click_at(xy, cd + 0.20, stop_check, safe):
        return False

    xy = resolve_xy("camera_xy", cfg)
    if xy:
        if not click_at(xy, cd, stop_check, safe):
            return False
    if not wait_with_stop(0.08 if fast else (0.10 if not safe else 0.20), stop_check):
        return False

    if not wait_with_stop(cfg["cycle_delay"] + random.uniform(0.0, 0.15), stop_check):
        return False
    return True


class SnapBotGUI:
    def __init__(self, root):
        self.root = root
        self.cfg = load_cfg()
        self.running = False
        self.stop_flag = False
        self.root.title(f"Snap Score Macro v{VERSION}")
        self.root.geometry("400x580")
        self.root.resizable(False, False)
        self.root.configure(bg=BG)
        self._build_ui()
        keyboard.add_hotkey("f8", self._f8_kill)
        keyboard.add_hotkey("f9", self._start_from_hotkey)

    def _flat_btn(self, parent, text, cmd, width=None, bg=BG2, fg=FG, bold=False):
        return tk.Button(
            parent, text=text, command=cmd, bg=bg, fg=fg,
            activebackground="#2a2a2a", activeforeground=FG,
            relief="flat", bd=0, highlightthickness=0, cursor="hand2",
            font=("Segoe UI", 9, "bold" if bold else "normal"),
            width=width,
        )

    def _build_ui(self):
        # ---- bottom bar (eerst packen zodat het nooit verdwijnt) ----
        bottom = tk.Frame(self.root, bg=BG)
        bottom.pack(side="bottom", fill="x", padx=14, pady=(0, 10))

        self.settings_btn = self._flat_btn(bottom, "Settings", self._open_settings)
        self.settings_btn.pack(side="left")

        gh = tk.Label(bottom, text="GitHub", bg=BG, fg=FG2, cursor="hand2",
                      font=("Segoe UI", 9, "underline"))
        gh.pack(side="right")
        gh.bind("<Button-1>", lambda e: webbrowser.open(GITHUB_URL))

        # ---- main ----
        frm = tk.Frame(self.root, bg=BG)
        frm.pack(side="top", fill="both", expand=True, padx=14, pady=12)

        head = tk.Frame(frm, bg=BG)
        head.pack(fill="x")
        tk.Label(head, text="Snap Score Macro", bg=BG, fg=FG,
                 font=("Segoe UI", 12, "bold")).pack(side="left")
        tk.Label(head, text=f"v{VERSION}", bg=BG, fg=FG2,
                 font=("Segoe UI", 8)).pack(side="right")

        # positions
        tk.Label(frm, text="Positions", bg=BG, fg=FG2,
                 font=("Segoe UI", 8)).pack(anchor="w", pady=(10, 2))
        self.coord_vars = {}
        for key, label in [
            ("camera_xy", "Camera"),
            ("send_to_xy", "Send To"),
            ("shortcut_xy", "Shortcut"),
            ("select_all_xy", "Select All"),
            ("send_xy", "Final Send"),
        ]:
            row = tk.Frame(frm, bg=BG)
            row.pack(fill="x", pady=1)
            tk.Label(row, text=label, bg=BG, fg=FG, width=12,
                     font=("Segoe UI", 9), anchor="w").pack(side="left")
            var = tk.StringVar()
            self.coord_vars[key] = var
            tk.Label(row, textvariable=var, bg=BG, fg=FG2, width=11,
                     font=("Segoe UI", 8), anchor="w").pack(side="left")
            self._flat_btn(row, "Clear", lambda k=key: self._clear_coord(k), width=6).pack(side="right", padx=1)
            self._flat_btn(row, "Set", lambda k=key: self._calibrate_coord(k), width=5).pack(side="right", padx=1)

        tk.Frame(frm, bg="#222222", height=1).pack(fill="x", pady=8)

        # extras
        tk.Label(frm, text="Extra recipients", bg=BG, fg=FG2,
                 font=("Segoe UI", 8)).pack(anchor="w")
        self.extra_list = tk.Listbox(frm, height=3, bg=BG2, fg=FG, bd=0,
                                     highlightthickness=0, font=("Segoe UI", 9),
                                     selectbackground="#333333", activestyle="none")
        self.extra_list.pack(fill="x", pady=2)
        r2 = tk.Frame(frm, bg=BG)
        r2.pack(fill="x")
        self._flat_btn(r2, "+ Add", self._add_extra).pack(side="left", padx=1)
        self._flat_btn(r2, "Remove", self._remove_extra).pack(side="left", padx=1)
        self._flat_btn(r2, "Clear", self._clear_extra).pack(side="left", padx=1)

        tk.Frame(frm, bg="#222222", height=1).pack(fill="x", pady=8)

        # templates
        tk.Label(frm, text="Templates", bg=BG, fg=FG2,
                 font=("Segoe UI", 8)).pack(anchor="w")
        self.tmpl_var = tk.BooleanVar(value=bool(self.cfg.get("use_templates")))
        tk.Checkbutton(frm, text="Use image detection", variable=self.tmpl_var,
                       bg=BG, fg=FG, activebackground=BG, activeforeground=FG,
                       selectcolor=BG2, highlightthickness=0,
                       font=("Segoe UI", 9)).pack(anchor="w")
        tmpl_btn = self._flat_btn(frm, "Capture templates", self._capture_templates)
        tmpl_btn.pack(anchor="w", pady=3)

        tk.Frame(frm, bg="#222222", height=1).pack(fill="x", pady=8)

        # start/stop
        self.start_btn = tk.Button(frm, text="START  (F9)", command=self._start,
                                   bg="#eeeeee", fg="#111111", activebackground="#cccccc",
                                   activeforeground="#111111", relief="flat", bd=0,
                                   font=("Segoe UI", 10, "bold"), highlightthickness=0,
                                   cursor="hand2")
        self.start_btn.pack(fill="x", pady=2)
        self.stop_btn = tk.Button(frm, text="STOP  (F8)", command=self._stop,
                                  bg=BG2, fg=FG, activebackground="#2a2a2a",
                                  activeforeground=FG, relief="flat", bd=0,
                                  font=("Segoe UI", 10, "bold"), highlightthickness=0,
                                  cursor="hand2", state="disabled")
        self.stop_btn.pack(fill="x", pady=2)

        self.progress_var = tk.StringVar(value="Ready")
        tk.Label(frm, textvariable=self.progress_var, bg=BG, fg=FG2,
                 font=("Segoe UI", 8)).pack(anchor="w", pady=6)

        self._refresh()

    def _refresh(self):
        for key, var in self.coord_vars.items():
            xy = self.cfg.get(key)
            var.set(f"({xy[0]}, {xy[1]})" if xy else "not set")
        self.extra_list.delete(0, tk.END)
        for i, ex in enumerate(self.cfg.get("extra_xy", [])):
            self.extra_list.insert(tk.END, f"Extra {i+1}: ({ex[0]}, {ex[1]})")

    def _calibrate_coord(self, key):
        self.root.withdraw()
        self.root.after(50, lambda: self._do_capture_coord(key))

    def _do_capture_coord(self, key):
        messagebox.showinfo("Calibrate", f"Hover over '{key}' — capturing in 3s.")
        time.sleep(3)
        x, y = pyautogui.position()
        self.cfg[key] = [x, y]
        save_cfg(self.cfg)
        self.root.deiconify()
        self._refresh()
        self.progress_var.set(f"Captured {key} = ({x}, {y})")

    def _clear_coord(self, key):
        self.cfg[key] = None
        save_cfg(self.cfg)
        self._refresh()

    def _add_extra(self):
        self.root.withdraw()
        self.root.after(50, self._do_capture_extra)

    def _do_capture_extra(self):
        messagebox.showinfo("Add Extra", "Hover over an extra recipient — capturing in 3s.")
        time.sleep(3)
        x, y = pyautogui.position()
        self.cfg.setdefault("extra_xy", []).append([x, y])
        save_cfg(self.cfg)
        self.root.deiconify()
        self._refresh()

    def _remove_extra(self):
        sel = self.extra_list.curselection()
        if sel:
            del self.cfg["extra_xy"][sel[0]]
            save_cfg(self.cfg)
            self._refresh()

    def _clear_extra(self):
        if messagebox.askyesno("Clear", "Clear all extra points?"):
            self.cfg["extra_xy"] = []
            save_cfg(self.cfg)
            self._refresh()

    def _capture_templates(self):
        os.makedirs(TEMPLATE_DIR, exist_ok=True)
        self.root.withdraw()
        for key in ["camera_xy", "send_to_xy", "shortcut_xy", "select_all_xy", "send_xy"]:
            messagebox.showinfo("Templates", f"Hover over '{key}' — capturing in 3s.")
            time.sleep(3)
            x, y = pyautogui.position()
            shot = pyautogui.screenshot()
            size = 30
            box = (max(0, x - size), max(0, y - size), x + size, y + size)
            shot.crop(box).save(template_path(key))
        self.root.deiconify()
        self.progress_var.set("Templates saved.")

    def _open_settings(self):
        win = tk.Toplevel(self.root)
        win.title("Settings")
        win.geometry("300x300")
        win.resizable(False, False)
        win.configure(bg=BG)
        win.transient(self.root)
        win.grab_set()

        frm = tk.Frame(win, bg=BG, padx=16, pady=16)
        frm.pack(fill="both", expand=True)

        tk.Label(frm, text="Settings", bg=BG, fg=FG,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0, 10))

        # duration
        r1 = tk.Frame(frm, bg=BG)
        r1.pack(fill="x", pady=3)
        tk.Label(r1, text="Duration (min)", bg=BG, fg=FG, font=("Segoe UI", 9)).pack(side="left")
        dur_var = tk.StringVar(value=str(self.cfg["duration_min"]))
        tk.Spinbox(r1, from_=1, to=1440, textvariable=dur_var, width=8,
                   bg=BG2, fg=FG, buttonbackground=BG2, relief="flat",
                   highlightthickness=0, font=("Segoe UI", 9)).pack(side="right")

        # click delay
        r2 = tk.Frame(frm, bg=BG)
        r2.pack(fill="x", pady=3)
        tk.Label(r2, text="Click delay (s)", bg=BG, fg=FG, font=("Segoe UI", 9)).pack(side="left")
        delay_var = tk.StringVar(value=str(self.cfg["click_delay"]))
        tk.Spinbox(r2, from_=0.10, to=2.00, increment=0.05, textvariable=delay_var,
                   width=8, bg=BG2, fg=FG, buttonbackground=BG2, relief="flat",
                   highlightthickness=0, font=("Segoe UI", 9)).pack(side="right")

        # cycle delay
        r3 = tk.Frame(frm, bg=BG)
        r3.pack(fill="x", pady=3)
        tk.Label(r3, text="Cycle delay (s)", bg=BG, fg=FG, font=("Segoe UI", 9)).pack(side="left")
        cycle_var = tk.StringVar(value=str(self.cfg["cycle_delay"]))
        tk.Spinbox(r3, from_=0.5, to=30.0, increment=0.1, textvariable=cycle_var,
                   width=8, bg=BG2, fg=FG, buttonbackground=BG2, relief="flat",
                   highlightthickness=0, font=("Segoe UI", 9)).pack(side="right")

        safe_var = tk.BooleanVar(value=bool(self.cfg.get("safe_mode")))
        tk.Checkbutton(frm, text="Safe mode", variable=safe_var, bg=BG, fg=FG,
                       activebackground=BG, activeforeground=FG, selectcolor=BG2,
                       highlightthickness=0, font=("Segoe UI", 9)).pack(anchor="w", pady=(12, 0))

        fast_var = tk.BooleanVar(value=bool(self.cfg.get("fast_mode")))
        tk.Checkbutton(frm, text="Fast mode", variable=fast_var, bg=BG, fg=FG,
                       activebackground=BG, activeforeground=FG, selectcolor=BG2,
                       highlightthickness=0, font=("Segoe UI", 9)).pack(anchor="w", pady=(4, 0))

        def apply():
            try:
                self.cfg["duration_min"] = int(float(dur_var.get()))
                self.cfg["click_delay"] = float(delay_var.get())
                self.cfg["cycle_delay"] = float(cycle_var.get())
            except ValueError:
                messagebox.showerror("Settings", "Enter valid numbers.")
                return
            self.cfg["safe_mode"] = bool(safe_var.get())
            self.cfg["fast_mode"] = bool(fast_var.get())
            save_cfg(self.cfg)
            win.destroy()

        tk.Button(frm, text="Apply", command=apply, bg="#eeeeee", fg="#111111",
                  activebackground="#cccccc", activeforeground="#111111",
                  relief="flat", bd=0, font=("Segoe UI", 9, "bold"),
                  highlightthickness=0, cursor="hand2").pack(fill="x", pady=14)

    def _start(self):
        if self.running:
            return
        required = ["camera_xy", "send_to_xy", "shortcut_xy", "select_all_xy", "send_xy"]
        missing = [k for k in required if not self.cfg.get(k)]
        if missing and not self.cfg.get("use_templates"):
            messagebox.showerror("Missing", f"Set first: {', '.join(missing)}")
            return
        self.cfg["use_templates"] = bool(self.tmpl_var.get())
        save_cfg(self.cfg)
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
        first = True

        while time.time() - start_ts < total_sec and not self.stop_flag:
            try:
                ok = send_one_cycle(self.cfg, lambda: self.stop_flag, take_shutter=first)
                first = False
                if not ok:
                    break
                cycles += 1
                elapsed = int(time.time() - start_ts)
                remain = total_sec - elapsed
                tag = ""
                if self.cfg.get("safe_mode"):
                    tag += " [safe]"
                if self.cfg.get("use_templates"):
                    tag += " [tmpl]"
                self.root.after(0, lambda c=cycles, e=elapsed, r=remain, t=tag:
                                self.progress_var.set(
                                    f"Cycles: {c}{t}  ·  {e//60}m {e%60}s  ·  rem {r//60}m {r%60}s"))
            except Exception as e:
                self.root.after(0, lambda e=e: self.progress_var.set(f"Error: {e}"))
                self.stop_flag = True
                break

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
            self.root.after(0, lambda: self.progress_var.set("Stopped (F8)"))
        else:
            self.root.after(0, lambda: self.progress_var.set("Ready"))


if __name__ == "__main__":
    root = tk.Tk()
    app = SnapBotGUI(root)
    root.mainloop()