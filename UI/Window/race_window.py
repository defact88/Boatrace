# -*- coding: utf-8 -*-
# C:\boatrace\UI\Window\race_window.py

import tkinter as tk
import subprocess, sys, json, calendar, time, threading
from tkinter  import messagebox
from datetime import datetime as dt, date, timedelta, timezone
from pathlib  import Path

import Dal as dal
from Window           import PlayerAnalysisWindow
from queries          import Query
from Custum_func      import cFr, cLbl, cBtn
from Custum_object    import CstmDict
from placeholder      import build_main_placeholder, build_sub_placeholder
from build_rows       import query_program, make_rows, make_sub_rows
from build_series_idx import update_series_idx, build_day_lbl
from center_widgets   import framing_center_widgets
from widgets          import ( framing_graph, framing_figure, framing_weather,
                               reset_absent_bg, apply_absent_bg, set_player_image, )
from brouse_play      import brouse_live, brouse_replay, brouse_tenji
from color_picker     import MyColor ##
# ====================================================================
APP_TITLE = ""

ODDS_WINDOW = r"C:\boatrace\UI\odds_window.py"
RSLT_WINDOW = r"C:\boatrace\UI\results_window.py"

GUI, MUI, HNH, CBR = "Yu Gothic UI", "Meiryo UI", "Helvetica Neue Heavy", "Cambria"
GR, SD, RD, RA, SK = "groove", "solid", "ridge", "raised", "sunken"
ALL, CT ,BD        = "nsew", "center", "bold"

VENUES     = [ "桐生", "戸田", "江戸川", "平和島", "多摩川", "浜名湖", "蒲郡", "常滑",
                "津",  "三国", "びわこ", "住之江",  "尼崎",   "鳴門",  "丸亀", "児島",
               "宮島", "徳山",  "下関",   "若松",   "芦屋",   "福岡",  "唐津", "大村", ]

GRADE_IDX  = { 0:"一般", 1:"G3", 2:"G2", 3:"G1", 4:"PG1", 5:"SG" }

CORE_PARTS = ("プロペラ","ピストン×１","ピストン×２","キャリボ","シャフト","ギヤ","シリンダ")

PARTS      = { "ピストン×１":"ピストン×１","ピストン×２":"ピストン×２",
               "リング×１":"リング×１","リング×２":"リング×２",
               "リング×３":"リング×３","リング×４":"リング×４",
               "電気":"電気一式",  "キャブ":"キャブレター", "プロペラ":"プロペラ",
               "シリンダ":"シリンダ", "シャフト":"クランクシャフト", "ギヤ":"ギヤケース",
               "キャリボ":"キャリアボデー"                                                }

#"SystemButtonFace"

MAIN_BG = "#F0F4FA"
HDR_BG  = "#2B4A7A"
BTN_BG  = "#4A6A9A"
WHITE   = "#FFFFFF"
WHITE2  = "#ececec"
YELL1   = "#FFD700"
YELL2   = "#F1EE62"
GRAY1   = "#ECECEC"
GRAY2   = "#CFCFCF"
BLACK1  = "#000000"
BLACK2  = "#222222"
BLUE    = "#0001da"
LIT_RED = "#ff5b5b"
PURPLE  = "#b050d0"
RED     = "#ED0000"

HDR_B   = dict(bg=HDR_BG)
HDR_BF  = dict(bg=HDR_BG, fg=WHITE)
BTN_BF  = dict(bg=BTN_BG, fg=WHITE)
BTN_OFF = dict(bg=BTN_BG, fg=WHITE,  Bd=(1,RA))
GRY_OFF = dict(bg=GRAY1,  fg=BLACK1, Bd=(1,RA))
SUB_OFF = dict(bg=WHITE2, fg=BLACK1, Bd=(1,RA))
YEL1_ON = dict(bg=YELL1,  fg=BLACK2, Bd=(1,GR))
YEL2_ON = dict(bg=YELL2,  fg=BLACK2, Bd=(1,SK))
BROUSE  = dict(bg=PURPLE, fg=WHITE,  Bd=(1,RA))

FRM_COLOR = { 1: dict(bg="#FFFFFF", fg="#000000"),
              2: dict(bg="#000000", fg="#FFFFFF"),
              3: dict(bg="#D40000", fg="#FFFFFF"),
              4: dict(bg="#0066CC", fg="#FFFFFF"),
              5: dict(bg="#FFD400", fg="#000000"),
              6: dict(bg="#008A2E", fg="#FFFFFF"), }

CLS_COLOR = { "A1": dict(fill="#1378FF"),
              "A2": dict(fill="#00A00D"),
              "B1": dict(fill="#a7a7a7"),
              "B2": dict(fill="#b20000"), }

FAULT_OPT = { 0:{"font":(MUI, 8   ),"fg":"black"},
              1:{"font":(MUI, 9,BD),"fg":"red"  }, 
              2:{"font":(MUI, 9,BD),"fg":"red"  }, 
              3:{"font":(MUI, 9,BD),"fg":"red"  }, } 

