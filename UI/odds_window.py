# -*- coding: utf-8 -*-
# C:\boatrace\UI\odds_window.pyw

import argparse, threading, time, sys, os, sqlite3, logging, json
import tkinter as tk
from tkinter        import ttk, messagebox, font as tkfont
from datetime       import timedelta, timezone, date, datetime as dt

import Dal as dal
from Custum_func    import cFr, cLbl, cBtn, cEnt, cCvs, cSpbx
from scraper_odds   import fetch_all_odds
from selenium_buyer import SeleniumBuyer, PurchaseError, LoginError

#=====================================================================
ODDS_CTL_PATH      = r"C:\boatrace\tmp\json\odds_ctl.json"

GUI, MUI, HNH, CBR = "Yu Gothic UI", "Meiryo UI", "Helvetica Neue Heavy", "Cambria"
GR, SD, RD, RA, SK = "groove", "solid", "ridge", "raised", "sunken"
ALL, CT ,BD        = "nsew", "center", "bold"

VENUES = [ "", "桐生", "戸田", "江戸川", "平和島", "多摩川", "浜名湖",  "蒲郡", "常滑",
                 "津", "三国", "びわこ", "住之江",   "尼崎",   "鳴門",  "丸亀", "児島",
               "宮島", "徳山",   "下関",   "若松",   "芦屋",   "福岡",  "唐津", "大村", ]

FRM_BG = {1:"#FFFFFF",2:"#333333",3:"#D40000",4:"#0066CC",5:"#FFD400",6:"#008A2E"}
FRM_FG = {1:"#000000",2:"#FFFFFF",3:"#FFFFFF",4:"#FFFFFF",5:"#000000",6:"#FFFFFF"}

HIGH_THRESH = { "3T":1000.0, "3F":100.0, "2T":100.0, "2F":1000.0,
                "TT":1000.0, "FF":100.0, "KK":100.0,              }

TRANSFER = [1000, 3000, 5000, 10000]

HIL_BG     = "#FFD700"
INCLUDE_BG = "#cce8ff"
CUT_BG     = "#CCCCCC"
CUT_FG     = "#AAAAAA"
NORM_BG    = "#FFFFFF"
HDR_FG     = "#FFFFFF"
PANEL_BG   = "#F0F4FA"
TBL_BG     = "#FFFFFF"
ALT_BG     = "#F0F0FF"
SEP_C      = "#CCCCDD"

MAIN_BG = "#F0F4FA"
HDR_BG  = "#2B4A7A"
BTN_BG  = "#4A6A9A"
WHITE   = "#FFFFFF"
YELL1   = "#FFD700"
YELL2   = "#F1EE62"
GRAY1   = "#ECECEC"
GRAY2   = "#CFCFCF"
BLACK1  = "#000000"
BLACK2  = "#222222"
BLUE    = "#0001da"
LIT_RED = "#ff5b5b"
PURPLE  = "#b050d0"

HDR_B   = dict(bg=HDR_BG)
HDR_BF  = dict(bg=HDR_BG, fg=WHITE)
BTN_BF  = dict(bg=BTN_BG, fg=WHITE)
BTN_OFF = dict(bg=BTN_BG, fg=WHITE,  font=(MUI,7,BD), Bd=(1,RA))
GRY_OFF = dict(bg=GRAY1,  fg=BLACK1, Bd=(1,RA))
YEL1_ON = dict(bg=YELL1,  fg=BLACK2, Bd=(1,GR))
YEL2_ON = dict(bg=YELL2,  fg=BLACK2, Bd=(1,SK))
REF_BTN = dict(bg="#4A7ACC", fg="white",font=(MUI,8,BD), Bd=(1,RA))

CHARGE_BT = dict(bg="#23aa9a", fg="black", Bd=(1,RA), font=(MUI,9,BD))
AMOUNT_BT = dict(bg="#7eb6e3", fg="black", Bd=(1,RA), font=(GUI,8))
ROW_H    = 30
CELL_H   = 26
HDR_H    = 24

#-----------------------------
def parse_odds_min(odds_str:str) -> float:

    if not odds_str: return 0.0

    s     = odds_str.replace(" ", "")
    parts = s.split("-")

    try:    return float(parts[0])
    except: return 0.0

# ─── 合成オッズ計算 ───
def synthetic_odds(odd_list:list[float]) -> float:

    s = sum(1.0/o for o in odd_list if o > 0)
    return round(1.0/s, 2) if s > 0 else 0.0

