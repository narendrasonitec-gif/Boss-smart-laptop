import winreg
try:
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER,r"Software\Microsoft\Windows\CurrentVersion\Run",0,winreg.KEY_SET_VALUE) as k:
        winreg.DeleteValue(k,"BossSmartLaptop")
    print("Auto-start disabled.")
except FileNotFoundError: print("Auto-start was not enabled.")
