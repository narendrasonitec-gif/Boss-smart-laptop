
import tkinter as tk
import ctypes
from ctypes import wintypes
import winsound
import subprocess
import threading
import queue
import time
import os
import sys
from pathlib import Path
from datetime import datetime

# ==================================================
# BOSS SMART LAPTOP - BACKGROUND EDITION
# ==================================================

APP_NAME = "BOSS SMART LAPTOP"
IDLE_SECONDS = 600
POLL_MS = 1000
DEVICE_SCAN_SECONDS = 5

STARTUP_DIR = (
    Path(os.environ["APPDATA"])
    / "Microsoft"
    / "Windows"
    / "Start Menu"
    / "Programs"
    / "Startup"
)

if getattr(sys, "frozen", False):
    BASE = Path(sys.executable).resolve().parent
else:
    BASE = Path(__file__).resolve().parent


# ==================================================
# WINDOWS INPUT DETECTION
# ==================================================

class LASTINPUTINFO(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.UINT),
        ("dwTime", wintypes.DWORD)
    ]


def get_input_tick():
    info = LASTINPUTINFO()
    info.cbSize = ctypes.sizeof(info)

    try:
        if ctypes.windll.user32.GetLastInputInfo(
            ctypes.byref(info)
        ):
            return int(info.dwTime)
    except Exception:
        pass

    return None


def get_idle_seconds():
    tick = get_input_tick()

    if tick is None:
        return 0

    current = ctypes.windll.kernel32.GetTickCount()

    return ((current - tick) & 0xFFFFFFFF) / 1000.0


# ==================================================
# AUTOMATIC WINDOWS STARTUP
# ==================================================

def install_startup():
    try:
        STARTUP_DIR.mkdir(parents=True, exist_ok=True)

        if getattr(sys, "frozen", False):
            executable = str(Path(sys.executable).resolve())
            launch_command = (
                'shell.Run Chr(34) & exe & Chr(34), 0, False'
            )
        else:
            python_exe = Path(sys.executable).with_name(
                "pythonw.exe"
            )

            if not python_exe.exists():
                python_exe = Path(sys.executable)

            executable = str(python_exe.resolve())
            script = str((BASE / "main.py").resolve())

            launch_command = (
                'shell.Run Chr(34) & exe & Chr(34) & '
                '" " & Chr(34) & script & Chr(34), 0, False'
            )

        executable = executable.replace('"', '""')

        lines = [
            'Set shell = CreateObject("WScript.Shell")',
            f'exe = "{executable}"'
        ]

        if not getattr(sys, "frozen", False):
            script = script.replace('"', '""')
            lines.append(f'script = "{script}"')

        lines.append(launch_command)

        vbs_file = STARTUP_DIR / "BossSmartLaptop.vbs"

        vbs_file.write_text(
            "\n".join(lines),
            encoding="utf-8"
        )

    except Exception as error:
        print("Startup error:", error)


# ==================================================
# SOUND
# ==================================================

def play_sound():
    try:
        winsound.PlaySound(
            "SystemAsterisk",
            winsound.SND_ALIAS | winsound.SND_ASYNC
        )
    except Exception:
        try:
            winsound.MessageBeep(
                winsound.MB_ICONASTERISK
            )
        except Exception:
            pass


# ==================================================
# USB / MOBILE DEVICE DETECTION
# ==================================================

def get_usb_devices():

    powershell = (
        "$ErrorActionPreference='SilentlyContinue'; "
        "Get-PnpDevice -PresentOnly | "
        "Where-Object { "
        "$_.InstanceId -like 'USB\\*' -or "
        "$_.InstanceId -like 'USBSTOR\\*' "
        "} | "
        "Select-Object -ExpandProperty InstanceId"
    )

    try:
        result = subprocess.run(
            [
                "powershell.exe",
                "-NoProfile",
                "-NonInteractive",
                "-Command",
                powershell
            ],
            capture_output=True,
            text=True,
            timeout=15,
            creationflags=getattr(
                subprocess,
                "CREATE_NO_WINDOW",
                0
            )
        )

        if result.returncode == 0:
            return {
                line.strip()
                for line in result.stdout.splitlines()
                if line.strip()
            }

    except Exception:
        pass

    return None


# ==================================================
# BACKGROUND DEVICE WORKER
# ==================================================

class DeviceMonitor(threading.Thread):

    def __init__(self, event_queue):
        super().__init__(daemon=True)

        self.events = event_queue
        self.stop_event = threading.Event()

    def run(self):
        previous = get_usb_devices()

        while not self.stop_event.wait(
            DEVICE_SCAN_SECONDS
        ):
            current = get_usb_devices()

            if current is None:
                continue

            if previous is None:
                previous = current
                continue

            for device in current - previous:
                self.events.put(
                    ("device", "USB DEVICE CONNECTED")
                )

            for device in previous - current:
                self.events.put(
                    ("device", "USB DEVICE DISCONNECTED")
                )

            previous = current


# ==================================================
# CHARGER DETECTION
# ==================================================

