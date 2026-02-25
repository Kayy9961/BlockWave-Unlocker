import tkinter as tk
from tkinter import ttk, scrolledtext
import requests
import re
import time
import threading
import sys

session = None
csrf = None
tracker_id = None
my_id = None
running = False

def create_session(roblosecurity):
    global session
    session = requests.Session()
    session.cookies[".ROBLOSECURITY"] = roblosecurity
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Referer": "https://www.roblox.com/",
        "Origin": "https://www.roblox.com",
    })

def log(msg, color="white"):
    timestamp = time.strftime('%H:%M:%S')
    text_area.config(state="normal")
    text_area.insert(tk.END, f"[{timestamp}] {msg}\n", color)
    text_area.see(tk.END)
    text_area.config(state="disabled")

def refresh_csrf():
    global csrf
    try:
        resp = session.post("https://auth.roblox.com/v2/logout", timeout=3)
        new = resp.headers.get("x-csrf-token", "")
        if new:
            csrf = new
    except Exception:
        pass

def preload():
    global csrf, tracker_id, my_id
    log("Cargando sesión y tokens...", "yellow")

    try:
        session.get("https://www.roblox.com/")
        tracker = session.cookies.get("RBXEventTrackerV2", "")
        match = re.search(r"browserid=([^&;]+)", tracker)
        tracker_id = match.group(1) if match else None

        r = session.post("https://auth.roblox.com/v2/logout")
        csrf = r.headers.get("x-csrf-token", "")

        r = session.get("https://users.roblox.com/v1/users/authenticated")
        user = r.json() if r.status_code == 200 else None

        if not user:
            log("❌ Cookie inválida", "red")
            return False

        my_id = user["id"]
        log(f"✅ {user['name']} (ID: {my_id})", "green")
        return True
    except Exception as e:
        log(f"❌ Error: {e}", "red")
        return False

def get_blocked_users():
    blocked_ids = []
    cursor = None
    page = 1
    while True:
        try:
            params = {"count": 25}
            if cursor:
                params["cursor"] = cursor

            resp = session.get(
                "https://apis.roblox.com/user-blocking-api/v1/users/get-blocked-users",
                params=params,
                timeout=10
            )

            if resp.status_code != 200:
                log(f"❌ Error obteniendo bloqueados: {resp.status_code}", "red")
                break

            data = resp.json().get("data", {})
            ids = data.get("blockedUserIds", [])
            blocked_ids.extend(ids)
            log(f"📄 Página {page}: {len(ids)} usuarios", "cyan")

            cursor = data.get("cursor")
            if not cursor:
                break
            page += 1
            time.sleep(0.3)
        except Exception as e:
            log(f"❌ Error: {e}", "red")
            break
    return blocked_ids

def unblock_user(uid, index, total):
    try:
        resp = session.post(
            f"https://apis.roblox.com/user-blocking-api/v1/users/{uid}/unblock-user",
            headers={
                "X-CSRF-TOKEN": csrf,
                "Content-Type": "application/json",
                "Accept": "application/json",
                "rbx-browser-tracker-id": tracker_id or "",
            },
            json={},
            timeout=5
        )
        if resp.status_code == 403:
            refresh_csrf()
            resp = session.post(
                f"https://apis.roblox.com/user-blocking-api/v1/users/{uid}/unblock-user",
                headers={
                    "X-CSRF-TOKEN": csrf,
                    "Content-Type": "application/json",
                    "Accept": "application/json",
                    "rbx-browser-tracker-id": tracker_id or "",
                },
                json={},
                timeout=5
            )

        ok = resp.status_code == 200
        color = "green" if ok else "red"
        log(f"  {'✅' if ok else '❌'} [{index}/{total}] {uid} → {resp.status_code}", color)
        progress["value"] = (index / total) * 100
        progress_label.config(text=f"{index}/{total}")

        if resp.status_code == 429:
            log("⏳ Rate limit — esperando 5s...", "yellow")
            time.sleep(5)
        else:
            time.sleep(1)

        return ok
    except Exception as e:
        log(f"  ❌ {uid} → error: {e}", "red")
        return False

