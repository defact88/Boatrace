# -*- coding: utf-8 -*-
# C:\boatrace\UI\Helpers\brouse_play.py"

import webbrowser, argparse, sys, subprocess, ctypes, time, pyautogui
import pygetwindow as gw
from ctypes   import wintypes
from datetime import datetime as dt, date, timedelta, timezone

FIREFOX_PATH = r"C:\Program Files\Mozilla Firefox\firefox.exe"

V_NAME  = [ "kiryu",       "toda",      "edogawa",  "heiwajima", "tamagawa", "hamanako",
            "gamagori",    "tokoname",  "tsu",      "mikuni",    "biwako",   "suminoe",
            "amagasaki",   "naruto",    "marugame", "kojima",    "miyajima", "tokuyama",
            "shimonoseki", "wakamatsu", "ashiya",   "fukuoka",   "karatsu",  "omura",    ]

X_SET   = [ -20, 20, -5,-50,-45, 60,
             76,-20, 10, 15,-25, 20, 
             20,  0, 20, 50, 20,-10,
            -20, 10,-35,-60, 20, 20, ]

X_SET2  = [   5, 20,-10,  0, 20, 28,
             38, 18,  0, 35, 15, 28, 
             28, 25,-15, 50, 20, 35,
             28, 25, 15, 15, 28, 25, ]

HWND_TOPMOST   = -1
HWND_NOTOPMOST = -2
SWP_NOSIZE     = 0x0001
SWP_NOMOVE     = 0x0002
SWP_NOACTIVATE = 0x0010

user32 = ctypes.windll.user32
user32.SetWindowPos.argtypes = [ wintypes.HWND,
                                 wintypes.HWND,
                                 ctypes.c_int,
                                 ctypes.c_int,
                                 ctypes.c_int,
                                 ctypes.c_int,
                                 wintypes.UINT, ]
user32.SetWindowPos.restype = wintypes.BOOL

#-----------------------------
def str_date(d:str):

    d = date.fromisoformat(d)

    return d.strftime("%Y%m%d")
#-----------------------------
def set_window_topmost(hwnd:int, topmost:bool=True) -> bool:

    insert_after = HWND_TOPMOST if topmost else HWND_NOTOPMOST
    flags        = SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE

    return bool(user32.SetWindowPos(hwnd, insert_after, 0, 0, 0, 0, flags))
#-----------------------------
def close_old_windows():

    try:
        old_windows = gw.getWindowsWithTitle('Player')
        for w in old_windows:
            title = getattr(w, "title", "") or ""
            hwnd  = int(getattr(w, "_hWnd", 0) or 0)
            if hwnd and "GOM" not in title.upper():
                w.close()
            if old_windows:
                time.sleep(0.2)
    except Exception:
        pass
#-----------------------------
def get_window():

    hwnd = 0
    for _ in range(5):
        windows = gw.getWindowsWithTitle('Player')
        if windows:
            win   = windows[0]
            title = getattr(win, "title", "") or ""
            hwnd  = int(getattr(win, "_hWnd", 0) or 0)
            if hwnd and "GOM" not in title.upper():
                break
        time.sleep(0.3)
    user32.MoveWindow(hwnd, 1296, 0, 1271, 748, True)
    win.activate()
    set_window_topmost(hwnd, topmost=True)

    return win
#=====================================================================
def brouse_live(date_iso:str, v_id:int):

    close_old_windows()

    date_str     = str_date(date_iso)
    stadium      = f"{v_id:02d}{V_NAME[v_id-1]}"

    url = ( f"https://front.player.boatrace-cdn.jp/player/live?"
            f"service=boatcast&stadium={stadium}&sourceType=mix&"
            f"dvr=1&audioMode=0&autoplay=1&bitrate=high"           )

    cmd = [FIREFOX_PATH, "-P", "boatrace", "-no-remote", "-new-window", url]

    subprocess.Popen(cmd, shell=False)

    win   = get_window()
    x, y  = pyautogui.position()
    bar_x = win.left +int(win.width *0.38) +X_SET[v_id-1]
    bar_y = win.bottom -55

    time.sleep(0.4)
    pyautogui.click(win.left+112, win.bottom-100)
    time.sleep(0.5)
    pyautogui.click(win.left+112, win.bottom-35)
    pyautogui.moveTo(x, y)

#=====================================================================
def brouse_replay(date_iso:str, v_id:int, race_no:int):

    close_old_windows()

    date_str     = str_date(date_iso)
    stadium      = f"{v_id:02d}{V_NAME[v_id-1]}"
    race_number  = f"{int(race_no):02d}"

    url = ( f"https://front.player.boatrace-cdn.jp/player/vod?"
            f"service=boatcast&stadium={stadium}&raceType=race&"
            f"raceDate={date_str}&raceNumber={race_number}&autoplay=1&bitrate=high" )

    cmd = [FIREFOX_PATH, "-P", "boatrace", "-no-remote", "-new-window", url]

    subprocess.Popen(cmd, shell=False)

    win   = get_window()
    x, y  = pyautogui.position()
    bar_x = win.left +int(win.width * 0.38) +X_SET[v_id-1]
    bar_y = win.bottom -55

    time.sleep(0.4)
    pyautogui.click(bar_x, bar_y-100)
    time.sleep(0.5)
    pyautogui.click(bar_x, bar_y)
    pyautogui.click(bar_x, bar_y)
    time.sleep(0.2)
    pyautogui.click(win.left+112, win.bottom-35)
    pyautogui.moveTo(x, y)

#=====================================================================
def brouse_tenji(date_iso:str, v_id:int, race_no:int):

    close_old_windows()

    date_str     = str_date(date_iso)
    stadium      = f"{v_id:02d}{V_NAME[v_id-1]}"
    race_number  = f"{int(race_no):02d}"

    url = ( f"https://front.player.boatrace-cdn.jp/player/vod?"
            f"service=boatcast&stadium={stadium}&raceType=exhibition&"
            f"raceDate={date_str}&raceNumber={race_number}&autoplay=1&bitrate=high" )

    cmd = [FIREFOX_PATH, "-P", "boatrace", "-no-remote", "-new-window", url]

    subprocess.Popen(cmd, shell=False)

    win   = get_window()
    x, y  = pyautogui.position()
    bar_x = win.left +int(win.width *0.28) +X_SET2[v_id-1]
    bar_y = win.bottom -55

    time.sleep(0.4)
    pyautogui.click(bar_x, bar_y-100)
    time.sleep(0.5)
    pyautogui.click(bar_x, bar_y)
    pyautogui.click(bar_x, bar_y)
    time.sleep(0.2)
    pyautogui.click(win.left+114, win.bottom-35)
    pyautogui.moveTo(x, y)

#=====================================================================
def main():

    p = argparse.ArgumentParser()
    p.add_argument("--date",     type=str, required=True,  help="対象日(YYYY-MM-DD)")
    p.add_argument("--venue_id", type=int, required=True,  help="場コード")
    p.add_argument("--race_no",  type=int, required=True,  help="レースNo")
    args  = p.parse_args()

    brouse_live(args.date, args.venue_id)

#=====================================================================
if __name__ == "__main__":
    sys.exit(main())