#===============================================================================
class OddsWindow(tk.Tk):

    def __init__(self, date:str, venue_id:int, race_no:int, interval_min:int=1, players:dict={}):
        super().__init__()

        self.title("")
        self.geometry("1150x1400+1295+0")
        self.resizable(False, False)
        self.configure(bg=PANEL_BG)

        self.date           = date
        self.venue_id       = venue_id
        self.race_no        = race_no
        self.players        = {}
        self.interval       = interval_min * 60
        self.fetch_state    = True
        self.var_int        = tk.IntVar(value=1)
        self.odds_data      = {}
        self.final          = False
        self.selected       = []
        self.cell_refs      = {}
        self.after_id       = None
        self.loading        = False
        self.tbl_rows       = []
        self.grid_items     = {}
        self.formation_vars = {}
        self.formation_chks = {}
        self.mustin_vars    = {}
        self.mustin_chks    = {}
        self.amount_btns    = []
        self.amount         = {1000:False, 3000:False, 5000:False, 10000:False}

        self.formation      = self._new_formation_state()
        self.mustin         = self._new_mustin_state()
        self.deadline       = self._fetch_deadline(self.date, self.venue_id, self.race_no)[0]
        self._buyer:"SeleniumBuyer|None" = None

        self.update_idletasks()

        self._COL_DEF       = [ ("×",           25, CT),
                                ("賭式",         90, CT),
                                ("組合せ",       80, CT),
                                ("オッズ   ",   100, CT),
                                ("ベット",       70, CT),
                                ("",             30, CT),
                                ("  予想配当",  180, CT ), ]

        self._fetch_Players(self.date, self.venue_id, self.race_no)
        self._build_ui()

        th = threading.Thread(target=self._read_stdin_loop, daemon=True)
        th.start()

        self.after(200, self._start_fetch)
        self.protocol("WM_DELETE_WINDOW", self._on_ow_close)

    #-------------------------
    def _new_formation_state(self):

        return {n:{1:False, 2:False, 3:False} for n in range(1,8)}

    #-------------------------
    def _new_mustin_state(self):

        return {n:{1:False, 2:False} for n in range(1,7)}

    # -------- 標準入力待受スレッドループ --------
    def _read_stdin_loop(self):

        try:
            for line in iter(sys.stdin.readline, ''):
                line = line.strip()
                if not line:
                    continue
                try:
                    data = json.loads(line)
                except Exception:
                    continue

                self.after(0, lambda d=data: self._handle_command(d))
        except Exception:
            pass

    # ----------- 受信コマンド処理 ---------------
    def _handle_command(self, d: dict):

        state = d.get("state")
        if state == "stop":
            self._on_ow_close()
            return

        if state == "withdraw":
            self.withdraw()
        elif state in ("deiconify", "normal"):
            self.deiconify()

        new_date  = d.get("date",  self.date)
        new_venue = d.get("venue", self.venue_id)
        new_race  = d.get("race",  self.race_no)

        changed = (new_date != self.date or int(new_venue) != self.venue_id or int(new_race) != self.race_no)

        if changed and not self.loading:
            self.date     = new_date
            self.venue_id = int(new_venue)
            self._switch_race(int(new_race))

    # ---------------- ウィンドウ終了処理 ------------------
    def _on_ow_close(self):

        if self.after_id is not None:
            try: self.after_id.after_cancel(self.after_id)
            except Exception: pass
            self.after_id = None

        try: self.destroy()
        except Exception: pass

    #====================== UI 構築 ========================
    def _build_ui(self):

        root = cFr(self, W=1150, H=1400) ;root._grid(Stk=ALL)

        fr_hedr = cFr(root, W=1150, H=36,   bg=HDR_BG)   ;fr_hedr._grid(R=0, C=0, Stk=ALL)
        fr_top  = cFr(root, W=1150, H=1035, bg=PANEL_BG)  ;fr_top._grid(R=1, C=0, Stk=ALL)
        fr_btm  = cFr(root, W=1150, H=360,  bg="#ECEEF5") ;fr_btm._grid(R=2, C=0, Stk=ALL)

        tb_L = cFr(fr_hedr, bg=HDR_BG, W=735, H=30) ;tb_L._grid(R=0, C=0, Stk=ALL, py=3)
        tb_R = cFr(fr_hedr, bg=HDR_BG, W=415, H=30) ;tb_R._grid(R=0, C=1, Stk=ALL, py=3)

        tb_L.Rconf(0, Min=30)

        d     = dt.fromisoformat(self.date).strftime("%Y 年 %#m 月 %#d 日")
        venue = VENUES[self.venue_id]

        self.lbl_title1 = cLbl(tb_L, text=f"{venue}",          **HDR_BF, font=(MUI,8,BD))
        self.lbl_title1._grid(R=0, C=0, px=8,      Stk=ALL)
        self.lbl_title2 = cLbl(tb_L, text=f"{self.race_no} R", **HDR_BF, font=(MUI,8,BD))
        self.lbl_title2._grid(R=0, C=1, px=(5,25), Stk=ALL)

        self._race_btns = {}
        for rno in range(1, 13):
            tb_L.Cconf(rno+1, Min=48)
            btn = cBtn( tb_L, W=6, text=f"{rno:2} R", **BTN_OFF,
                        Com=lambda r=rno:self._switch_race(r), px=2)
            btn._grid(R=0, C=rno+1, px=2, py=(2,0))
            self._race_btns[rno] = btn
        self._update_race_btn_style()

        cLbl(tb_R, text="更新間隔", **HDR_BF, font=(MUI,8), Anc="w"   )._grid(R=0, C=0, Stk=ALL, px=3)
        cSpbx( tb_R, W=3, Jst="right", Frm=1, To=10, Txtv=self.var_int, font=(MUI,8)
                                                                      )._grid(R=0, C=1, Stk=ALL, py=5)
        cLbl(tb_R, text="分",       **HDR_BF, font=(MUI,8)            )._grid(R=0, C=2, Stk=ALL, px=2)
        self.lbl_next = cLbl(tb_R, W=28, text="", bg=HDR_BG, fg="#AADDFF", font=(MUI,9,BD))
        self.lbl_next._grid(                                                  R=0, C=3, Stk=ALL)
        cBtn( tb_R, text=" 更 新 ", Com=self._start_fetch, **REF_BTN  )._grid(R=0, C=4, Stk=ALL, py=4)

        self.grid_frame = cFr(fr_top, W=1150, H=1035, bg=PANEL_BG) ;self.grid_frame._grid(Stk=ALL)

        # 下部パネル
        fr_table = cFr(fr_btm, W=500, bg="#ECEEF5", Bd=(1,SD))
        fr_filtr = cFr(fr_btm, W=250, bg="#883333")
        fr_ctrl  = cFr(fr_btm, W=400, bg=HDR_BG,    Bd=(1,GR))

        fr_table._grid(R=0, C=0, px=1, py=2, Stk=ALL)
        fr_filtr._grid(R=0, C=1, px=1, py=2, Stk=ALL)
        fr_ctrl._grid( R=0, C=2, px=1, py=2, Stk=ALL)

        fr_hdr  = cFr(fr_filtr, bg=HDR_BG,    Bd=(1,GR))
        fr_fmt  = cFr(fr_filtr, bg="#2A6632", Bd=(1,GR), px=3)
        fr_must = cFr(fr_filtr, bg="#883333", Bd=(1,GR), px=5)

        fr_hdr._pack( side="top",  fill="x",              Anc=CT)
        fr_fmt._pack( side="left", fill="both", Exp=True, Anc="w")
        fr_must._pack(side="left", fill="both", Exp=True, Anc="w")

        cLbl( fr_hdr,  text="FILTER", py=2, font=(MUI,9),   fg="white", bg=HDR_BG,    Anc=CT
             )._pack(side="top", fill="both", Anc=CT)

        cLbl( fr_fmt,  text="FORMATION",   font=(MUI,9,BD), fg=HDR_FG,  bg="#2A6632", Anc=CT,
             )._grid(R=0, C=0, Cspan=3, Stk=ALL)

        cLbl( fr_must, text="  MUST IN  ", font=(MUI,9,BD), fg="white", bg="#883333", Anc=CT,
             )._grid(R=0, C=0, Cspan=2, py=2)

        # FORMATION
        for i in range(1,4):
            cLbl( fr_fmt, text=f"{i}着", font=(MUI,9), fg=HDR_FG, bg="#2A6632", padx=10, Anc=CT
                 )._grid(R=1, C=i-1, Stk=ALL, py=2)
            for n in range(1, 8):
                var = tk.BooleanVar(value=self.formation.get(n, {}).get(i, False))
                chk = tk.Checkbutton( fr_fmt, text=str(n) if n <=6 else "全", font=(GUI,9,BD),
                                      selectcolor="#f8ff71", variable=var, indicatoron=0,
                                      bg="white" if n <=6 else "#ffd877", fg="black",
                                      pady=4, padx=2, command=lambda no=n, p=i, v=var:
                                      self._on_formation_change(no, p, v.get())                 )
                chk.grid(row=n+1, column=i-1, padx=2, pady=2, sticky=ALL)
                self.formation_vars[(n, i)] = var
                self.formation_chks[(n, i)] = chk

        # MUST IN
        for i in range(1,3):
            cLbl( fr_must, text="AND" if i ==1 else " OR " , font=(MUI,8,BD), fg="white", bg="#883333",
                   padx=1, Anc=CT )._grid(R=1, C=i-1, Stk=ALL, py=(0,2))
            for n in range(1, 7):
                var = tk.BooleanVar(value=self.mustin.get(n, {}).get(i, False))
                chk = tk.Checkbutton( fr_must, text=str(n), font=(GUI,9,BD), fg="black",
                                      selectcolor="#f8ff71", bg="white" if n <=6 else "#2A6632",
                                      variable=var, indicatoron=0, pady=4, padx=4,
                                      command=lambda no=n, p=i, v=var:
                                      self._on_mustin_change(no, p, v.get())                    )
                chk.grid(row=n+1, column=i-1, padx=2, pady=2, sticky=ALL)
                self.mustin_vars[(n, i)] = var
                self.mustin_chks[(n, i)] = chk

        cBtn( fr_must, text="RESET", bg="#666688", fg="white", font=(MUI,9), px=8, Rel=RA, Com=self._clear_all_filters, 
             )._grid(R=8, C=0, Cspan=2, py=2)

        # CTRLパネル
        opt1 = dict(bg=HDR_BG,    fg=HDR_FG                  )
        opt2 = dict(bg=HDR_BG,    fg="#FFD700", font=(MUI,10))
        opt3 = dict(bg="#E06020", fg="white",   font=(MUI,10), Bd=(1,RA))

        fr1 = cFr(fr_ctrl, W=398, H=40, bg=HDR_BG) ;fr1._grid(R=0, C=0, py=5, Stk=ALL)
        fr2 = cFr(fr_ctrl, W=398, H=40, bg=HDR_BG) ;fr2._grid(R=1, C=0, px=5, py=6, Stk=ALL)
        fr3 = cFr(fr_ctrl, W=398, H=32, bg=HDR_BG) ;fr3._grid(R=2, C=0, py=2, Stk=ALL)
        fr4 = cFr(fr_ctrl, W=398, H=32, bg=HDR_BG) ;fr4._grid(R=3, C=0, py=2, Stk=ALL)
        fr5 = cFr(fr_ctrl, W=398, H=32, bg=HDR_BG) ;fr5._grid(R=4, C=0, px=6, py=2, Stk=ALL)
        fr6 = cFr(fr_ctrl, W=398, H=32, bg=HDR_BG) ;fr6._grid(R=5, C=0, px=6, py=2, Stk=ALL)
        fr7 = cFr(fr_ctrl, W=398, H=32, bg=HDR_BG) ;fr7._grid(R=6, C=0, px=6, py=2, Stk=ALL)
        fr8 = cFr(fr_ctrl, W=398, H=32, bg=HDR_BG) ;fr8._grid(R=7, C=0, px=6, py=2, Stk=ALL)

        self.ent_equal_bet = cEnt(fr3, W= 8, Jst="right",  Txtv=tk.IntVar(value=1),  font=(MUI,9))
        self.ent_equal_div = cEnt(fr4, W= 8, Jst="right",            font=(MUI,9))
        self.low_divid     = cLbl(fr6, W=10, text="",        **opt1, font=(MUI,10))
        self.high_divid    = cLbl(fr6, W=10, text="",        **opt1, font=(MUI,10))
        self.low_marjin    = cLbl(fr7, W=10, text="",        **opt1, font=(MUI,10))
        self.high_marjin   = cLbl(fr7, W=10, text="",        **opt1, font=(MUI,10))
        self.lbl_count     = cLbl(fr8, W= 4, text="0 点",    **opt1, font=(MUI,10))
        self.lbl_synth     = cLbl(fr8, W= 5, text="- -.-", **opt1,  font=(MUI,11))
        self.total_bet     = cLbl(fr8, W= 7, text="",        **opt1, font=(MUI,10))
        self.ent_equal_div.insert(1, "")

        opt1 |= dict(font=(MUI,10))
        base = dict(bg=HDR_BG, fg="white", font=(MUI,8))

        cBtn( fr1, W=6, text="更新", font=(MUI,8), bg="#666688", fg="white", Rel=RA,
              Com=lambda:self._on_charge(True))._grid(R=0, C=0, Stk=ALL, px=10, py=8)

        cLbl(fr1, text="残高", **base)._grid(        R=0, C=1, Stk=ALL, px=(10,0))
        self.remain = cLbl(fr1, W=9, Anc="e", text="1億", **opt1, px=3, Bd=(1,GR))
        self.remain._grid(                           R=0, C=2, Stk=ALL, px=5, py=5)
        cLbl(fr1, text="円", **base, py=6)._grid(    R=0, C=3, Stk=ALL, px=(0,35))
        cBtn( fr1, W=8, text="購  入", bg="yellow", fg="black", font=(MUI,9,BD), Rel=RA, py=3,
              Com=self._open_purchase_dialog)._grid( R=0, C=4, px=2)

        for c, k in enumerate(TRANSFER):
            btn = cBtn( fr2, W=6, text=f"{k:,} 円", py=2, px=5, **AMOUNT_BT,
                                    Com=lambda k=k:self._toggle_amount(k) )
            btn._grid(R=0, C=c, px=2)
            self.amount_btns.append(btn)
        cBtn(fr2, W=8, text="入 金", py=3, **CHARGE_BT,
                 Com=lambda:self._on_charge())._grid(R=0, C=4, Stk=ALL, px=(25,0))

        cLbl(fr3,  text="一律 配分",   **base)._grid(R=0, C=0, Stk=ALL, px=25)
        self.ent_equal_bet._grid(                    R=0, C=1, Stk=ALL, px=3, py=6)
        cLbl(fr3,  text="00 円",       **base)._grid(R=0, C=2, Stk=ALL)
        cBtn( fr3, W=8, text="配分実行", **opt3, Com=self._exec_equal_bet
             )._grid(                                R=0, C=3, Stk=ALL, px=(50,0), py=3)

        cLbl(fr4,  text="均等 配分",   **base)._grid(R=0, C=0, Stk=ALL, px=25)
        self.ent_equal_div._grid(                    R=0, C=1, Stk=ALL, px=3, py=6)
        cLbl(fr4,  text="00 円",       **base)._grid(R=0, C=2, Stk="w")
        cBtn( fr4, W=8, text="配分実行", **opt3, Com=self._exec_equal_divide
             )._grid(                                R=0, C=3, Stk=ALL, px=(50,0), py=3)

        cBtn( fr5, W=7, text="クリア", font=(MUI,8), bg="#666688", fg="white", Rel=RA,
              Com=self._clear_alloc)._grid(          R=0, C=0, Stk="e", px=(257,5), py=(10,0))

        cLbl(fr6, text="期待 配当 :",  **base)._grid(R=0, C=0, Stk=ALL)
        self.low_divid._grid(                        R=0, C=1, Stk=ALL)
        cLbl( fr6, text="～",          **base)._grid(R=0, C=2, Stk=ALL)
        self.high_divid._grid(                       R=0, C=3, Stk=ALL)

        cLbl(fr7, text="期待 収支 :",  **base)._grid(R=0, C=0, Stk=ALL)
        self.low_marjin._grid(                       R=0, C=1, Stk=ALL)
        cLbl(fr7, text="～",           **base)._grid(R=0, C=2, Stk=ALL)
        self.high_marjin._grid(                      R=0, C=3, Stk=ALL)

        cLbl(fr8, text="ベット:",     **opt2)._grid(R=0, C=0, Stk=ALL)
        self.lbl_count._grid(                        R=0, C=1, Stk=ALL, px=(0,2))
        cLbl(fr8, text="合成オッズ:", **opt2)._grid(R=0, C=2, Stk=ALL)
        self.lbl_synth._grid(                        R=0, C=3, Stk=ALL)
        cLbl(fr8, text="ベット 総額:",**opt2)._grid(R=0, C=4, px=1          )
        self.total_bet._grid(                        R=0, C=5, px=(1,0), py=(2,0))

        # 選択ベット一覧テーブル
        hdr_row = cFr(fr_table, bg=HDR_BG, height=HDR_H)
        hdr_row._pack(fill="x", side="top")
        hdr_row.pack_propagate(False)

        w0 = self._COL_DEF[0][1]
        cBtn( hdr_row, text="x", bg="#884444", fg="white", font=(GUI,8,BD), Rel="flat",
                   Com=self._clear_all_sel )._grid(R=0, C=0, Cspan=1, Stk=ALL, ipadx=2)

        for ci, (txt, w, anc) in enumerate(self._COL_DEF):
            hdr_row.grid_columnconfigure(ci, minsize=w)
            if ci == 0: continue 
            cLbl( hdr_row, text=txt, bg=HDR_BG, fg=HDR_FG, font=(GUI,8,BD), Anc=anc
                 )._grid(R=0, C=ci, sticky=ALL)

        scrl_fr = cFr(fr_table, bg="#ECEEF5")           ;scrl_fr._pack(fill="both", Exp=True)
        vsb2    = ttk.Scrollbar(scrl_fr, orient="vertical") ;vsb2.pack(fill="y", side="right")

        self.tbl_canvas = tk.Canvas(scrl_fr, bg=TBL_BG, yscrollcommand=vsb2.set)
        self.tbl_canvas.pack(side="left", fill="both", expand=True)
        vsb2.config(command=self.tbl_canvas.yview)

        self.inner = cFr(self.tbl_canvas, bg=TBL_BG)
        self.window = self.tbl_canvas.create_window((0, 0), window=self.inner, anchor="nw")
        #-----------
        def _on_inner_cfg(e):
            self.tbl_canvas.configure(scrollregion=self.tbl_canvas.bbox("all"))
        #-----------
        def _on_canvas_cfg(e):
            self.tbl_canvas.itemconfig(self.window, width=e.width)
        #-----------
        def _on_mousewheel(e):
            hovered_widget = e.widget.winfo_containing(e.x_root, e.y_root)
            if hovered_widget:
                if str(hovered_widget).startswith(str(self.tbl_canvas)):
                    self.tbl_canvas.yview_scroll(int(-1 *(e.delta / 120)), "units")

                elif str(hovered_widget).startswith(str(self.inner)):
                    self.inner.yview_scroll(int(-1 *(e.delta / 120)), "units")
        #-----------
        self.inner.bind("<Configure>", _on_inner_cfg)
        self.tbl_canvas.bind("<Configure>", _on_canvas_cfg)
        self.bind("<MouseWheel>", _on_mousewheel)

        self.tbl_rows = []

    #-------------------- ボタン動作 -----------------------
    #---------------------- MUST IN ------------------------
    def _on_mustin_change(self, boat_no:int, position:int, val:bool):

        if boat_no not in self.mustin: self.mustin[boat_no] = {}
        self.mustin[boat_no][position] = bool(val)
        self._refresh_grid_cells()

    #--------------------- FORMATION -----------------------
    def _on_formation_change(self, boat_no:int, position:int, val:bool):

        if boat_no == 7:
            for no in range(1, 7):
                self.formation[no][position] = bool(val)
                self._set_check_var(self.formation_vars, (no, position), bool(val))
            self.formation[7][position] = bool(val)
            self._set_check_var(self.formation_vars, (7, position), bool(val))
        else:
            if boat_no not in self.formation: self.formation[boat_no] = {}
            self.formation[boat_no][position] = bool(val)
            all_on = all(self.formation[n][position] for n in range(1, 7))
            self.formation[7][position] = all_on
            self._set_check_var(self.formation_vars, (7, position), all_on)

        self._refresh_grid_cells()

    #---------------------- 一律配分 -----------------------
    def _exec_equal_bet(self):

        if not self.tbl_rows: return
        try: unit = int(self.ent_equal_bet.get()) *100
        except: return
        if unit <= 0: return

        unit_str = f"{(unit//100):,}"
        for alloc_var, ret_lbl, bt, key, odds_str in self.tbl_rows:
            alloc_var.set(unit_str)
            ret = round(unit * parse_odds_min(odds_str))
            ret_lbl.config(text=f"{ret:,} 円")
        self._update_total_bet()

    #---------------------- 均等配分 -----------------------
    def _exec_equal_divide(self):

        if not self.selected: return
        try: budget = int(self.ent_equal_div.get()) *100
        except: return

        odds_vals = []
        for alloc_var, ret_lbl, bt, key, odds_str in self.tbl_rows:
            odds_vals.append(parse_odds_min(odds_str))

        inv_sum = sum(1.0/o for o in odds_vals if o > 0)
        if inv_sum == 0: return

        for i, (alloc_var, ret_lbl, bt, key, odds_str) in enumerate(self.tbl_rows):
            o = odds_vals[i]
            if o <= 0:
                alloc_var.set("")
                ret_lbl.config(text="")
                continue

            raw   = budget * (1.0 / o) / inv_sum
            unit  = max(100, int(raw // 100) * 100)
            alloc_var.set(f"{(unit//100):,}")
            ret_lbl.config(text=f"{round(unit * o):,} 円")

    #-------------------------------------------------------
    def _clear_alloc(self):

        for alloc_var, ret_lbl, bt, key, odds_str in self.tbl_rows:
            alloc_var.set("")
            ret_lbl.config(text="")

        self.selected = [ (s[0], s[1], s[2], "") for s in self.selected ]
        self._update_total_bet()

    #-------------------------------------------------------
    def _delete_row(self, bt:str, key:tuple):

        existing = [(i,s) for i,s in enumerate(self.selected) if s[0]==bt and s[1]==key]
        if existing:
            self.selected.pop(existing[0][0])
            if (bt, key) in self.cell_refs:
                cell, labl, _ = self.cell_refs[(bt, key)]
                cell.config(bg=NORM_BG)
                labl.config(bg=NORM_BG)
        self._refresh_tree()

    #-------------------------------------------------------
    def _clear_all_sel(self):

        self.selected.clear()
        self._refresh_grid_cells()
        self._refresh_tree()

    #-------------------------------------------------------
    def _clear_all_filters(self):

        for b in self.formation:
            for pos in self.formation[b]:
                self.formation[b][pos] = False
        for b in self.mustin:
            for type_key in self.mustin[b]:
                self.mustin[b][type_key] = False

        self._sync_filter_widgets()
        self._refresh_grid_cells()

    #-------------------------------------------------------
    def _set_check_var(self, var_dict:dict, key:tuple, value:bool):

        var = var_dict.get(key)
        if var is not None:
            var.set(bool(value))

    #-------------------------------------------------------
    def _sync_filter_widgets(self):

        for pos in (1, 2, 3):
            for boat_no in range(1, 8):
                self._set_check_var( self.formation_vars, (boat_no, pos),
                                     self.formation.get(boat_no,{}).get(pos, False) )
        for pos in (1, 2):
            for boat_no in range(1, 7):
                self._set_check_var( self.mustin_vars, (boat_no, pos),
                                     self.mustin.get(boat_no,{}).get(pos, False) )

    #-------------------------------------------------------
    def _update_race_btn_style(self):

        for rno, btn in self._race_btns.items():
            if rno == self.race_no:
                btn.config(bg="#FFD700", fg="#222222", font=(MUI,7,BD), relief=GR)
            else:
                btn.config(bg="#4A6A9A", fg="#FFFFFF", font=(MUI,7,BD), relief=RA)

    #-------------------- レース切替 -----------------------
    def _switch_race(self, race_no:int):

        if self.loading: return
        for w in self.grid_frame.winfo_children(): w.destroy()

        self.race_no = race_no
        self.cell_refs.clear()
        self.grid_items.clear()
        if hasattr(self, "sub_pannel_widgets"): self.sub_pannel_widgets.clear()

        self.lbl_title1.config(text=f"{VENUES[self.venue_id]}")
        self.lbl_title2.config(text=f"{self.race_no} R")
        self._update_race_btn_style()
        self._fetch_Players(self.date, self.venue_id, self.race_no)
        self.selected.clear()
        self.deadline  = self._fetch_deadline(self.date, self.venue_id, self.race_no)[0]
        self.mustin    = self._new_mustin_state()
        self.formation = self._new_formation_state()
        self._sync_filter_widgets()
        self._refresh_tree()

        if self.after_id is not None:
            self.after_cancel(self.after_id)
            self.after_id = None

        self.fetch_state = True

        self._start_fetch()

    #================ フェッチ & タイマー ==================
    def _start_fetch(self):

        if self.loading: return
        if self.after_id:
            self.after_cancel(self.after_id)
            self.after_id = None
        self.loading = True
        self.title("取得中...")

        threading.Thread(target=self._fetch_worker, daemon=True).start()

    #-------------------------------------------------------
    def _fetch_worker(self):
        #-----------
        def on_prog(key):
            self.after(0, lambda k=key:self.title(f"{k} 完了"))
        #-----------
        try:
            data = fetch_all_odds( self.date.replace("-", ""), self.venue_id, self.race_no,
                                                                       on_progress=on_prog  )
        except Exception as e:
            self.after(0, lambda:self.title(f"取得失敗: {e}"))
            self.loading = False
            return

        self.after(0, lambda d=data:self._on_fetched(d))

    #-------------------------------------------------------
    def _on_fetched(self, data:dict):

        self.odds_data = data
        self.final     = data["final"]
        self.loading   = False
        err            = data.get("error")
        self.title(f" {err}" if err else "更新完了")
        self._rebuild_grids()
        self._refresh_tree()

        self._schedule_next()

    #-------------------------------------------------------
    def _rebuild_grids(self):

        if not self.grid_items:
            self._build_all_grids()
        else:
            self._refresh_grid_cells()

    #-------------------------------------------------------
    def _schedule_next(self): 

        if (dt.fromisoformat(self.deadline) +timedelta(minutes=10)) <= dt.now():
            if self.final:
                self.lbl_next.config(text=f"投票締切  確定オッズ", fg="#ff8585")
            else:
                self.lbl_next.config(text=f"更新停止")
            self.fetch_state = False
            return

        elif dt.now() +timedelta(minutes=1) >= dt.fromisoformat(self.deadline):
            self.interval = 15
        else:
            self.interval = self.var_int.get() *60

        self._tick_remaining = self.interval

        if self.after_id is not None:
            try: self.after_cancel(self.after_id)
            except Exception: pass

        self.after_id = self.after(1000, self._tick)

    #-------------------------------------------------------
    def _tick(self):

        if self.fetch_state:
            if self._tick_remaining <= 0:
                self.lbl_next.config(text="")
                self._start_fetch()
                return
            self.lbl_next.config(text=f"次回更新 {self._tick_remaining} 秒", fg="#AADDFF")
            self._tick_remaining -= 1

            self.after_id = self.after(1000, self._tick)
        else:
            self.after_id = None

    #================= オッズグリッド更新 ==================
    def _build_all_grids(self):

        d = self.odds_data

        # 3連単
        blk1 = cFr(self.grid_frame, bg=PANEL_BG, Bd=(1,GR))
        blk1._grid(R=0, C=0, Stk="nw", px=(23,4), py=(4,6))
        self._build_3T(blk1, d.get("3T",{}))

        # 3連複, 拡連複
        blk2 = cFr(self.grid_frame, bg=PANEL_BG, Bd=(1,GR))
        blk2._grid(R=1, C=0, Stk="nw", px=4, py=0)
        self._build_3F_KK(blk2, d.get("3F",{}), d.get("KK",{}))

        blk_R = cFr(self.grid_frame, bg=PANEL_BG)
        blk_R._grid(R=0, C=1, Rspan=2, Stk="nw", px=0, py=0)
        blk_R.grid_propagate(True)
        # 2連単
        blk3 = cFr(blk_R, bg=PANEL_BG, Bd=(1,GR))
        blk3._grid(R=0, C=0, Stk="nw", px=(25,0), py=(10,5))
        self._build_2T(blk3, d.get("2T",{}))

        # 2連複
        blk4 = cFr(blk_R, bg=PANEL_BG, Bd=(1,GR))
        blk4._grid(R=0, C=1, Stk="nw", px=(25,0), py=(10,5))
        self._build_2F(blk4, d.get("2F",{}))

        # 単勝/複勝
        self._build_others(blk4, "単勝", "TT", d.get("TT",{}))
        self._build_others(blk4, "複勝", "FF", d.get("FF",{}))

        self.sub_pannel = cFr(blk_R, bg=PANEL_BG)
        self.sub_pannel._grid(R=1, C=0, Cspan=2, Stk=ALL, px=(10,0), py=(0,2))
        self.sub_pannel.grid_propagate(True)
        self.sub_pannel.Cconf(0, Min=30) ;self.sub_pannel.Rconf(0, Min=30)
        self.sub_pannel.Cconf(1, Min=15) ;self.sub_pannel.Rconf(1, Min=30)
        self.sub_pannel.Cconf(2, Min=35) ;self.sub_pannel.Rconf(2, Min=30)
        self.sub_pannel.Cconf(3, Min=35)
        self.sub_pannel.Cconf(4, Min=60)

        self._build_sub_panel()
        self._refresh_grid_cells()

    #---------------- ブロック共通フレーム -----------------
    def _block_header(self, parent, title:str) -> cFr:

        hdr = cFr(parent, bg=HDR_BG, py=1) ;hdr._pack(fill="x")
        cLbl(hdr, text=title, bg=HDR_BG, fg=HDR_FG, font=(MUI,8), py=1)._pack(side="top")

        return parent

    #----------------------- 3連単 -------------------------
    def _build_3T(self, parent, data: dict):

        self._block_header(parent, "3連単")
        fr = cFr(parent, bg=PANEL_BG) ;fr._pack(px=0, py=1, anchor="nw")

        names = getattr(self, 'players', {})
        boats = [1, 2, 3, 4, 5, 6]

        for col, num1 in enumerate(boats):
            bg = FRM_BG[num1]
            fg = FRM_FG[num1]

            hf0 = cFr(fr, bg=bg, W=100, H=18) ;hf0.pack_propagate(False)
            hf1 = cFr(fr, bg=bg, W=100, H=22) ;hf1.pack_propagate(False)
            hf0._grid(R=0, C=col*3, Cspan=3, Stk="nsew")
            hf1._grid(R=1, C=col*3, Cspan=3, Stk="nsew")

            cLbl(hf0, text=str(num1),           bg=bg, fg=fg, font=(MUI,9,BD))._pack(expand=True)
            cLbl(hf1, text=names.get(num1, ""), bg=bg, fg=fg, font=(MUI,10), Anc="n")._pack(Exp=True)

            row     = 2
            boats_2 = [r for r in boats if r != num1]

            for num2 in boats_2:
                fr2 = cFr(fr, W=20, H=120, bg=FRM_BG[num2], Rel=GR, bd=1)
                fr2.pack_propagate(False)
                fr2._grid(R=row, C=col*3, Rspan=4, Stk="nsew")
                cLbl( fr2, text=str(num2), bg=FRM_BG[num2], fg=FRM_FG[num2], font=(MUI,9,BD)
                     )._pack(expand=True)

                boats_3 = [r for r in boats_2 if r != num2]

                for num3 in boats_3:
                    fr3 = cFr(fr, W=20, H=ROW_H, bg=FRM_BG[num3], Rel=GR, bd=1)
                    fr3.pack_propagate(False)
                    fr3._grid(R=row, C=col*3 +1, Stk="nsew")
                    cLbl( fr3, text=str(num3), bg=FRM_BG[num3], fg=FRM_FG[num3], font=(MUI,9,BD)
                         )._pack(expand=True)

                    key   = (num1, num2, num3)
                    label = f"３連単 {num1}ー{num2}ー{num3}"

                    self._grid_data_cell(fr, "3T", 90, ROW_H, row, col*3+2, data, key, label, 1)

                    row += 1

    #------------------------ 3連複 ------------------------
    def _build_3F_KK(self, parent, data:dict, kk:dict):

        boats_2 = [2, 3, 4, 5]
        boats_3 = [3, 4, 5, 6]

        self._block_header(parent, "3連複 / 拡連複")
        fr = cFr(parent, bg=PANEL_BG) ;fr._pack(px=0, py=1)

        ii  = 4
        b_2 = boats_2[:]

        for col, num1 in enumerate(range(1, 5)):
            bg = FRM_BG[num1]
            fg = FRM_FG[num1]

            hf = cFr(fr, bg=bg, W=100, H=27, Bd=(1, GR)) ;hf.pack_propagate(False)
            hf._grid(R=0, C=col*3, Cspan=3, Stk="nsew")
            cLbl(hf, text=str(num1), bg=bg, fg=fg, font=(MUI,9,BD))._pack(expand=True)

            i   = ii
            row = 1
            b_3 = boats_3[:]

            for num2 in b_2:
                fr2 = cFr(fr, W=20, H=ROW_H*i, bg=FRM_BG[num2], Rel=GR, bd=1)
                fr2.pack_propagate(False)
                fr2._grid(R=row, C=col*3, Rspan=i, Stk="nsew")
                cLbl( fr2, text=str(num2), bg=FRM_BG[num2], fg=FRM_FG[num2], font=(MUI,9,BD)
                     )._pack(expand=True)

                for num3 in b_3:
                    fr3 = cFr(fr, W=20, H=ROW_H, bg=FRM_BG[num3], Rel=GR, bd=1)
                    fr3.pack_propagate(False)
                    fr3._grid(R=row, C=col*3 +1, Stk="nsew")
                    cLbl( fr3, text=str(num3), bg=FRM_BG[num3], fg=FRM_FG[num3], font=(MUI,9,BD)
                         )._pack(expand=True)

                    key   = (num1, num2, num3)
                    label = f"３連複 {num1}={num2}={num3}"

                    self._grid_data_cell(fr, "3F", 90, ROW_H, row, col*3+2, data, key, label, 1)

                    row += 1
                del b_3[0]
                i -= 1
            del b_2[0]
            del boats_3[0]
            ii -= 1
        del boats_2[0]

        #----------- 拡連複 ------------
        boats_4 = [5, 4, 3, 2, 1]
        boats_5 = [2, 3, 4, 5, 6]
        out     = [5, 4, 3, 2]

        for i, num1 in enumerate(boats_4):
            row = 9 -i
            hf  = cFr(fr, W=100, H=ROW_H, bg=FRM_BG[num1], Bd=(1, GR)) ;hf.pack_propagate(False)
            hf._grid(R=row, C=i*3 +4, Cspan=3, Stk="nsew")
            cLbl(hf, text=str(num1), bg=FRM_BG[num1], fg=FRM_FG[num1], font=(MUI,9,BD))._pack(expand=True)

            b_2 = [r for r in boats_5 if r not in out]
            for i2, num2 in enumerate(b_2, 1):
                fr2 = cFr(fr, W=20, H=ROW_H, bg=FRM_BG[num2], Rel=GR, bd=1)
                fr2.pack_propagate(False)
                fr2._grid(R=row +i2, C=i*3 +4, Stk="nsew")
                cLbl( fr2, text=str(num2), bg=FRM_BG[num2], fg=FRM_FG[num2], font=(MUI,9,BD)
                     )._pack(expand=True)

                key   = (num1, num2)
                label = f"拡連複 {num1} ≡ {num2} "

                self._grid_data_cell(fr, "KK", 110, ROW_H, row+i2, i*3+5, kk, key, label, 2)

            try:    del out[0]
            except: pass

    #----------------------- 2連単 -------------------------
    def _build_2T(self, parent, data:dict):

        self._block_header(parent, "2連単")
        fr = cFr(parent, bg=PANEL_BG) ;fr._pack(px=0, py=1)

        for row, num1 in enumerate(range(1, 7)):
            fr1 = cFr(fr, W=20, H=120, bg=FRM_BG[num1], Rel=GR, bd=1)
            fr1.pack_propagate(False)
            fr1._grid(R=row *5, C=0, Rspan=5, Stk="nsew")
            cLbl( fr1, text=str(num1), bg=FRM_BG[num1], fg=FRM_FG[num1], font=(MUI,9,BD)
                 )._pack(expand=True)

            for row2,  num2 in enumerate([r for r in range(1, 7) if r != num1]):
                fr2 = cFr(fr, W=20, H=30, bg=FRM_BG[num2], Rel=GR, bd=1)
                fr2.pack_propagate(False)
                fr2._grid(R=row *5 +row2, C=1, Stk="nsew")
                cLbl( fr2, text=str(num2), bg=FRM_BG[num2], fg=FRM_FG[num2], font=(MUI,9,BD)
                     )._pack(expand=True)

                key   = (num1, num2)
                label = f"２連単  {num1} ー {num2} "

                self._grid_data_cell(fr, "2T", 80, ROW_H, row*5+row2, 2, data, key, label)

    #------------------------ 2連複 ------------------------
    def _build_2F(self, parent, data:dict):

        self._block_header(parent, "2連複")
        fr = cFr(parent, bg=PANEL_BG) ;fr._pack(px=0, py=1)

        boats = [2, 3, 4, 5, 6]
        row   = 0
        for i, num1 in enumerate(range(1, 6)):
            fr1 = cFr(fr, W=20, H=30*(5 -i), bg=FRM_BG[num1], Rel=GR, bd=1)
            fr1.pack_propagate(False)
            fr1._grid(R=row, C=0, Rspan=5 -i, Stk="nsew")
            cLbl( fr1, text=str(num1), bg=FRM_BG[num1], fg=FRM_FG[num1], font=(MUI,9,BD)
                 )._pack(expand=True)

            for num2 in boats:
                fr2 = cFr(fr, W=20, H=30, bg=FRM_BG[num2], Rel=GR, bd=1)
                fr2.pack_propagate(False)
                fr2._grid(R=row, C=1, Stk="nsew")
                cLbl( fr2, text=str(num2), bg=FRM_BG[num2], fg=FRM_FG[num2], font=(MUI,9,BD)
                     )._pack(expand=True)

                key   = (num1, num2)
                label = f"２連複 {num1} ＝ {num2} "

                self._grid_data_cell(fr, "2F", 80, ROW_H, row, 2, data, key, label)

                row += 1

            try:    del boats[0]
            except: pass

    #--------------------- 単勝/複勝 -----------------------
    def _build_others(self, parent, title, bet_type, data):

        self._block_header(parent, title)
        frm = cFr(parent, bg=PANEL_BG) ;frm._pack(px=4, py=10)

        for row, num1 in enumerate(range(1, 7)):
            fr = cFr(frm, W=20, H=30, bg=FRM_BG[num1], Rel=GR, bd=1)
            fr._grid(R=row, C=0, Stk="nsew") ;fr.pack_propagate(False)
            cLbl(fr, text=num1, bg=FRM_BG[num1], fg=FRM_FG[num1], font=(MUI,9,BD))._pack(Exp=True)

            key   = (num1,)
            label = f"{title}        {num1}    "

            self._grid_data_cell(frm, bet_type, 80, ROW_H, row, 1, data,  key, label)

    #-------------------------------------------------------
    def _grid_data_cell(self, fr, bet_type, W, H, row, col, data, key, label, span=1):

        odds = data.get(key, "").replace("-", " - ")
        cut  = self._is_cut(key, bet_type)
        high = bool(odds) and parse_odds_min(odds) >= HIGH_THRESH[bet_type]

        if odds == "欠場": cell_bg, cell_fg = CUT_BG, "black"
        elif cut:          cell_bg, cell_fg = CUT_BG, CUT_FG
        else:              cell_bg, cell_fg = NORM_BG, "#CC0000" if high else "#222222"

        cell = cFr(fr, bg=cell_bg, W=W, H=H, Bd=(1,GR))
        cell.pack_propagate(False)
        cell._grid(R=row, C=col, Cspan=span, Stk="nsew")
        lb = cLbl( cell, text=odds, bg=cell_bg, fg=cell_fg, font=(MUI,10),
                    Anc="e", cursor="hand2" if (odds and not cut) else ""  )
        lb._pack(fill="both", expand=True, px=5)

        self.grid_items[(bet_type, key)] = { "cell":cell, "label":lb, "bet_type":bet_type,
                                              "key":key,  "title":label                    }

    #-------------------------------------------------------
    def _refresh_grid_cells(self):

        self.cell_refs.clear()

        for ref_key, meta in self.grid_items.items():
            bt      = meta["bet_type"]
            key     = meta["key"]
            cell    = meta["cell"]
            lb      = meta["label"]
            odds_str = self._current_odds_str(bt, key)
            cut      = self._is_cut(key, bt)

            if odds_str == "欠場":
                cell_bg, cell_fg = CUT_BG, "black"
            elif cut:
                cell_bg, cell_fg = CUT_BG, CUT_FG
            else:
                high    = bool(odds_str) and parse_odds_min(odds_str) >= HIGH_THRESH[bt]
                cell_bg = NORM_BG
                cell_fg = "#CC0000" if high else "#222222"

            if any(s[0] == bt and s[1] == key for s in self.selected):
                cell_bg = HIL_BG

            elif self._is_linked_3T_from_selected(bt, key):
                cell_bg = INCLUDE_BG
            cell.config(bg=cell_bg)
            lb.config( bg=cell_bg, fg=cell_fg, text=odds_str,
                       cursor=("hand2" if (odds_str and not cut) else "") )

            self._bind_grid_item(bt, key, meta["title"], cell, lb, bool(odds_str and not cut))

        self._update_sub_panel()

    #-------------------------------------------------------
    def _is_linked_3T_from_selected(self, bet_type:str, key:tuple) -> bool:

        if bet_type != "3T" or len(key) != 3:
            return False

        key_set = set(key)

        for s in self.selected:
            if s[0] == "3F" and len(s[1]) == 3 and set(s[1]) == key_set:
                return True

            if s[0] == "2T" and len(s[1]) == 2 and s[1][0] == key[0] and s[1][1] == key[1]:
                return True

        return False

    #-------------------------------------------------------
    def _bind_grid_item(self, bet_type:str, key:tuple, label:str, cell, lb, active:bool):

        ref_key = (bet_type, key)
        cell.unbind("<Button-1>")
        lb.unbind("<Button-1>")

        if active:
            self.cell_refs[ref_key] = (cell, lb, NORM_BG)
            #------------
            def _on_click(e, bt=bet_type, k=key, lbl=label):
                self._toggle_select(bt, k, lbl)
            #------------
            cell.bind("<Button-1>", _on_click)
            lb.bind("<Button-1>", _on_click)

    #-------------------------------------------------------
    def _toggle_select(self, bet_type:str, key:tuple, label:str):

        existing = [ (i, s) for i, s in enumerate(self.selected)
                     if s[0] == bet_type and s[1] == key         ]

        if existing:
            idx, _ = existing[0]
            self.selected.pop(idx)
        else:
            self.selected.append((bet_type, key, label, ""))

        self._refresh_grid_cells()
        self._refresh_tree()

    #-------------------------------------------------------
    def _is_cut(self, combo_key:tuple, bet_type:str) -> bool:

            allowed = {}

            for pos in (1, 2, 3):
                if self.formation.get(7, {}).get(pos):
                    pos_allowed = list(range(1, 7))
                else:
                    pos_allowed = [b for b in range(1, 7) if self.formation.get(b, {}).get(pos)]
                allowed[pos] = pos_allowed if pos_allowed else list(range(1, 7))

            is_formation_ok = False

            if   bet_type == "3T":
                r1, r2, r3      = combo_key
                is_formation_ok = ( r1 in allowed[1] and
                                    r2 in allowed[2] and
                                    r3 in allowed[3]     )
            elif bet_type == "2T":
                r1,          r2 = combo_key
                is_formation_ok = ( r1 in allowed[1] and
                                    r2 in allowed[2]     )
            elif bet_type == "TT":
                is_formation_ok = (combo_key[0] in allowed[1])

            elif bet_type == "3F":
                from itertools import permutations
                is_formation_ok = any( p[0] in allowed[1] and
                                       p[1] in allowed[2] and
                                       p[2] in allowed[3] for p in permutations(combo_key) )
            elif bet_type == "2F":
                r1, r2          = combo_key
                is_formation_ok = ( (r1 in allowed[1] and r2 in allowed[2]) or
                                    (r2 in allowed[1] and r1 in allowed[2])    )
            elif bet_type == "KK":
                r1, r2          = combo_key
                patterns        = [(1,2), (2,1), (1,3), (3,1), (2,3), (3,2)]
                is_formation_ok = any( r1 in allowed[p[0]] and
                                       r2 in allowed[p[1]] for p in patterns )
            elif bet_type == "FF":
                r1              = combo_key[0]
                is_formation_ok = ( r1 in allowed[1] or
                                    r1 in allowed[2] or
                                    r1 in allowed[3]    )

            if not is_formation_ok: return True

            combo_set        = set(combo_key)
            remaining_slots  = 3 -len(combo_set)
            must_and_targets = {b for b in range(1, 7) if self.mustin.get(b, {}).get(1)}
            needed_and       = must_and_targets - combo_set

            if len(needed_and) > remaining_slots:
                return True

            must_or_targets = {b for b in range(1, 7) if self.mustin.get(b, {}).get(2)}

            if must_or_targets and not (must_or_targets & combo_set):
                return True

            return False

    #================= ベットテーブル更新 ==================
    def _refresh_tree(self):

        for w in self.inner.winfo_children(): w.destroy()
        self.tbl_rows.clear()

        valid_odds = []

        for ri, row_data in enumerate(self.selected):
            bt, key, label = row_data[0], row_data[1], row_data[2]
            alloc_str      = row_data[3] if len(row_data) > 3 else ""
            odds_str       = self._current_odds_str(bt, key)
            v              = parse_odds_min(odds_str)

            if v > 0: valid_odds.append(v)

            row_bg = TBL_BG if ri % 2 == 0 else ALT_BG
            row_fr = cFr(self.inner, bg=row_bg, H=CELL_H)
            row_fr._grid(R=ri*2, C=0, Stk="ew") ;row_fr.grid_propagate(False)

            for ci, (_, w, _) in enumerate(self._COL_DEF):
                row_fr.Cconf(ci, Min=w)

            cBtn( row_fr, text="×", font=(GUI,8,BD), fg="#CC2222", bg=row_bg, Bd=(1,GR),
                  Com=lambda b=bt, k=key:self._delete_row(b, k) 
                 )._grid(R=0, C=0, Stk=ALL)

            cLbl( row_fr, text=self._type_label(bt), bg=row_bg, font=(MUI,9), Anc=CT
                 )._grid(R=0, C=1, Stk=ALL)

            txt = label.split(" ",1)[1] if " " in label else label
            cLbl( row_fr, text=txt, bg=row_bg, font=(MUI,9), Anc=CT
                 )._grid(R=0, C=2, Stk=ALL)

            cLbl( row_fr, text=f"{odds_str}      x", bg=row_bg, font=(MUI,10), Anc=CT, px=4
                 )._grid(R=0, C=3, Stk="e")

            alloc_var = tk.StringVar(value=alloc_str)
            ent       = cSpbx( row_fr, W=1, Txtv=alloc_var, font=(MUI,10), Bd=(1,GR),
                                      Frm=0, To=100, Inc=1, Jst="right", bg="#FFFEF0" )
            ent._grid(R=0, C=4, Stk=ALL, px=(3,0), py=2)

            cLbl( row_fr, text="00 円  =", bg=row_bg, font=(MUI,9), Anc="sw"
                 )._grid(R=0, C=5, Stk=ALL)

            ret_lbl = cLbl(row_fr, text="", bg=row_bg, font=(MUI,10), Anc=CT)
            ret_lbl._grid(R=0, C=6, Stk=ALL, px=(0.10))

            if alloc_str:
                try:
                    amt = int(alloc_str) *100
                    ret_lbl.config(text=f"{round(amt * parse_odds_min(odds_str)):,} 円   ")
                except: pass
            #-----------------
            def _on_alloc_change(*a, idx_=ri, av=alloc_var, os_=odds_str, rl=ret_lbl):
                raw = av.get()
                try:
                    amt = int(raw) *100
                    rl.config(text=f"{round(amt * parse_odds_min(os_)):,} 円   ")
                except:
                    rl.config(text="")

                if idx_ < len(self.selected):
                    old_ = self.selected[idx_]
                    self.selected[idx_] = (old_[0], old_[1], old_[2], av.get())
                self._update_total_bet()
            #-----------------
            alloc_var.trace_add("write", _on_alloc_change)

            self.tbl_rows.append((alloc_var, ret_lbl, bt, key, odds_str))

        if self.selected:
            cFr( self.inner, bg=SEP_C, H=1
                )._grid(R=len(self.selected)*2, C=0, Cspan=6, Stk="ew")

        self.inner.grid_columnconfigure(0, minsize=sum(w for _, w, _ in self._COL_DEF))

        self.lbl_count.config(text=f"{len(self.selected)} 点")
        self._update_total_bet()

        if valid_odds:
            sv    = synthetic_odds(valid_odds)
            color = "red" if sv <= 1.0 else ("#FFD700" if sv <= 1.5 else "#00DD88")
            self.lbl_synth.config(text=f"{sv:.1f}", fg=color, font=(MUI,11))
        else:
            self.lbl_synth.config(text="- -.-", fg="white", font=(MUI,11))

    #-------------------------------------------------------
    def _type_label(self, bt:str) -> str:

        return {  "TT":"単勝",  "FF":"複勝", "KK":"拡連複",
                  "2T":"2連単", "2F":"2連複",
                  "3F":"3連複", "3T":"3連単"                }.get(bt, bt)

    #-------------------------------------------------------
    def _update_total_bet(self):

        total  = 0
        divids = []

        for alloc_var, ret_lbl, bt, key, odds_str in self.tbl_rows:
            raw = alloc_var.get()
            try:
                amt     = int(raw) *100
                total  += amt
                ret_val = round(amt * parse_odds_min(odds_str))
                divids.append(ret_val)
            except: pass

        self.total_bet.config(text=f"{total:,} 円" if total else "")

        if divids:
            hi = max(divids)
            lo = min(divids)
            self.high_divid.config(text=f"{hi:,} 円")
            self.low_divid.config( text=f"{lo:,} 円")
            hi_m  = hi - total
            lo_m  = lo - total
            hi_fg = "#00DD88" if hi_m >= 0 else "#FF6666"
            lo_fg = "#00DD88" if lo_m >= 0 else "#FF6666"
            self.high_marjin.config(text=f"{hi_m:+,} 円", fg=hi_fg)
            self.low_marjin.config( text=f"{lo_m:+,} 円", fg=lo_fg)
        else:
            self.high_divid.config( text="")
            self.low_divid.config(  text="")
            self.high_marjin.config(text="", fg=HDR_FG)
            self.low_marjin.config( text="", fg=HDR_FG)

    #-------------------------------------------------------
    def _current_odds_str(self, bet_type:str, key:tuple) -> str:

        if bet_type in ("2F", "3F", "KK"):
            key_n = tuple(sorted(key))
        else:
            key_n = tuple(key)

        if bet_type in ("TT", "FF"):
            v = self.odds_data.get(bet_type, {}).get(key_n[0], "")
            return v.replace("-", " - ") if isinstance(v, str) else ""

        src = self.odds_data.get(bet_type, {})

        if   key   in src:                v = src.get(key, "")
        elif key_n in src:                v = src.get(key_n, "")
        elif tuple(reversed(key)) in src: v = src.get(tuple(reversed(key)), "")
        else:                             v = ""

        return v.replace("-", " - ") if isinstance(v, str) else ""

    #---------------- サブパネル構築 -----------------------
    def _build_sub_panel(self):

        self.sub_pannel_widgets = {}
        bet_types = [("3T", "3 連単"), ("3F", "3 連複"), ("2T", "2 連単")]

        for row, (bt, title) in enumerate(bet_types):

            cLbl( self.sub_pannel, text=f"{title} 有効数 :", font=(MUI,9), bg=PANEL_BG, Anc="e"
                 )._grid(R=row,  C=0, py=1, Stk=ALL)

            lbl_cnt = cLbl(self.sub_pannel, text="  0 点", font=(MUI,9,BD), bg=PANEL_BG, Anc="e", W=5)
            lbl_cnt._grid(R=row, C=1, py=1, Stk="w")

            cLbl(self.sub_pannel, text="合成オッズ :", font=(MUI,9), bg=PANEL_BG, Anc="e"
                 )._grid( R=row, C=2, px=(15,0), py=1, Stk=ALL)
            lbl_syn = cLbl(self.sub_pannel, text="--.-", font=(MUI,9,BD), bg=PANEL_BG, Anc="e", W=4)
            lbl_syn._grid(R=row, C=3, px=(0,8), py=1, Stk="w")

            btn_sel = cBtn( self.sub_pannel, text="全選択", font=(MUI,8), bg="#4A6A9A", fg="white",
                             Rel=RA, Com=lambda b=bt: self._select_all_valid(b) )
            btn_sel._grid(R=row, C=4, py=1)

            self.sub_pannel_widgets[bt] = {"count":lbl_cnt, "synth":lbl_syn}

    #---------------- サブパネル更新 -----------------------
    def _update_sub_panel(self):

        if not hasattr(self, "sub_pannel_widgets"):
            return

        for bt, widgets in self.sub_pannel_widgets.items():
            valid_odds = []
            valid_count = 0

            for ref_key, meta in self.grid_items.items():
                if meta["bet_type"] != bt:
                    continue

                key = meta["key"]
                odds_str = self._current_odds_str(bt, key)
                v = parse_odds_min(odds_str)
                cut = self._is_cut(key, bt)

                if v > 0 and odds_str != "欠場" and not cut:
                    valid_count += 1
                    valid_odds.append(v)

            widgets["count"].config(text=f"{valid_count:>3} 点")

            if valid_odds:
                sv = synthetic_odds(valid_odds)
                color = "red" if sv <= 1.0 else ("black" if sv <= 2.0 else "blue")
                widgets["synth"].config(text=f"{sv:.2f}", fg=color)
            else:
                widgets["synth"].config(text="ーー.ー", fg="#222222")

    #---------------- 全選択処理 ---------------------------
    def _select_all_valid(self, bet_type: str):

        changed = False

        for ref_key, meta in self.grid_items.items():
            bt = meta["bet_type"]
            if bt != bet_type:
                continue

            key = meta["key"]
            odds_str = self._current_odds_str(bt, key)
            v = parse_odds_min(odds_str)
            cut = self._is_cut(key, bt)

            if v > 0 and odds_str != "欠場" and not cut:
                if not any(s[0] == bt and s[1] == key for s in self.selected):
                    self.selected.append((bt, key, meta["title"], ""))
                    changed = True

        if changed:
            self._refresh_grid_cells()
            self._refresh_tree()

    # ----------------------------------
    def _fetch_Players(self, date:str, venue_id:int, race_no:int):

        sql = """
            SELECT rp.frame_no      AS fr_no,
                   p.name           AS name
              FROM players p
              JOIN Race_programs rp ON p.player_id = rp.player_id
             WHERE rp.date     =?
               AND rp.venue_id =? 
               AND rp.race_no  =?
          ORDER BY frame_no
             """
        rows         = dal.fetch_all(sql, (date, venue_id, race_no))
        self.players = {i:p for i, p in rows} if rows else {}

    # ----------------------------------
    def _fetch_deadline(self, date:str, venue_id:int, race_no:int):

        sql = """
            SELECT deadline_vote AS dline
              FROM Race_programs
             WHERE date     =?
               AND venue_id =? 
               AND race_no  =?
             """
        out = dal.fetch_one(sql, (date, venue_id, race_no))

        return out

    # ----------------------------------
    def _on_charge(self, reload:bool=False):

        amount = None
        if not reload:
            for amt, is_sel in self.amount.items():
                if is_sel:
                    amount = amt
                    break

            if not amount:
                messagebox.showwarning("入金", "入金する金額を選択してください。")
                return

            venue_name = VENUES[self.venue_id]
            if not messagebox.askyesno("入金確認", f"【 {amount:,} 円 】入金を行いますか？"):
                return

        k  = os.environ.get("MBRACE_KANYUSHA", "")
        a  = os.environ.get("MBRACE_ANSYO", "")
        ap = os.environ.get("MBRACE_AUTHPW", "")
        bp = os.environ.get("MBRACE_BETPW", "")

        if not all([k, a, ap, bp]):
            messagebox.showerror("設定エラー", "加入者番号・暗証番号・パスワードが環境変数に設定されていません。")
            return
        kw   = "入金処理" if not reload else "残高確認"
        prog = tk.Toplevel(self)
        prog.title(f"{kw}")
        prog.geometry("260x80+2000+600")
        prog.resizable(False, False)
        prog.grab_set()
        cLbl(prog, text=f"テレボートへ{kw}中...", font=(MUI,10), py=16).pack()
        #-----------
        def _charge_worker():
            buyer = None
            try:
                buyer = SeleniumBuyer( kanyusha_no=k,
                                          ansyo_no=a,
                                           auth_pw=ap,
                                            bet_pw=bp,
                                          headless=False,
                                           timeout=10     )
                buyer.login(venue_id=self.venue_id)
                new_balance = buyer.execute_charge(amount=amount, reload=reload)

                self.after(0, lambda:self._complete_charge(prog, new_balance, amount, reload))

            except Exception as e:
                self.after(0, lambda:(prog.destroy(), messagebox.showerror("エラー", f"{e}")))
            finally:
                if buyer:
                    buyer.shutdown()
        #-----------
        threading.Thread(target=_charge_worker, daemon=True).start()

    # ----------------------------------
    def _complete_charge(self, prog_dlg, new_balance:str, amount:int, reload:bool):

        if prog_dlg:
            try: prog_dlg.destroy()
            except Exception: pass

        self.remain.config(text=new_balance)
        if not reload:
            messagebox.showinfo("入金完了", f"{amount:,}円 入金\n残高: {new_balance}")
        else:
            messagebox.showinfo("更新完了", f"\n残高: {new_balance}")
 # ----------------------------------
    def _toggle_amount(self, k: int):

        current_state = self.amount.get(k, False)
        for amt in self.amount:
            self.amount[amt] = False
            
        if not current_state:
            self.amount[k] = True

        self._update_amount_buttons()

    # ----------------------------------
    def _update_amount_buttons(self):

        for btn, k in zip(self.amount_btns, TRANSFER):
            if self.amount.get(k, False):
                btn._config(**YEL2_ON)
            else:
                btn._config(**AMOUNT_BT)

    # ======================== 購入ダイアログ ========================
    def _open_purchase_dialog(self):

        if not self.selected:
            tk.messagebox.showwarning("購入", "購入対象が選択されていません")
            return

        no_amount = [ s[2] for s in self.selected if not (len(s) > 3 and s[3].strip()) ]
        not_int   = [ s[2] for s in self.selected if not s[3].isdigit()]

        if no_amount:
            msg = "金額未入力の組み合わせがあります:\n"
            msg += "\n".join(no_amount[:5])
            if len(no_amount) > 5:
                msg += f"\n…他 {len(no_amount)-5} 件"
            tk.messagebox.showwarning("金額未入力", msg)
            return
        if not_int:
            msg = "金額に数値以外の入力があります:\n"
            msg += "\n".join(not_int[:5])
            if len(not_int) > 5:
                msg += f"\n…他 {len(not_int)-5} 件"
            tk.messagebox.showwarning("入力値無効", msg)
            return

        dlg = tk.Toplevel(self)
        dlg.title("自動購入 設定")
        dlg.geometry("480x450+2000+700")
        dlg.resizable(False, False)
        dlg.grab_set()
        dlg.configure(bg="#f5f5f5")

        cLbl( dlg, text="テレボート 自動購入", font=(GUI,13,BD), bg="#1a5276", fg="white"
             ).pack(fill="x", ipady=8)

        frm = cFr(dlg, bg="#f5f5f5", px=24, py=16) ;frm.pack(fill="both", expand=True)
        #-----------
        def make_row(row, label, show=""):
            cLbl( frm, text=label, font=(MUI,10), bg="#f5f5f5", anchor="w", width=16
                 ).grid(row=row, column=0, sticky="w", pady=5)
            ent = tk.Entry(frm, width=22, font=(MUI,10), show=show, relief=SD, bd=1)
            ent.grid(row=row, column=1, sticky="w", padx=4)
            return ent
        #-----------
        ent_kanyusha = make_row(0, "加入者番号")
        ent_ansyo    = make_row(1, "暗証番号",         show="●")
        ent_authpw   = make_row(2, "認証用パスワード", show="●")
        ent_betpw    = make_row(3, "購入用パスワード", show="●")

        ent_kanyusha.insert(0, os.environ.get("MBRACE_KANYUSHA", ""))
        ent_ansyo.insert(   0, os.environ.get("MBRACE_ANSYO",    ""))
        ent_authpw.insert(  0, os.environ.get("MBRACE_AUTHPW",   ""))
        ent_betpw.insert(   0, os.environ.get("MBRACE_BETPW",    ""))

        opt_frm = tk.Frame(frm, bg="#f5f5f5")
        opt_frm.grid(row=4, column=0, columnspan=2, sticky="w", pady=(10, 4))

        dry_var      = tk.BooleanVar(value=True)
        headless_var = tk.BooleanVar(value=False)

        tk.Checkbutton( opt_frm, text="ドライラン（確認まで・購入なし）",
                             variable=dry_var, bg="#f5f5f5", font=(MUI,9) ).pack(anchor="w")

        tk.Checkbutton( opt_frm, text="ヘッドレス（ブラウザ非表示）",
                        variable=headless_var, bg="#f5f5f5", font=(MUI,9) ).pack(anchor="w")

        n_bets    = sum(1 for s in self.selected if len(s) > 3 and s[3].strip())
        total_yen = 0

        for s in self.selected:
            try:
                total_yen += int(s[3].replace(",", "")) * 100
            except Exception:
                pass

        cLbl( frm, text=f"購入対象  {n_bets} 件   合計  {total_yen:,} 円",
              font=(MUI,10,BD), bg="#f5f5f5", fg="#1a5276" )._grid(R=5, C=0, Cspan=2, py=(6, 4))

        btn_frm = cFr(frm, bg="#f5f5f5") ;btn_frm._grid(R=6, C=0, Cspan=2, py=8)
        #-----------
        def _start():
            k  = ent_kanyusha.get().strip()
            a  = ent_ansyo.get().strip()
            ap = ent_authpw.get().strip()
            bp = ent_betpw.get().strip()
            if not all([k, a, ap, bp]):
                tk.messagebox.showwarning("入力不足", "全項目を入力してください。", parent=dlg)
                return
            dlg.destroy()
            self._run_purchase(k, a, ap, bp, dry_run=dry_var.get(), headless=headless_var.get())
        #-----------
        cBtn( btn_frm, text="購入開始", width=14, bg="#1a5276", fg="white", font=(MUI,10,BD),
                          relief="flat", cursor="hand2", Com=_start ).pack(side="left", padx=6)

        cBtn( btn_frm, text="キャンセル", width=10, font=(MUI,10),
                    relief="flat", cursor="hand2", Com=dlg.destroy ).pack(side="left", padx=6)

    #-------------------------------------------------------
    def _run_purchase( self, kanyu_no:str, ansyo_no:str, auth_pw:str, bet_pw:str,
                                                      dry_run:bool, headless:bool ):

        prog = tk.Toplevel(self)
        prog.title("購入処理中...")
        prog.geometry("280x80+2000+600")
        prog.resizable(False, False)
        prog.grab_set()
        cLbl(prog, text="ログイン・購入処理中...", font=(MUI,10), py=16).pack()

        def _worker():
            buyer = None
            try:
                buyer = SeleniumBuyer( kanyusha_no = kanyu_no,
                                       ansyo_no    = ansyo_no,
                                       auth_pw     = auth_pw,
                                       bet_pw      = bet_pw,
                                       headless    = headless,
                                       timeout     = 10,       )

                buyer.login(venue_id=self.venue_id)

                result = buyer.purchase_all( selected = self.selected,
                                             date_str = self.date,
                                             venue_id = self.venue_id,
                                             race_no  = self.race_no,
                                             dry_run  = dry_run,        )

                self.after(0,lambda r=result: self._show_purchase_result(r, prog))

            except LoginError as e:
                self.after(0,lambda e=e:( prog.destroy(),
                                          tk.messagebox.showerror("ログインエラー", str(e)) ) )
            except ValueError as e:
                self.after(0,lambda e=e:( prog.destroy(),
                                          tk.messagebox.showerror("設定エラー",     str(e)) ) ) 
            except Exception as e:
                self.after(0,lambda e=e:( prog.destroy(),
                                          tk.messagebox.showerror( "エラー",
                                                                   f"{type(e).__name__}: {e}" ) ) )
            finally:
                if buyer: buyer.shutdown()

        th = threading.Thread(target=_worker, daemon=True)
        th.start()

    #-------------------------------------------------------
    def _show_purchase_result(self, result:dict, prog_dlg=None):

        if prog_dlg:
            try: prog_dlg.destroy()
            except Exception: pass

        target  = result["targets"]
        success = result["success"]
        total   = result["total"]
        failed  = result["failed"]
        skip    = result["skipped"]
        dry     = result["dry_run"]
        balance = result["balance"]
        lines = []

        if target:
            lines.append(f"購入 対象  {target} 件")
        if success:
            if dry:
                lines.append(f"ドライラン実行 成功  {len(success)} 件(購入なし)")
            else:
                lines.append(f"購入 成功  {len(success)} 件")

            lines += [f"   {x}" for x in success]
        if total:
            lines.append(total)
        if failed:
            lines.append(f"購入 失敗  {len(failed)} 件")
            lines += [f"   {x}" for x in failed]
        if skip:
            lines.append(f"購入 スキップ  {len(skip)} 件")

        msg = "\n".join(lines) if lines else "処理対象がありませんでした。"

        if failed:
            tk.messagebox.showwarning("購入結果（一部失敗）", msg)
        else:
            tk.messagebox.showinfo("購入結果", msg)

        self.remain.config(text=balance)

#=================== エントリポイント ======================
def main():

    parser = argparse.ArgumentParser(description="ボートレース オッズウィンドウ")
    parser.add_argument("--date",  required=True,           help="YYYY-MM-DD")
    parser.add_argument("--venue", required=True, type=int, help="会場ID 1-24")
    parser.add_argument("--race",  required=True, type=int, help="レース番号 1-12")
    parser.add_argument("--interval", default=1,  type=int, help="更新間隔(分)")
    args = parser.parse_args()

    app = OddsWindow( date         = args.date,
                      venue_id     = args.venue,
                      race_no      = args.race,
                      interval_min = args.interval, )
    app.mainloop()

#===========================================================
if __name__ == "__main__":
    main()