def unblock_all_thread():
    global running
    running = True
    btn_unblock.config(state="disabled")
    btn_login.config(state="disabled")
    progress["value"] = 0

    log("🔍 Obteniendo lista de bloqueados...", "yellow")
    blocked_ids = get_blocked_users()
    total = len(blocked_ids)

    if total == 0:
        log("✅ No tienes ningún usuario bloqueado", "green")
        btn_unblock.config(state="normal")
        btn_login.config(state="normal")
        running = False
        return

    log(f"🔓 Desbloqueando {total} usuario(s) de uno en uno...", "yellow")
    refresh_csrf()

    start = time.time()
    unblocked = 0
    failed = 0

    for i, uid in enumerate(blocked_ids, 1):
        if not running:
            log("⛔ Detenido por el usuario", "red")
            break
        ok = unblock_user(uid, i, total)
        if ok:
            unblocked += 1
        else:
            failed += 1

    elapsed = time.time() - start
    log(f"✅ Terminado en {elapsed:.2f}s: {unblocked} desbloqueados, {failed} fallaron", "green")

    btn_unblock.config(state="normal")
    btn_login.config(state="normal")
    running = False

def login():
    cookie = entry_cookie.get().strip()
    if not cookie:
        log("❌ Introduce tu cookie primero", "red")
        return
    create_session(cookie)
    threading.Thread(target=lambda: (
        preload() and btn_unblock.config(state="normal")
    ), daemon=True).start()

def start_unblock():
    threading.Thread(target=unblock_all_thread, daemon=True).start()

def stop_unblock():
    global running
    running = False

root = tk.Tk()
root.title("Roblox Unblock All")
root.geometry("600x520")
root.configure(bg="#1e1e2e")
root.resizable(False, False)

BG = "#1e1e2e"
BG2 = "#2a2a3d"
ACCENT = "#7c6aff"
TEXT = "#cdd6f4"
GREEN = "#a6e3a1"
RED = "#f38ba8"
YELLOW = "#f9e2af"
CYAN = "#89dceb"
tk.Label(root, text="🔓 Roblox Unblock All", font=("Segoe UI", 16, "bold"),
         bg=BG, fg=ACCENT).pack(pady=(15, 5))
frame_cookie = tk.Frame(root, bg=BG)
frame_cookie.pack(fill="x", padx=20, pady=5)

tk.Label(frame_cookie, text="Cookie (.ROBLOSECURITY):", font=("Segoe UI", 9),
         bg=BG, fg=TEXT).pack(anchor="w")

entry_cookie = tk.Entry(frame_cookie, font=("Segoe UI", 9), bg=BG2, fg=TEXT,
                        insertbackground=TEXT, relief="flat", show="*")
entry_cookie.pack(fill="x", ipady=6, pady=(2, 0))
frame_btns = tk.Frame(root, bg=BG)
frame_btns.pack(fill="x", padx=20, pady=8)

btn_login = tk.Button(frame_btns, text="🔑 Iniciar sesión", font=("Segoe UI", 9, "bold"),
                      bg=ACCENT, fg="white", relief="flat", cursor="hand2",
                      padx=12, pady=6, command=login)
btn_login.pack(side="left", padx=(0, 8))

btn_unblock = tk.Button(frame_btns, text="🔓 Desbloquear todos", font=("Segoe UI", 9, "bold"),
                        bg="#45a049", fg="white", relief="flat", cursor="hand2",
                        padx=12, pady=6, command=start_unblock, state="disabled")
btn_unblock.pack(side="left", padx=(0, 8))

btn_stop = tk.Button(frame_btns, text="⛔ Detener", font=("Segoe UI", 9, "bold"),
                     bg="#c0392b", fg="white", relief="flat", cursor="hand2",
                     padx=12, pady=6, command=stop_unblock)
btn_stop.pack(side="left")

frame_progress = tk.Frame(root, bg=BG)
frame_progress.pack(fill="x", padx=20, pady=(0, 5))

style = ttk.Style()
style.theme_use("default")
style.configure("TProgressbar", troughcolor=BG2, background=ACCENT, thickness=14)

progress = ttk.Progressbar(frame_progress, style="TProgressbar", length=500, mode="determinate")
progress.pack(side="left", fill="x", expand=True)

progress_label = tk.Label(frame_progress, text="0/0", font=("Segoe UI", 8),
                          bg=BG, fg=TEXT, width=8)
progress_label.pack(side="left", padx=(6, 0))
tk.Label(root, text="Log:", font=("Segoe UI", 9), bg=BG, fg=TEXT).pack(anchor="w", padx=20)

text_area = scrolledtext.ScrolledText(root, font=("Consolas", 9), bg=BG2, fg=TEXT,
                                       relief="flat", state="disabled", height=18)
text_area.pack(fill="both", padx=20, pady=(2, 15), expand=True)
text_area.tag_config("green", foreground=GREEN)
text_area.tag_config("red", foreground=RED)
text_area.tag_config("yellow", foreground=YELLOW)
text_area.tag_config("cyan", foreground=CYAN)
text_area.tag_config("white", foreground=TEXT)

root.mainloop()