MOTOR_OPT = [ ( lambda v1,v2: (v1 == 1 and v2 >= 20.0) or
                              (v1 == 1 and v2 >= 60.0), dict(fg="blue")  ),
              ( lambda v1,v2: (v1 == 3 and v2 <  10.0) or
                              (v1 == 3 and v2 <  40.0), dict(fg="#DF0000")   ),
              ( lambda v1,v2: True,                     dict(fg="black") )  ]

ST_OPT    = [ (lambda v: v =="",    dict(font=(MUI,8,BD), fg="black")),
              (lambda v: v >= 0.2,  dict(font=(MUI,8,BD), fg="blue")),
              (lambda v: v <= 0.12, dict(font=(MUI,8,BD), fg=RED)),
              (lambda v: True,      dict(font=(MUI,8,BD), fg="black"))    ]

RATE_OPT  = [ ( lambda v1,v2,v3: (v1 == 1 and 33.0 +v3 <= v2) or
                                 (v1 == 2 and 55.0 +v3 <= v2) or
                                 (v1 == 3 and 70.0 +v3 <= v2),
                                 dict(font=(MUI,8,BD), fg="#0014ff") ),
              ( lambda v1,v2,v3: (v1 == 1 and  5.0 -v3 >= v2) or
                                 (v1 == 2 and 15.0 -v3 >= v2) or
                                 (v1 == 3 and 20.0 -v3 >= v2),
                                 dict(font=(MUI,8,BD), fg=RED) ),
              ( lambda v1,v2,v3: True,
                                 dict(font=(MUI,8,BD), fg="black")   )  ]

WKG_OPT  = [( lambda v: 51.5 <= v <= 52.5, dict(fill="blue",  font=(MUI,8))   ),
            ( lambda v: 54.0 <= v <  56.0, dict(fill=RED,     font=(MUI,8))   ),
            ( lambda v: 56.0 <= v,         dict(fill="red",   font=(MUI,8,BD))),
            ( lambda v: True,              dict(fill="black", font=(MUI,8))   ), ]

VAVE_OPT = [( lambda v1,v2,v3: v1 >= 25 and v2 / v3 >= 1.10,
               dict(fill="#8fe9ff", font=(MUI,8,BD))           ),
            ( lambda v1,v2,v3: v1 >= 25 and v2 / v3 <= 0.90,
               dict(fill ="yellow", font=(MUI,8,BD))           ),
            ( lambda v1,v2,v3: True,
               dict(fill="white",   font=(MUI,8,BD))           ), ]

# ===========  共通ヘルパー  ===========
def get_opt(style:list, v:tuple):

    for conditions, opt in style:
        if conditions(*v): return opt
# ------------------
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
def w_txt(s:str) -> str:

    hair = "\u200A" 
    return hair.join(list(str(s)))

