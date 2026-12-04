# -*- coding: utf-8 -*-
# C:\boatrace\UI\boatrace_gui.py

import tkinter as tk
import threading, subprocess, sys, sqlite3, signal, traceback, json, os, queue
from tkinter      import ttk, messagebox
from datetime     import datetime as dt, date, time, timedelta, timezone
from pathlib      import Path
from collections  import deque

import Dal as dal
from Custum_func   import cFr, cLbl, cBtn, cSrb
from player_picker import open_player_picker
from Screens       import RaceSelectScreen
from Screens       import DBOpsScreen, DBSchemScreen, DBQueryScreen
from Screens       import PlayerFavorScreen
from Screens       import AnalysisOddsScreen
from Window        import RaceWindow
from Window        import PlayerAnalysisWindow
from Window        import VenueAnalysisWindow, MotorAnalysisWindow

# ====================================================================

GUI, MUI, HNH, CBR     = "Yu Gothic UI", "Meiryo UI", "Helvetica Neue Heavy", "Cambria"
GR, SD, RD, RA, SK, BD = "groove", "solid", "ridge", "raised", "sunken", "bold"
ALL, CT                = "nsew", "center"

MAIN_BG = "#F0F4FA"
HDR_BG  = "#2B4A7A"
BTN_BG  = "#4A6A9A"
WHITE   = "#FFFFFF"
YELLOW1 = "#FFD700"
YELLOW2 = "#F1EE62"
GRAY1   = "#ECECEC"
GRAY2   = "#CFCFCF"
BLACK1  = "#000000"
BLACK2  = "#222222"
BLUE    = "#ff7474"
LIT_RED = "#ff5b5b"

HDR_B    = dict(bg=HDR_BG)
HDR_BF   = dict(bg=HDR_BG,  fg=WHITE)
BTN_BF   = dict(bg=BTN_BG,  fg=WHITE)
BTN_OFF  = dict(bg=BTN_BG,  fg=WHITE,  Bd=(3,RA))
BTN_OPT  = dict(bg=BTN_BG,  fg=WHITE,  Bd=(3,RA), font=(MUI,9,BD))
STAT_OPT = dict(bg=WHITE,   fg=BLACK1, Bd=(3,SK), font=(MUI,9))
GRY_OFF  = dict(bg=GRAY1,   fg=BLACK1, Bd=(1,RA))
YEL1_ON  = dict(bg=YELLOW1, fg=BLACK2, Bd=(1,GR))
YEL2_ON  = dict(bg=YELLOW2, fg=BLACK2, Bd=(1,SK))

DB_PATH       = r"C:\boatrace\boatrace.db"
DAILY_INSERT  = r"C:\boatrace\Import\Updata\daily_update.py"
SUMMARIZ      = r"C:\boatrace\UI\summarize_today.py"
ON_LAUNCH     = {"daily_update":True, "summarrizer":True}

# ===========  共通ヘルパー  ===========
def today_iso() -> str:

    JST = timezone(timedelta(hours=9))
    return dt.now(JST).date().strftime("%Y-%m-%d")

# ------------------
def to_str(x) -> str:

    if isinstance(x,  str): return x
    if isinstance(x, date): return x.strftime("%Y-%m-%d")

    raise ValueError("str conv error")

# ------------------
def to_date(x) -> date:

    if isinstance(x, date): return x
    if isinstance(x,  str): return date.fromisoformat(x)

    raise ValueError("date conv error")

#-----------------------------
def days_ago(d:str, range:int)-> str:

    d = to_date(d)

    return to_str(d -timedelta(days=range))

# ----------------------------
def wid_txt(s:str) -> str:

    hair = "\u200A" 
    return hair.join(list(s))

# ========================= 進行ダイアログ ===========================
class ProgressDialog(tk.Toplevel):

    def __init__(self, parent, title="処理中", message="しばらくお待ちください..."):
        super().__init__(parent)

        self.title(title)
        self.resizable(False, False)
        self.grab_set()
        self.transient(parent)
        self.protocol("WM_DELETE_WINDOW", self._disable_close)

        frm = ttk.Frame(self, padding=16)
        frm.pack(fill="both", expand=True)
        ttk.Label(frm, text=message, font=(GUI,11)).pack(pady=(2,8))
        self.pb = ttk.Progressbar(frm, mode="indeterminate", length=280)
        self.pb.pack(pady=6)
        self.pb.start(50)
        self.update_idletasks()
        self.update()

        x = parent.winfo_rootx() + (parent.winfo_width()  - self.winfo_width())  // 2
        y = parent.winfo_rooty() + (parent.winfo_height() - self.winfo_height()) // 2

        self.geometry(f"+{max(x, 0)}+{max(y, 0)}")

    # ----------------------------------
    def _disable_close(self): pass

