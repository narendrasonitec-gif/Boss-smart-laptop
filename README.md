# BOSS SMART LAPTOP — Neon Edition v2

## Run
Extract the folder, open PowerShell in it, then run `python main.py`.

## Included
- Full-screen animated neon welcome with HELLO BOSS.
- Full-screen neon digital clock after 10 minutes idle.
- Clock shows hours, minutes, seconds, weekday and date.
- Mouse/keyboard activity closes the clock.
- Charger and removable USB notifications.
- Water-drop sound only for charger and USB notifications.

## Add your water-drop sound
Download a short WAV sound effect and save it as `assets/water_drop.wav`.
If that file is missing, Windows plays a simple notification beep.

## Your chosen LottieFiles animation
The current version has a built-in animated full-screen neon welcome so it works immediately.
To use your exact LottieFiles animation, open your chosen link, export/download it as **Lottie JSON**, then save it as `assets/startup_animation.json`.
This Tkinter version does not yet render arbitrary Lottie JSON; the built-in animation remains active until a Lottie renderer is integrated.

## Startup
Enable: `python install_startup.py`
Disable: `python remove_startup.py`
It launches after your Windows account signs in, not before the login screen.