# =====================   出走表ウィンドウ  ==========================
# --------------------------------------------------------------------
class RaceWindow(tk.Toplevel):

    def __init__( self, parent, app, d_iso:str, venue_id:int, grade=None,
                  race_no:int=1, range_d:int=270, sub_window:bool=False ):
        super().__init__(parent)

        self.geometry("1220x1400+75+0")
        self.resizable(False, False)
        self.protocol("WM_DELETE_WINDOW", self._on_rw_close)

        self.app           = app
        self.parent        = parent
        self.date          = d_iso
        self.venue_id      = venue_id
        self.race_no       = race_no
        self.date_to       = d_iso
        self.date_from     = days_ago(d_iso, range_d)
        self.vrange_d      = 1100
        self.last_date     = None
        self.last_race     = None
        self.wdgt_no       = 1
        self.cw_display    = 0
        self.sub_window    = [sub_window, 0]
        self.frame_order   = [1,2,3,4,5,6]
        self.entry_rows    = []
        self.entry_prg     = {}
        self.clock_id      = None
        self.is_absent     = []
        self.bg            = MyColor("white") ##
        self.fg            = MyColor("black") ##
        self.flying        = False
        self.not_flying    = False
        self.exclude_edo   = True if venue_id != 3 else False
        self.exclude_gen   = True if grade in (5,4,3,2) else False
        self.on_mark       = 0
        self.s_lane        = 0
        self.disp_oriten   = False
        self.disp_result   = False
        self.lane_managers = {}
        self.odds_proc     = CstmDict(proc=None, state=None)
        self.rslt_proc     = CstmDict(proc=None, state=None)
        self.overall       = {}

        if sub_window: self._start_odds_proc()

        root  = cFr(self, W=1220, H=1400, px=10) ;root._grid(R=0, C=0) ;root.Pgate()
        top   = cFr(root, W=1200, H=  60)         ;top._grid(R=0, C=0)  ;top.Pgate()
        # Header =============
        hedr1 = cFr(top, W=360, H=30, **HDR_B) ;hedr1._grid(R=0, C=0) ;hedr1.Pgate()
        hedr2 = cFr(top, W=360, H=30, **HDR_B) ;hedr2._grid(R=1, C=0) ;hedr2.Pgate()

        btns1 = cFr(top, W=655, H=30, **HDR_B) ;btns1._grid(R=0, C=1) ;btns1.Pgate()
        btns2 = cFr(top, W=655, H=30, **HDR_B) ;btns2._grid(R=1, C=1) ;btns2.Pgate()

        btns3 = cFr(top, W=185, H=60, **HDR_B) ;btns3._grid(R=0, C=2, Rspan=2) ;btns3.Pgate()

        hedr1.Cconf(0, Min= 40) ;hedr1.Rconf(0, Min=30)
        hedr1.Cconf(1, Min=265) ;hedr1.Rconf(1, Min=30)
        hedr1.Cconf(2, Min= 55)
        hedr2.Cconf(0, Min= 70) ;hedr2.Rconf(0, Min=30)
        hedr2.Cconf(1, Min= 60) ;hedr2.Rconf(1, Min=30)
        hedr2.Cconf(2, Min=125)
        hedr2.Cconf(3, Min=105)
        btns3.Cconf(0, Min= 55) ;btns3.Rconf(0, Min=30)
        btns3.Cconf(1, Min= 60) ;btns3.Rconf(1, Min=30)
        btns3.Cconf(2, Min= 70)

        self.lb_1A = cLbl(hedr1, font=(MUI,9,BD), **HDR_BF); self.lb_1A._grid(R=0, C=0, py=(5,0))
        self.lb_1B = cLbl(hedr1, font=(MUI,9,BD), **HDR_BF); self.lb_1B._grid(R=0, C=1, py=(5,0))
        self.lb_1C = cLbl(hedr1, font=(MUI,9,BD), **HDR_BF); self.lb_1C._grid(R=0, C=2, py=(5,0))
        self.lb_2A = cLbl(hedr2, font=(MUI,9),    **HDR_BF); self.lb_2A._grid(R=0, C=0, py=(0,3))
        self.lb_2B = cLbl(hedr2, font=(MUI,9,BD), **HDR_BF); self.lb_2B._grid(R=0, C=1, py=(0,2))
        self.lb_2C = cLbl(hedr2, font=(MUI,9,BD), **HDR_BF); self.lb_2C._grid(R=0, C=2, py=(0,3))
        self.lb_2D = cLbl(hedr2, font=(MUI,9,BD), **HDR_BF); self.lb_2D._grid(R=0, C=3, py=(0,3))

        self._mk_day_buttons (btns1)
        self._mk_race_buttons(btns2)

        opt = YEL2_ON if self.sub_window[0] else GRY_OFF

        self.bt_play_tenji = cBtn( btns3, W=7, text="展示Ｒep",      font=(MUI,7,BD), px=2,
                                   **BROUSE, Com=lambda:self._go_tenji()                    )
        self.bt_play_reply = cBtn( btns3, W=7, text="Ｒｅplay",      font=(MUI,7,BD), px=2,
                                   **BROUSE, Com=lambda:self._go_replay()                   )
        self.bt_play_live  = cBtn( btns3, W=7, text=" Lⅰｖｅ",      font=(MUI,7,BD), px=2,
                                   **BROUSE, Com=lambda:brouse_live(d_iso, venue_id)        )
        self.bt_change_sub = cBtn( btns3, W=8, text=" SUB 切替 ",    font=(MUI,7,BD), px=3,
                                   **BTN_OFF, Com=lambda:self._change_sub_window()          )
        self.bt_toggle_sub = cBtn( btns3, W=8, text=w_txt(" ODDS "), font=(MUI,7),    px=3,
                                   **opt, Com=lambda:self._toggle_sub_window()              )

        self.bt_play_tenji._grid(R=0, C=0, py=(3,0), Stk="w")
        self.bt_play_reply._grid(R=0, C=1, py=(3,0), Stk="w")
        self.bt_play_live._grid( R=1, C=1, py=(0,2), Stk="w")
        self.bt_change_sub._grid(R=0, C=2, py=(3,0), px=(0,4), Stk="e")
        self.bt_toggle_sub._grid(R=1, C=2, py=(0,2), px=(0,4), Stk="e")

        # Body(Main/Sub)======
        body = cFr(root, W=1200, H=1340); body._grid(R=1, C=0, Cspan=2); body.Pgate()

        self.frm_main = cFr(body, W=1200, H=1002)
        self.frm_sub  = cFr(body, W=1200, H= 318)

        self.frm_main._grid(R=0, C=0, py=(3, 0)) ;self.frm_main.Pgate()
        self.frm_sub._grid (R=1, C=0, py=(3,10)) ;self.frm_sub.Pgate()

        self.widgets_main: dict[int, dict[str, tk.Widget]] = {}
        self.widgets_sub:  dict[int, dict[str, tk.Widget]] = {}
        self.widgets_idx:  dict[int, dict[str, tk.Widget]] = {}

        build_main_placeholder(self, self.frm_main)
        build_sub_placeholder (self, self.frm_sub)

        # 初期表示更新
        self._reload_for(self.date, self.venue_id, self.race_no)
        self.bind_all("<Button-4>", self._assaign_button)

    #----------------- 日程切替 ボタン ---------------------
    def _mk_day_buttons(self, fr:tk.Frame):

        for child in fr.winfo_children(): child.destroy()

        self.day_btns = {}
        labels, _     = build_day_lbl(self.date, self.venue_id)

        for col, info in enumerate(labels):
            if not info["visible"]: continue

            d = info["date"]
            if   info["day_no"] == 1: txt = "初 日"
            elif info["final_day"]:   txt = "最終日"
            else:                     txt = f"{info['day_no']}日目"

            btn = cBtn( fr, W=8, text=txt, font=(GUI,8,BD),
                        Com=lambda d=d:self._reload_for(d, self.venue_id, 1) )
            btn._grid(R=0, C=col, px=2, py=(5,1))
            self.day_btns[d] = btn

            if col >= 9: break

    #----------------- レース切替ボタン --------------------
    def _mk_race_buttons(self, fr:tk.Frame):

        for child in fr.winfo_children(): child.destroy()

        self.race_btns = {}
        for r in range(1,13):
            btn = cBtn( fr, W=7, text=f"{r} R", font=(GUI,8,BD),
                          Com=lambda r=r:self._reload_for(self.date, self.venue_id, r) )
            btn._grid(R=0, C=r-1, px=2, py=(1,0))
            self.race_btns[r] = btn

    # ----------------------------------
    def _highright_D_btn(self, d_iso:str):

        for key, btn in self.day_btns.items():
            if key == d_iso: btn._config(**YEL1_ON)
            else:            btn._config(**BTN_OFF)
    # ----------------------------------
    def _highright_R_btn(self, race:int):
    
        for key, btn in self.race_btns.items():
            if race == key: btn._config(**YEL1_ON)
            else:         btn._config(**BTN_OFF)
    # ----------------------------------
    def _assaign_button(self, event):

        self._reload_for(self.last_date, self.venue_id, self.last_race)

    #------------------ オッズ/結果 切替 -------------------
    def _change_sub_window(self):

        self.sub_window[1] = not self.sub_window[1]

        if self.sub_window[1] == 0:
            self.bt_toggle_sub.config(text=" ОＤＤＳ ")
            if self.sub_window[0]:
                self._send_results_command("withdraw")
                self._send_odds_command("deiconify")
        else:
            self.bt_toggle_sub.config(text=" Ｒesults ")
            if self.sub_window[0]:
                self._send_odds_command("withdraw")
                self._send_results_command("deiconify")

    #---------------- サブ 表示/非表示 切替 ----------------
    def _toggle_sub_window(self):

        self.sub_window[0] = not self.sub_window[0]

        if self.sub_window[0]:
            self.bt_toggle_sub._config(**YEL2_ON)
            if self.sub_window[1] == 0:
                self._send_odds_command("deiconify")
            else:
                self._send_results_command("deiconify")
        else:
            self.bt_toggle_sub._config(**SUB_OFF)
            if self.sub_window[1] == 0:
                self._send_odds_command("withdraw")
            else:
                self._send_results_command("withdraw")

    #------------ odds subprocess コマンド送信 -------------
    def _send_odds_command(self, command:str=None):

        if not self.odds_proc["proc"]:
            _cmd = [ sys.executable, ODDS_WINDOW, "--date", self.date,
                     "--venue", str(self.venue_id), "--race", str(self.race_no),  ]
            try:
                self.odds_proc["proc"] = subprocess.Popen( _cmd, text=True, bufsize=1,
                                                                stdin=subprocess.PIPE,
                                                               stdout=subprocess.PIPE,
                                                             creationflags=0x00000200, )
                threading.Thread(target=self._reader_odds_stdout, daemon=True).start()

            except Exception as e:
                messagebox.showerror("odds_window 起動エラー", str(e))

        cmd = dict(date=self.date, venue=self.venue_id, race=self.race_no, state=command)
        try:
            self.odds_proc[0].stdin.write(json.dumps(cmd, ensure_ascii=False) + "\n")
            self.odds_proc[0].stdin.flush()
        except Exception as e:
            print(f"[WARN] _send_odds_command: {e}")

    #---------- results subprocess コマンド送信 ------------
    def _send_results_command(self, command:str=None):

        if not self.rslt_proc["proc"]:
            _cmd = [sys.executable, RSLT_WINDOW, "--date", self.date, "--venue", str(self.venue_id),]
            try:
                self.rslt_proc["proc"] = subprocess.Popen( _cmd, text=True, bufsize=1,
                                                                stdin=subprocess.PIPE,
                                                               stdout=subprocess.PIPE,
                                                             creationflags=0x00000200, )
            except Exception as e:
                messagebox.showerror("results_window 起動エラー", str(e))

        cmd = dict(date=self.date, venue=self.venue_id, state=command)
        try:
            self.rslt_proc[0].stdin.write(json.dumps(cmd, ensure_ascii=False) + "\n")
            self.rslt_proc[0].stdin.flush()
        except Exception as e:
            print(f"[WARN] _send_results_command: {e}")

    #--------------- 次Raceﾎﾞﾀﾝ ハイライト ---------------
    def _highlight_next_race(self):

        row = dal.fetch_one(f"""
                  SELECT MIN( CASE WHEN deadline_vote > datetime('now', 'localtime')
                                   THEN race_no ELSE NULL END ) as next
                    FROM Race_programs
                   WHERE     date=?
                     AND venue_id=?
                  """,
                  (self.date, self.venue_id,) )
        if row:
            for key, btn in self.race_btns.items():
                if key != self.race_no:
                    if row[0] == key: btn._config(bg="#0D7DDA")
                    else:             btn._config(bg=BTN_BG)

    #-------------------- 並び変更API ----------------------
    def _frame_at_lane(self, lane:int, frame_no:int, update:bool=True):

        if lane not in (1,2,3,4,5,6) or frame_no not in (1,2,3,4,5,6): return

        src_idx = self.frame_order.index(frame_no)
        dst_idx = lane -1
        self.frame_order.pop(src_idx)
        self.frame_order.insert(dst_idx, frame_no)

        if update: 
            self._update_main_entries()
            update_series_idx(self, self.date, self.venue_id, self.race_no)
            self._update_sub_entries()

    #--------------- 表示/更新 エントリー ------------------
    def _reload_for(self, d_iso:str, venue_id:int, race_no:int, result:bool=False):

        self._highright_D_btn(d_iso)
        self._highright_R_btn(race_no)
        self.last_date   = self.date
        self.last_race   = self.race_no
        self.date        = d_iso
        self.race_no     = race_no
        self.venue_id    = venue_id
        self.frame_order = [1, 2, 3, 4, 5, 6]
        self.s_lane      = 0
        self._config_graph_btn()
        if self.is_absent: reset_absent_bg(self)

        for ln, m in self.lane_managers.items():
            m.reset_state(ln)

        if self.clock_id:
            self.after_cancel(self.clock_id)
            self.clock_id = None

        if self.odds_proc[0] and not result: self._send_odds_command()
        if self.rslt_proc[0]:                self._send_results_command()

        self._update_header()
        self._update_main_entries()
        update_series_idx(self, self.date, self.venue_id, self.race_no)
        self._update_sub_entries(result=result)

    #----------------- Header 表示/更新 --------------------
    def _update_header(self):

        self.entry_prg = query_program(self)
        prg            = self.entry_prg
        d              = to_date(prg['date'])

        self.lb_1A.config(text=f"     {GRADE_IDX[prg['grade']]}" if prg["grade"] != 0 else "")
        self.lb_1B.config(text=f"{prg['series_title']}")
        self.lb_1C.config(text=f"{prg['day_no']}日目   ")
        self.lb_2A.config(text=f"  {d.month} 月 {d.day} 日")
        self.lb_2B.config(text=f"  {prg['vname']}")
        self.lb_2C.config(text=f"{prg['race_title'].strip()}")
        self.lb_2D.config(text=f"締切  {prg['deadline'].strftime('%H：%M')}")

        self._highlight_next_race()

    #-------------- widgets_Main 表示/更新 -----------------
    def _update_main_entries(self):
        #-------
        def open_p_analys(p_id, v, d, c):
             win = PlayerAnalysisWindow(self, p_id, v_id=v, d_iso=d, cou=c)
             win.grab_set()
        #-------
        self.entry_rows, self.data_rows = make_rows(self)
        self.overall   = self._fetch_overall()
        self.is_absent = []
        for frn in reversed(range(1, 7)):
             if self.entry_rows[frn]["absn"]:
                 self._frame_at_lane(6-len(self.is_absent), frn, update=False)
                 self.is_absent.append(frn)

        for lane in range(1, 7):

            wdg_m     = self.widgets_main[lane]
            wdg_s     = self.widgets_sub[lane]
            frn       = self.frame_order[lane-1]
            row       = self.entry_rows[frn]
            d_row     = self.data_rows[frn]

            home      = bool(self.entry_prg['h_reg'] == row['rgns'])
            regn_opt  = dict(font=(MUI,9,BD), fill="blue") if home else dict(font=(MUI,9))
            flyg_opt  = FAULT_OPT[row['flyg']]
            late_opt  = FAULT_OPT[row['late']]
            stav_opt  = get_opt(ST_OPT, (float(row["stav"]),))
            add       = -8.0 if self.exclude_gen else 0
            rate1_opt = get_opt(RATE_OPT,(1, row["rate1"], add))
            rate2_opt = get_opt(RATE_OPT,(2, row["rate2"], add))
            rate3_opt = get_opt(RATE_OPT,(3, row["rate3"], add))
            m_r1_opt  = get_opt(MOTOR_OPT,(1, row['mo_av']['rate1']))
            m_r3_opt  = get_opt(MOTOR_OPT,(3, row['mo_av']['rate3']))
            pnlty_opt = dict(fg=RED) if row['p_rate'] >=0.50 else dict(fg="black")
            wkg_opt   = get_opt(WKG_OPT,(row["wkg"],))
            vave_opt  = get_opt(VAVE_OPT,(row["v_cnt"],float(row["v_ave"]),float(row["scav"])))
            vcnt_opt  = dict(fill="yellow") if row['v_cnt'] < 10 else dict(fill="white")
            fill      = "white" if float(row["scav"]) < 6.50 else "#8fe9ff"
            f_l       = int(row["flyg"] or 0) +int(row["late"] or 0)
            cnt       = f" / {row['cnt'][lane]:2}" if frn not in self.is_absent else ""
            cnt_opt   = dict(fg="#FFFA00" if row["cnt"][lane] < 10 else "white")
            bg        = GRAY2 if frn in self.is_absent else "white"

            wdg_m["frno" ].config(text= str(frn),             **FRM_COLOR[frn])
            wdg_m["name" ].config(text= f"{row['name']}"                      )
            wdg_m["rate1"].config(text= w_txt(f"{row['rate1']:.1f}"),     **rate1_opt)
            wdg_m["rate2"].config(text= w_txt(f"{row['rate2']:.1f}"),     **rate2_opt)
            wdg_m["rate3"].config(text= w_txt(f"{row['rate3']:.1f}"),     **rate3_opt)
            wdg_m["late" ].config(text= f"L{row['late']}",         **late_opt )
            wdg_m["flyg" ].config(text= f"F{row['flyg']}",         **flyg_opt )
            wdg_m["stav" ].config(text= f"{w_txt(row['stav'])}",   **stav_opt )
            wdg_m["mo_r1"].config(text= w_txt(row['mo_av']['rate1']),**m_r1_opt )
            wdg_m["mo_r2"].config(text= w_txt(row['mo_av']['rate2'])            )
            wdg_m["mo_r3"].config(text= w_txt(row['mo_av']['rate3']),**m_r3_opt )
            wdg_m["bo_av"].config(text= row['bo_av']                            )
            wdg_m["pnlty"].config(text= w_txt(row['p_rate']),  **pnlty_opt      )
            set_player_image(wdg_m["photo"], row.get("pid"), (112, 160))

            wdg_m["cv1"].delete("all") ;wdg_m["cv2"].delete("all") ;wdg_m["cv3"].delete("all")
            wdg_m["cv1"].create_rectangle(3, 21, 33, 25, width=0, **CLS_COLOR[row["clss"]])
            wdg_m["cv1"]._crtxt( 18, 13, text=row["clss" ],       font=(CBR,12,BD), fill="white")
            wdg_m["cv1"]._crtxt( 65, 15, text=w_txt(row["scav"]), font=(MUI,9,BD), fill=fill)
            wdg_m["cv1"]._crtxt(132, 15, text=row["v_ave"],      **vave_opt)
            wdg_m["cv1"]._crtxt(163, 17, text=f"/ {row["v_cnt"]}",font=(GUI,9,BD), **vcnt_opt)
            wdg_m["cv2"]._crtxt( 23, 16, text=row["regp" ],       font=(MUI,9), fill="black")
            wdg_m["cv2"]._crtxt( 89, 16, text=w_txt(row["pid"]),  font=(MUI,9), fill="black")
            wdg_m["cv2"]._crtxt(156, 15, text=row["rgns" ],      **regn_opt)
            wdg_m["cv3"]._crtxt( 23, 20, text=row["age"  ],       font=(MUI,9), fill="black")
            wdg_m["cv3"]._crtxt( 80, 20, text=w_txt(row["heig" ]),font=(MUI,8), fill="black")
            wdg_m["cv3"]._crtxt(102, 22, text="cm",               font=(MUI,7), fill="black")
            wdg_m["cv3"]._crtxt(151, 20, text=f"{row["wkg"]} kg", **wkg_opt)

            wdg_s["frno"].config(text=str(frn), **FRM_COLOR[frn] )
            wdg_s["name"].config(text=f"{row.get('name')}", bg=bg)
            wdg_s["flyg"].config(text=f"{f_l}" if f_l else ""    )
            wdg_s["cnt" ].config(text=cnt , **cnt_opt)

            wdg_m["photo"].unbind("<Button-1>")
            wdg_m["photo"]._cBind( "<Button-1>",lambda e, p=row["pid"], c=lane:
                                   open_p_analys(p, self.venue_id, self.date, c) )
            for wdg in (wdg_m["mo_r1"], wdg_m["mo_r2"], wdg_m["mo_r3"]):
                wdg.unbind("<Button-1>")
                wdg._cBind( "<Button-1>",lambda e, m=row["mo_no"], um=self.entry_prg["upd_m"]: 
                                     self.app.open_m_analys(m, self.date, self.venue_id, um) )

            framing_center_widgets(self, self.wdgt_no, wdg_m["fr_Ctr"], lane, d_row, self.overall)

            if bool(row["absn"]): apply_absent_bg(wdg_m["absent_fr"])

    #--------------- widgets_Sub 表示/更新 -----------------
    def _update_sub_entries(self, figA:bool=True, graph:bool=True, P_O:bool=True, figB:bool=True,
                             result:bool=False):

        wdg_list = ["Graph","Fig_A","Fig_B","wthr","wdir"]
        wdg_s = self.widgets_sub[0]
        for key, flag in zip(wdg_list, [graph, figA, figB, figB, figB]):
            if flag:
                for child in wdg_s[key].winfo_children(): child.destroy()

        self.sub_rows = make_sub_rows(self)
        row           = self.sub_rows["befr"]
        ortn          = self.sub_rows["ortn"]
        prg           = self.entry_prg
        rowA          = {}

        trn_list = [ ortn[r]["turn"] for r in range(1,7) if ortn[r]["turn"]] 
        lap_list = [ ortn[r]["lap" ] for r in range(1,7) if ortn[r]["lap"] ] 
        e_list   = [  row[r]["exhi"] for r in range(1,7) if  row[r]["exhi"]]
        min_trn  = min(trn_list) if trn_list else 0
        min_lap  = min(lap_list) if lap_list else 0
        fast_ex  = (sum(e_list) / len(e_list)) if e_list else 0

        for lane in range(1,7):

            frn       = self.frame_order[lane-1]
            rowA[frn] = self.data_rows[frn]["own"][lane]["st_ave"]
            cv        = self.widgets_sub[lane]["cnvs"] ;cv.delete("all")
            tilt      = row[frn]["tilt"] if row[frn]["tilt"] != -0.5 else "-"
            tilt_fg   = "#47F1FE" if row[frn]["tilt"] in (1.0, 1.5, 2.0, 2.5, 3.0) else "white"
            exhi      = f"{row[frn]['exhi']:.2f}" if row[frn]['exhi'] else ""

            if   float(row[frn]["exhi"] or 0) <= fast_ex -0.08: e_color=["#0006FF", "#0000FF"]
            elif float(row[frn]["exhi"] or 0) >= fast_ex +0.10: e_color=["red",     "red"    ] 
            else:                                               e_color=["black",   "black"  ]

            self.widgets_sub[lane]["tilt"].config(text=f"{tilt}",   fg=tilt_fg)
            self.widgets_sub[lane]["exhi"].config(text=w_txt(exhi), fg=e_color[0])

            if self.disp_oriten:
                #-------------
                def get_grid_color(diff, max_d, worse):

                    d  = max_d if diff > max_d else diff
                    rg = int(2 + 253 *(d / max_d))
                    bg = f"#{rg:02x}{rg:02x}FE"
                    fg = "red" if diff >= worse else "white" if rg < 125 else "black"

                    return bg, fg
                #-------------
                lap_val        = ortn[frn]["lap" ] or 0
                trn_val        = ortn[frn]["turn"] or 0
                trn            = f"{trn_val:.2f}" if trn_val else ""
                lap            = f"{lap_val:.2f}" if lap_val else ""
                lap_bg, lap_fg = get_grid_color(lap_val -min_lap, 0.60, 1.10)
                trn_bg, trn_fg = get_grid_color(trn_val -min_trn, 0.35, 0.70)

                if exhi: cv.create_rectangle( 3, 8,  39, 35, fill="#fEfefe", outline="")
                if lap:  cv.create_rectangle(44, 9,  89, 33, fill=lap_bg,    outline="")
                if trn:  cv.create_rectangle(94, 9, 138, 33, fill=trn_bg,    outline="")

                cv.create_text( 20, 20, text=w_txt(exhi), font=(MUI,8,BD), fill=e_color[1])
                cv.create_text( 67, 20, text=w_txt(lap),  font=(MUI,8,BD), fill=lap_fg)
                cv.create_text(116, 20, text=w_txt(trn),  font=(MUI,8,BD), fill=trn_fg)

                cv.create_line(41, 0, 41, 44, fill="black", width=1)
                cv.create_line(91, 0, 91, 44, fill="black", width=1)

            else:
                for n, p in enumerate(row[frn]["repr"]):
                    p_opt = dict(fill="red" if p in CORE_PARTS else "black")
                    x     = 35 if n % 2 == 0 else 95

                    if   n < 2: cv.create_text(x, 21, text=f"{PARTS[p]}", font=(MUI,8), **p_opt)
                    elif n < 4: cv.create_text(x,  7, text=f"{PARTS[p]}", font=(MUI,8), **p_opt)
                    elif n < 6: cv.create_text(x, 35, text=f"{PARTS[p]}", font=(MUI,8), **p_opt)

        wdg_hdr = self.widgets_sub[0]
        wspd    = row[0]["wspd"] or 0
        wave    = row[0]["wave"] or 0
        stab    = row[0]["stab"]
        lap     = row[0]["shlp"]

        c     = to_date(self.date)
        m_y   = c.year-1 if self.date < f"{c.year}-{prg["upd_m"]}" else c.year
        b_y   = c.year-1 if self.date < f"{c.year}-{prg["upd_b"]}" else c.year
        m_pas = abs((c - to_date(f"{m_y}-{prg["upd_m"]}")).days // 30)
        b_pas = abs((c - to_date(f"{b_y}-{prg["upd_b"]}")).days // 30)
        vname = "　".join(prg["vname"]) if len(prg["vname"]) < 3 else  prg["vname"]

        wdg_hdr["venue"]._config(Txt=f"BR {vname} {'　'.join(prg['w_typ'])}", Jst=tk.CENTER)
        wdg_hdr["upd_m"].config(text=f"{m_pas:2} ヶ月")
        wdg_hdr["upd_b"].config(text=f"{b_pas:2} ヶ月")
        wdg_hdr["wspd" ].config(text=f"風 速  {wspd}  m", fg="red" if wspd >=5 else "white", **HDR_B)
        wdg_hdr["wave" ].config(text=f"波 高  {wave} cm", **HDR_BF)
        wdg_hdr["stab" ].config(text="安定版 装着"  if stab else "", bg="yellow" if stab else "#dce8f9")
        wdg_hdr["shlp" ].config(text="周 回 短 縮" if  lap else "", bg="yellow" if  lap else "#dce8f9")
        wdg_hdr["deadl"].config(text=f"  {prg['deadline'].strftime('%H： %M')}  ")

        self._update_clock()

        if graph: framing_graph( self, wdg_hdr["Graph"], self.frame_order, self.data_rows)
        if figA:  framing_figure(self, wdg_hdr["Fig_A"], self.frame_order, rowA=rowA)
        if figB:  self._update_figB(result)

    #-------------------------------------------------------
    def _update_figB(self, result:bool):

            row   = self.sub_rows["rslt"] if self.disp_result or result else self.sub_rows["befr"]
            order = [1,2,3,4,5,6]
            rowB = {f:{"st":None, "opt":{}, "wm":None} for f in range(1,7)}

            for frn in range(1, 7):
                rowB[frn]["st"] = row[frn]["s_adj"]
                cour            = row[frn]["cour"] or 6
                order[cour-1]   = frn

                if self.disp_result or result:
                    rank = row[frn]["finish"]
                    if isinstance(rank, int):
                        if rank == 1:
                            rank = row[frn].get("w_move", "")
                            rowB[frn]["opt"] = dict(text=rank, font=(HNH,10,BD), fill="blue")
                        else:
                            rowB[frn]["opt"] = dict(text=rank, font=(HNH,10,BD), fill="black")
                    else:   rowB[frn]["opt"] = dict(text=rank, font=(HNH,10,BD), fill="red")

            framing_figure(self, self.widgets_sub[0]["Fig_B"], order, rowB=rowB)
            framing_weather(self, self.widgets_sub[0]["wthr"], self.widgets_sub[0]["wdir"], row)

    #-------------------------------------------------------
    def _update_clock(self):

        if self.clock_id:
            self.after_cancel(self.clock_id)
            self.clock_id = None

        self.widgets_sub[0]["last"].config(font=(GUI,11,BD))

        prg = self.entry_prg
        sec = int((prg["deadline"] -dt.now()).total_seconds())
        txt = f"{int(sec / 60):2}  : {(sec % 60):02}"

        if   300 <  sec <= 3600:
            self.widgets_sub[0]["last"].config(text=txt, fg=WHITE)
        elif 120 <  sec <=  300:
            self.widgets_sub[0]["last"].config(text=txt, fg="yellow")
        elif   0 <  sec <=  120:
            self.widgets_sub[0]["last"].config(text=txt, fg="#ff5757")
        elif   0 >= sec:
            self.widgets_sub[0]["last"].config(text="締 切", fg=LIT_RED, font=(MUI,10,BD))
        else: 
            self.widgets_sub[0]["last"].config(text="")

        self.widgets_sub[0]["now"].config(text=f"  {dt.now().strftime("%H :  %M")}  ")

        self.clock_id = self.after(1000, self._update_clock)

    # ------------------------------------------------------
    def _config_graph_btn(self):
    
        for ln, w in self.widgets_sub.items():
            if ln != 0:
                if ln == self.s_lane:
                    w["bt_sbj"]._config(**YEL2_ON)
                else:
                    w["bt_sbj"]._config(**BTN_OFF)

    #-------------------------------------------------------
    def _go_replay(self):

        brouse_replay(self.date, self.venue_id, self.race_no)

    #-------------------------------------------------------
    def _go_tenji(self):

        brouse_tenji(self.date, self.venue_id, self.race_no)

    # --------------------------------------------
    def _reader_odds_stdout(self):

        for line in iter(self.odds_proc[0].stdout.readline, ''):
            if "destroyed" in line:
                self.odds_proc["state"] = None
                self.odds_proc["proc"]  = None
                self.bt_toggle_sub._config(**SUB_OFF)
                self.sub_window[0] = False
                break

    # --------------- ウィンドウ終了処理 -------------------
    def _on_rw_close(self):

        self._stop_odds_proc()
        self._stop_results_proc()
        if self.clock_id:
            self.after_cancel(self.clock_id)
            self.clock_id = None

        self.destroy()

    # ------ odds subprocess 終了 ------
    def _stop_odds_proc(self):

        if self.odds_proc[0]:
            self._send_odds_command({"state":"stop"})
            time.sleep(1)
            self.odds_proc[0].terminate()
            self.odds_proc[0] = None

    # ------ results subprocess 終了 ------
    def _stop_results_proc(self):

        if self.rslt_proc[0]:
            self._send_results_command({"state":"stop"})
            time.sleep(1)
            self.rslt_proc[0].terminate()
            self.rslt_proc[0] = None

    #-----------------------------------
    def _fetch_overall(self):
        #---------------
        def convert_keys_to_int(d:dict):
            return {int(k) if k.isdigit() else k:v for k, v in d.items()}
        #---------------
        if self.exclude_gen:   col = "excld_gen"
        elif self.exclude_edo: col = "excld_edo" 
        else:                  col = "all_venue"

        row = dal.fetch_one(f"""
                      SELECT {col}
                        FROM Daily_Overall
                       WHERE date = ?
                      """,
                      (self.date,) )

        if row:
            json_txt = row[0]
            try:
                return json.loads(json_txt, object_hook=convert_keys_to_int)
            except json.JSONDecodeError as e:
                print(f"JSON復元エラー: {e}")
                return {}
        else:
            return {}

# -----------------------------------------------------------------------------