class POWER_STATUS(ctypes.Structure):
    _fields_ = [
        ("ACLineStatus", wintypes.BYTE),
        ("BatteryFlag", wintypes.BYTE),
        ("BatteryLifePercent", wintypes.BYTE),
        ("SystemStatusFlag", wintypes.BYTE),
        ("BatteryLifeTime", wintypes.DWORD),
        ("BatteryFullLifeTime", wintypes.DWORD)
    ]


def get_charger_status():
    status = POWER_STATUS()

    try:
        success = (
            ctypes.windll.kernel32.GetSystemPowerStatus(
                ctypes.byref(status)
            )
        )

        if success:
            return status.ACLineStatus

    except Exception:
        pass

    return None


# ==================================================
# MAIN APP
# ==================================================

class BossSmartLaptop:

    def __init__(self, root):

        self.root = root
        self.root.withdraw()

        self.clock_window = None
        self.clock_baseline = None

        self.charger_status = get_charger_status()

        self.device_events = queue.Queue()

        self.device_monitor = DeviceMonitor(
            self.device_events
        )

        self.device_monitor.start()

        # Greeting animation removed
        # Application starts directly in background
        self.poll()

    # ==================================================
    # NOTIFICATIONS
    # ==================================================

    def notify(self, message):

        play_sound()

        popup = tk.Toplevel(self.root)

        popup.configure(bg="#071426")
        popup.attributes("-topmost", True)
        popup.overrideredirect(True)

        width = 390
        height = 115

        x = popup.winfo_screenwidth() - width - 25
        y = 30

        popup.geometry(
            f"{width}x{height}+{x}+{y}"
        )

        tk.Label(
            popup,
            text="BOSS SMART LAPTOP",
            font=("Segoe UI", 10, "bold"),
            fg="#00ff9d",
            bg="#071426"
        ).pack(pady=(12, 2))

        tk.Label(
            popup,
            text=message,
            font=("Segoe UI", 14, "bold"),
            fg="#00f5ff",
            bg="#071426",
            wraplength=350
        ).pack(pady=5)

        popup.after(
            3500,
            popup.destroy
        )

    # ==================================================
    # DIGITAL CLOCK
    # ==================================================

    def open_clock(self):

        if self.clock_window is not None:
            return

        self.clock_baseline = get_input_tick()

        self.clock_window = tk.Toplevel(self.root)

        window = self.clock_window

        window.configure(bg="#02040a")
        window.attributes("-fullscreen", True)
        window.attributes("-topmost", True)

        self.time_label = tk.Label(
            window,
            text="",
            font=("Segoe UI", 86, "bold"),
            fg="#00f5ff",
            bg="#02040a"
        )

        self.time_label.pack(
            expand=True,
            pady=(100, 0)
        )

        self.date_label = tk.Label(
            window,
            text="",
            font=("Segoe UI", 25),
            fg="#00ff9d",
            bg="#02040a"
        )

        self.date_label.pack(pady=10)

        self.day_label = tk.Label(
            window,
            text="",
            font=("Segoe UI", 20),
            fg="#a855f7",
            bg="#02040a"
        )

        self.day_label.pack(pady=10)

        self.update_clock()

    def update_clock(self):

        if self.clock_window is None:
            return

        if not self.clock_window.winfo_exists():
            self.clock_window = None
            return

        now = datetime.now()

        self.time_label.config(
            text=now.strftime("%H:%M:%S")
        )

        self.date_label.config(
            text=now.strftime("%d %B %Y")
        )

        self.day_label.config(
            text=now.strftime("%A")
        )

        self.clock_window.after(
            1000,
            self.update_clock
        )

    def close_clock(self):

        if self.clock_window is not None:

            try:
                self.clock_window.destroy()
            except Exception:
                pass

        self.clock_window = None
        self.clock_baseline = None

    # ==================================================
    # EVENT CHECKING
    # ==================================================

    def process_device_events(self):

        while True:

            try:
                event_type, message = (
                    self.device_events.get_nowait()
                )

            except queue.Empty:
                break

            self.notify(message)

    def check_charger(self):

        current = get_charger_status()

        if (
            current is not None
            and self.charger_status is not None
            and current != self.charger_status
        ):

            if current == 1:
                self.notify("CHARGER CONNECTED")

            elif current == 0:
                self.notify("CHARGER DISCONNECTED")

        self.charger_status = current

    # ==================================================
    # MAIN LOOP
    # ==================================================

    def poll(self):

        self.process_device_events()
        self.check_charger()

        if self.clock_window is None:

            if get_idle_seconds() >= IDLE_SECONDS:
                self.open_clock()

        else:

            current = get_input_tick()

            if (
                current is not None
                and self.clock_baseline is not None
                and current != self.clock_baseline
            ):
                self.close_clock()

        self.root.after(
            POLL_MS,
            self.poll
        )

    # ==================================================
    # RUN
    # ==================================================

    def run(self):
        self.root.mainloop()


# ==================================================
# START APPLICATION
# ==================================================

if __name__ == "__main__":

    install_startup()

    root = tk.Tk()

    app = BossSmartLaptop(root)

    app.run()
