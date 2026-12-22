import os,sys,winreg
from pathlib import Path
if os.name=="nt":
    pyw=Path(sys.executable).with_name("pythonw.exe")
    if not pyw.exists(): pyw=Path(sys.executable)
    command=f'"{pyw}" "{Path(__file__).with_name("main.py")}"'
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER,r"Software\Microsoft\Windows\CurrentVersion\Run",0,winreg.KEY_SET_VALUE) as k:
        winreg.SetValueEx(k,"BossSmartLaptop",0,winreg.REG_SZ,command)
    print("Auto-start enabled after Windows sign-in.")
else: print("Windows only.")