# ==========================  App ルータ =============================
# --------------------------------------------------------------------
class App(tk.Tk):
    def __init__(self):
        super().__init__()

        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self.title("")
        self.resizable(False, False)
        self.configure(bg=MAIN_BG)

        self.summ_proc   = None
        self.summ_stop   = False
        self.summ_mute   = False
        self.ext_text    = None
        self.ext_visible = False
        self.log_buf     = deque(maxlen=5000)
        self.current     = None
        self.result      = {"finished":False, "ok":False, "err":None}
        self.contanr     = cFr(self, bg=MAIN_BG) ;self.contanr.pack(fill=tk.BOTH, expand=True)
        self.screens     = { "Main":        MainScreen(parent=self.contanr, app=self),
                              "DBO":       DBOpsScreen(parent=self.contanr, app=self),
                              "DBS":     DBSchemScreen(parent=self.contanr, app=self),
                              "DBQ":     DBQueryScreen(parent=self.contanr, app=self),
                              "RSS":  RaceSelectScreen(parent=self.contanr, app=self), 
                              "PFS": PlayerFavorScreen(parent=self.contanr, app=self),
                              "AOS":AnalysisOddsScreen(parent=self.contanr, app=self), }

        self.show_screen("Main")
        # ----------
        def start_summarizer():
            if ON_LAUNCH["summarrizer"]: self._start_summarizer()
        # ----------
        def poll():
            if self.result["finished"]:
                if not self.result["ok"]: messagebox.showerror(self.result["err"])
                dlg.destroy()
                start_summarizer()
                return
            self.after(100, poll)
        # ----------
        if ON_LAUNCH["daily_update"] and not self._ensure_programs():
            dlg = ProgressDialog(self, title="Loading...", message=f"{today_iso()} 日時更新中")
            threading.Thread(target=self._start_daily_update, daemon=True).start()
            poll()
        else: start_summarizer()

    # =========== Race_programs 確認 =============
    def _ensure_programs(self):

        row = dal.fetch_one("""
                  SELECT COUNT(1)
                    FROM Race_programs
                   WHERE date=?
                  """,
                  (today_iso(),) )

        return True if row and row[0] > 0 else False

    # ============== 日時更新 実行 ===============
    def _start_daily_update(self):

        cmd = [(sys.executable or "python"), DAILY_INSERT, "--background"]
        try:
            proc = subprocess.run( cmd, stdout=  subprocess.DEVNULL,
                                        stdin=   subprocess.DEVNULL,
                                        stderr=  subprocess.PIPE,
                                        timeout= 60,
                                        text=    True,
                                        check=   True,
                                        cwd=     str(Path(DAILY_INSERT).parent), )
            if proc.returncode == 0: self.result["ok"]  = True
            else: self.result["err"] = ("日時更新 実行エラー", f"rc =[{proc.returncode}]")

        except proc.CalledProcessError as e:
            self.result["err"] = ("日時更新 実行エラー", f"{e.stderr}")
        except proc.TimeoutExpired:
            self.result["err"] = ("日時更新 起動エラー", "timeout (60sec)")
        finally:
            self.result["finished"] = True

    # ============  サマライザー起動  ============
    def _start_summarizer(self):

        try:
            self.summ_stop = False
            self.summ_mute = False
            self.summ_proc = subprocess.Popen( [(sys.executable or "python"), SUMMARIZ],
                                                 cwd           = str(Path(SUMMARIZ).parent),
                                                 stdin         = subprocess.PIPE,
                                                 stdout        = subprocess.PIPE,
                                                 stderr        = subprocess.STDOUT,
                                                 text          = True,
                                                 bufsize       = 1,
                                                 creationflags = 0x00000200                  )

            self._send_summarizer_command({"stop":False, "mute":False})
            threading.Thread(target=self._reader_summarizer, daemon=True).start()
        except Exception as e:
            print("[WARN] summarize_today launch failed:", e)

    # --------------------------------------------
    def _send_summarizer_command(self, cmd:dict):

        if self.summ_proc:
            try:
                if self.summ_proc.stdin:
                    self.summ_proc.stdin.write(json.dumps(cmd, ensure_ascii=False) + "\n")
                    self.summ_proc.stdin.flush()
            except Exception as e:
                print(f"[WARN] _send_summarizer_command: {e}")

    # --------------------------------------------
    def _reader_summarizer(self):

        if self.summ_proc and self.summ_proc.stdout:
            try:
                for line in iter(self.summ_proc.stdout.readline, ''):
                    cleaned = line.rstrip("\n")
                    self.log_buf.append(cleaned)
                    if self.ext_visible:
                        self.after(0, lambda line=cleaned:self._append_ext_log(line))
            except Exception:
                pass
            finally:
                if self.summ_proc and self.summ_proc.stdout:
                    self.summ_proc.stdout.close()

    # --------------------------------------------
    def _append_ext_log(self, line:str):

        if self.ext_text and self.ext_visible:
            self.ext_text.insert("end", line + "\n")
            self.ext_text.see("end")

    # --------------------------------------------
    def _on_close(self):

        self.summ_stop = True
        self._send_summarizer_command({"stop":True})

        try: self.destroy()
        except Exception: pass

    # --------------------------------------------
    def show_screen(self, name:str):

        if self.current: self.current.pack_forget()

        screen = self.screens[name] ;screen.pack(fill=tk.BOTH, expand=True)
        self.current = screen

        if   name == "Main": self.geometry( "600x500+120+60")
        elif name == "DBO":  self.geometry("1800x1200")
        elif name == "DBS":  self.geometry("1300x900")
        elif name == "DBQ":  self.geometry("1350x900")
        elif name == "RSS":  self.geometry( "830x650+120+60")
        elif name == "PFS":  self.geometry("1220x1400+75+0")
        elif name == "AOS":  self.geometry("1150x1400+1295+0")
        else:                self.geometry( "600x500+90+0")

        if hasattr(screen, "on_show"):
            try: screen.on_show()
            except Exception as e: print("[WARN] on_show failed:", e)

    # ======== 出走表ウィンドウ ========
    def open_race_window(self, d_iso:str, venue_id:int, range_d:int, sub_window:bool,
                          race_no:int==1, grade:int=None ):

        try:
            win = RaceWindow(self, self, d_iso, venue_id, grade, race_no, range_d, sub_window)
            win.grab_set()
        except Exception as e:
            messagebox.showerror("ウィンドウ生成エラー", f"{e}\n\n{traceback.format_exc()}")

    # ======= 選手詳細ウィンドウ =======
    def open_p_analys(self, p_id:int, v:int=None, d:str=None, c:int=None):

        try:
            win = PlayerAnalysisWindow(self, p_id, v_id=v, d_iso=d, cou=c if c else 1)
            win.grab_set()
        except Exception as e:
            messagebox.showerror("ウィンドウ生成エラー", f"{e}\n\n{traceback.format_exc()}")

    # ====== 開催場詳細ウィンドウ ======
    def open_v_analys(self, venue_id, is_absent):

        try:
            win = VenueAnalysisWindow(self, venue_id, is_absent)
            win.grab_set()
        except Exception as e:
            messagebox.showerror("ウィンドウ生成エラー", f"{e}\n\n{traceback.format_exc()}")

    # ===== モーター詳細ウィンドウ =====
    def open_m_analys(self, m_no, d, v_id, upd_m):

        try:
            win = MotorAnalysisWindow(self, m_no, d, v_id, upd_m)
            win.grab_set()
        except Exception as e:
            messagebox.showerror("ウィンドウ生成エラー", f"{e}\n\n{traceback.format_exc()}")

