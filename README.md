# 🔓 BlockWave Unlocker
<img width="609" height="546" alt="Captura de pantalla 2026-02-25 022151" src="https://github.com/user-attachments/assets/f44b1b3c-a079-4dc1-9346-e242049a862b" />
Simple GUI tool to unblock all your blocked Roblox users at once, safely and automatically.

## Features

- 🔑 **Login with cookie** — Paste your `.ROBLOSECURITY` cookie directly in the app
- 🔓 **Mass unblock** — Unblocks everyone on your blocked list automatically
- 📊 **Progress bar** — See exactly how many users have been unblocked in real time
- ⏳ **Rate limit safe** — Goes one by one with delays, auto-waits if Roblox rate limits you
- ⛔ **Stop anytime** — Cancel the process at any time with the stop button
- 🎨 **Dark UI** — Clean dark interface built with Tkinter

## Requirements

- Python 3.10+
- requests library

## Install

pip install requests

## Usage

1. Run `unblock.py`
2. Paste your `.ROBLOSECURITY` cookie in the field
3. Click **Iniciar sesión**
4. Click **Desbloquear todos**
5. Wait — the tool will go through your entire blocked list one by one

## Notes

- Your cookie is never saved to disk or sent anywhere external
- If Roblox returns a rate limit (429), the tool automatically waits 5 seconds before continuing
- You can stop the process at any time and it will finish the current user cleanly