# ========================== メイン画面 ==============================
# --------------------------------------------------------------------
class MainScreen(tk.Frame):

    def __init__(self, parent, app:App):
        super().__init__(parent)

        self.app           = app
        self.ext_container = None

        fr_main  = cFr(self,   W=600, H=500)

        fr_titl = cFr(fr_main, W=580, H= 30, **HDR_B)
        fr_panl = cFr(fr_main, W=580, H=150, Bd=(3,GR))
        fr_body = cFr(fr_main, W=580, H=260)

        fr_main._grid(R=0, C=0, px=10) ;fr_main.Pgate()
        fr_titl._grid(R=0, C=0, py=10) ;fr_titl.Pgate()
        fr_panl._grid(R=1, C=0       ) ;fr_panl.Pgate()
        fr_body._grid(R=2, C=0, py=5 ) ;fr_body.Pgate()

        fr_titl.Cconf(0, Min=460) ;fr_titl.Rconf(0, Min=30)
        fr_titl.Cconf(1, Min=120)

        fr_panl.Cconf(0, Min=110) ;fr_panl.Rconf(0, Min=30)
        fr_panl.Cconf(1, Min=180) ;fr_panl.Rconf(1, Min=40)
        fr_panl.Cconf(2, Min=140) ;fr_panl.Rconf(2, Min=40)
        fr_panl.Cconf(3, Min=120)

        fr_body.Rconf(0, W=1) ;fr_body.Cconf(0, W=1)
        fr_body.Rconf(1, W=1) ;fr_body.Cconf(1, W=1)
        fr_body.Rconf(2, W=1)

        cLbl(fr_titl,  text="  BoatRace GUI", font=(MUI,11,BD), **HDR_BF)._grid(R=0, C=0)
        cLbl(fr_titl,  text="MAIN MENU   ",   font=(GUI,10,BD), **HDR_BF)._grid(R=0, C=1)
        cLbl( fr_panl, text="ー Realtime summarizer ー", font=(GUI,10,BD), Anc="n"
             )._grid(R=0, C=1, Cspan=2, Stk="n")

        self.bt_boot = cBtn(fr_panl, text=" 停  止 ",  **BTN_OPT, Com=self._toggle_boot, Csr="hand2")
        self.bt_mute = cBtn(fr_panl, text="ﾓﾆﾀ-出力",  **BTN_OPT, Com=self._toggle_mute, Csr="hand2")
        self.bt_extn = cBtn(fr_panl, text="拡張ﾓﾆﾀ  表示 ", **BTN_OPT, Com=self._toggle_ext_monitor, Csr="hand2")
        lb_stat1     = cLbl(fr_panl, text="--",        **STAT_OPT, py=3)
        lb_stat2     = cLbl(fr_panl, text="--",        **STAT_OPT, py=3)

        self.bt_boot._grid(R=1, C=0, px=10, py=5)
        self.bt_mute._grid(R=2, C=0, px=10, py=5)
        lb_stat1._grid(    R=1, C=1, px=10, py=5)
        lb_stat2._grid(    R=2, C=1, px=10, py=5)
        self.bt_extn._grid(R=1, C=3, px=10, py=5)

        btn_dbo = cBtn(fr_body, text="Ｄ Ｂ  参 照", Com=lambda:app.show_screen("DBO"))
        btn_dbs = cBtn(fr_body, text="SCHEMA 編 集", Com=lambda:app.show_screen("DBS"))
        btn_dbq = cBtn(fr_body, text="対 戦  履 歴", Com=lambda:app.show_screen("AOS"))
        btn_rac = cBtn(fr_body, text="レース 選 択", Com=lambda:app.show_screen("RSS"))
        btn_plr = cBtn(fr_body, text="選 手  詳 細", Com=lambda a=self.app:open_player_picker(a))
        btn_fav = cBtn(fr_body, text="注 目  選 手", Com=lambda:app.show_screen("PFS"))

        btn_dbo._grid(R=0, C=0, Stk="N", ipy=15) ;btn_dbo._config(W=20, **BTN_OFF, Csr="hand2")
        btn_dbs._grid(R=1, C=0, Stk="N", ipy=15) ;btn_dbs._config(W=20, **BTN_OFF, Csr="hand2")
        btn_dbq._grid(R=2, C=0, Stk="N", ipy=15) ;btn_dbq._config(W=20, **BTN_OFF, Csr="hand2")
        btn_rac._grid(R=0, C=1, Stk="N", ipy=15) ;btn_rac._config(W=20, **BTN_OFF, Csr="hand2")
        btn_plr._grid(R=1, C=1, Stk="N", ipy=15) ;btn_plr._config(W=20, **BTN_OFF, Csr="hand2")
        btn_fav._grid(R=2, C=1, Stk="N", ipy=15) ;btn_fav._config(W=20, **BTN_OFF, Csr="hand2")

        self.lbl_monitor = [lb_stat1, lb_stat2]
        self.after(1200, self._update_state_monitor)

    #---------- 拡張 moni 表示/非表示 ------------
    def _toggle_ext_monitor(self):

        if self.ext_container and self.app.ext_visible:
            self._hide_ext_monitor()
            self.bt_extn.config(text="拡張ﾓﾆﾀ   表示 ") 
        else:
            self._show_ext_monitor()
            self.bt_extn.config(text="拡張ﾓﾆﾀ 非表示") 

    #------- サマライザ出力 ON/OFF (mute) --------
    def _toggle_mute(self):

        self.app.summ_mute = not self.app.summ_mute
        self.app._send_summarizer_command({"mute":self.app.summ_mute})
        self._update_state_monitor()

    #----------  サマライザ 起動/停止 ------------
    def _toggle_boot(self):

        if self.app.summ_proc:
            self.app.summ_stop = True
            self.app._send_summarizer_command({"stop":True})
        else:
            self.app.summ_stop = False
            self.app.summ_mute = False
            self.app._start_summarizer()

        self._poll_state_monitor()

    # --------------------------------------------
    def _poll_state_monitor(self):

        if self.app.summ_proc and self.app.summ_proc.poll():
            self.app.summ_proc = None
            self.app.summ_stop = False
        self._update_state_monitor()

        if self.app.summ_proc and self.app.summ_stop:
            self.after(1000, self._poll_state_monitor)

    # --------------------------------------------
    def _update_state_monitor(self):

        if self.app.summ_proc:
            txt1 = "停止要求中"      if self.app.summ_stop else "稼働中"
            opt1 = dict(bg="yellow") if self.app.summ_stop else dict(bg="#ceffd3")
            self.bt_boot.config(text="停 止")
        else:
            txt1 = "停止中"
            opt1 = dict(bg="#dedede", fg="black")
            self.bt_boot.config(text="起 動")

        txt2 = "ON" if not self.app.summ_mute else "OFF"
        opt2 = dict(bg="yellow") if txt2 == "OFF" else dict(bg="#ceffd3")

        self.lbl_monitor[0].config(text=f"{txt1}", **opt1, font=(MUI,9))
        self.lbl_monitor[1].config(text=f"{txt2}", **opt2, font=(MUI,9))

    # --------------------------------------------
    def _show_ext_monitor(self):

        if not self.ext_container:
            self.ext_container = cFr(self, W=550, H=500)
            self.ext_container._grid(R=0, C=1)
            self.ext_container.Pgate()

            frm = cFr(self.ext_container, W=530, H=480)
            sb  = cSrb(frm, orient="vertical")
            tx  = tk.Text(frm, wrap="none", font=(MUI,11), fg="white", bg="black")

            frm._grid(R=0, C=0, px=(0,10), py=(0,5)) ;frm.Pgate()
            tx.grid(row=0, column=0, sticky=ALL)
            sb.grid(row=0, column=1, sticky="ns")
            frm.Rconf(0, W=1) ;frm.Cconf(0, W=1)
            tx.configure(state="normal")
            tx.config(yscrollcommand=sb.set)
            sb.config(command=tx.yview)
            self.app.ext_text = tx

            try:
                if self.app.log_buf:
                    tx.insert("end", "\n".join(self.app.log_buf) + "\n")
                    tx.see("end")
            except Exception: pass

        else:
            self.ext_container._grid(R=0, C=1)
            self.ext_container.Pgate()

        self.app.ext_visible = True

        h = max(self.app.winfo_height(), 500)
        self.app.geometry(f"1150x{h}")

    # --------------------------------------------
    def _hide_ext_monitor(self):

        if self.ext_container:
            self.ext_container.pack_forget()

        self.app.ext_visible = False

        h = max(self.app.winfo_height(), 500)
        self.app.geometry(f"600x{h}")

# --------------------------------------------------------------------
if __name__ == "__main__":
    app = App()
    app.mainloop()