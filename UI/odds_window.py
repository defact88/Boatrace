# -*- coding: utf-8 -*-
# C:\boatrace\UI\odds_window.pyw

import argparse, threading, time, sys, os, sqlite3, logging, json, itertools
import tkinter as tk
from tkinter        import ttk, messagebox as mbox, font as tkfont
from datetime       import timedelta, timezone, date, datetime as dt

import Dal as dal
from Custum_func    import cFr, cLbl, cBtn, cEnt, cCvs, cSpbx, cSrb, cCkbt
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

FRM_COLS = { 1:dict(bg="#FFFFFF", fg="#000000"), 2:dict(bg="#333333", fg="#FFFFFF"),
             3:dict(bg="#D40000", fg="#FFFFFF"), 4:dict(bg="#0066CC", fg="#FFFFFF"),
             5:dict(bg="#FFD400", fg="#000000"), 6:dict(bg="#008A2E", fg="#FFFFFF"), }
FRM_BG = {1:"#FFFFFF",2:"#333333",3:"#D40000",4:"#0066CC",5:"#FFD400",6:"#008A2E"}
FRM_FG = {1:"#000000",2:"#FFFFFF",3:"#FFFFFF",4:"#FFFFFF",5:"#000000",6:"#FFFFFF"}

THRESH = { "3T":1000.0, "3F":100.0, "2T":100.0, "2F":1000.0,
           "TT":1000.0, "FF":100.0, "KK":100.0,              }

COL_DEF  = [ ("×",           25),
             ("賭式",         90),
             ("組合せ",       75),
             ("オッズ ",     115),
             ("ベット",       70),
             ("",             30),
             ("  予想配当",  135), ]

LABELS   = { "TT":"単勝",  "FF":"複勝", "KK":"拡連複",
             "2T":"2連単", "2F":"2連複",
             "3F":"3連複", "3T":"3連単"                }

HIL_BG        = "#FFD700"
BOUGHT_ENT    = "#CDEBC0"
BOUGHT_CUT    = "#A8E6CF"
BOUGHT_BG     = "#E2F7D5"
HIT_BG        = "#ffe7e7"
HIT_BD        = "#ffb4b4"
HIT_BOUGHT_BG = "#ffe5c3"
HIT_BOUGHT_BD = "#FFD700"
INCLUDE_BG    = "#CCE8FF"
CUT_BG        = "#CCCCCC"
CUT_FG        = "#999999"
NORM_BG       = "#FFFFFF"
HDR_FG        = "#FFFFFF"
PANEL_BG      = "#F0F4FA"
TBL_BG        = "#FFFFFF"
ALT_BG        = "#F0F0FF"
SEP_C         = "#CCCCDD"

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
BTN_OFF = dict(bg=BTN_BG, fg=WHITE,  Bd=(1,RA))
GRY_OFF = dict(bg=GRAY1,  fg=BLACK1, Bd=(1,RA))
YEL1_ON = dict(bg=YELL1,  fg=BLACK2, Bd=(1,GR))
YEL2_ON = dict(bg=YELL2,  fg=BLACK2, Bd=(1,SK))
REF_BTN = dict(bg="#4A7ACC", fg="white",font=(MUI,8,BD), Bd=(1,RA))

CHARGE_BT = dict(bg="#23aa9a", fg="black", Bd=(1,RA),    font=(MUI,9,BD))
AMOUNT_BT = dict(bg="#7eb6e3", fg="black", Bd=(1,RA,BD), font=(GUI,8))

ODDS_COMBO_KEYS = {
    "3T": [tuple(int(x) for x in p) for p in itertools.permutations("123456", 3)],
    "3F": [tuple(int(x) for x in p) for p in itertools.combinations("123456", 3)],
    "2T": [tuple(int(x) for x in p) for p in itertools.permutations("123456", 2)],
    "2F": [tuple(int(x) for x in p) for p in itertools.combinations("123456", 2)],
    "TT": [int(x) for x in "123456"],
    "FF": [int(x) for x in "123456"],
    "KK": [tuple(int(x) for x in p) for p in itertools.combinations("123456", 2)],
}

#-----------------------------
def parse_odds(odds_str:str) -> float:

    if not odds_str: return 0.0

    s     = odds_str.replace(" ", "")
    parts = s.split("-")

    try:    return float(parts[0])
    except: return 0.0

# ─── 合成オッズ計算 ───
def synthetic_odds(odd_list:list) -> float:

    s = sum(1.0 / v for v in odd_list if v > 0)
    return round(1.0 / s, 2) if s > 0 else 0.0

#-----------------------------
def grid_conf(fr, W, H):

    fr.Cconf(0, Min=W)
    fr.Rconf(0, Min=H)

#-----------------------------
def combo_to_key(combo:int) -> tuple:

    return tuple(int(ch) for ch in str(combo))

#-----------------------------
def key_to_label(bet_type:str, key:tuple) -> str:

    if bet_type == "3T": return f"{key[0]}ー{key[1]}ー{key[2]}"
    if bet_type == "3F": return f"{key[0]}={key[1]}={key[2]}"
    if bet_type == "KK": return f"{key[0]} ≡ {key[1]}"
    if bet_type == "2T": return f"{key[0]} ー {key[1]}"
    if bet_type == "2F": return f"{key[0]} ＝ {key[1]}"
    return f"{key[0]}"

#===============================================================================
class OddsWindow(tk.Tk):

    def __init__(self, date:str, venue_id:int, race_no:int, interval:int=1, players:dict={}):
        super().__init__()

        self.title("")
        self.geometry("1150x1400+1295+0")
        self.resizable(False, False)
        self.protocol("WM_DELETE_WINDOW", self._on_ow_close)
        self.configure(bg=PANEL_BG)
        self._buyer:"SeleniumBuyer|None" = None

        self.date           = date
        self.venue_id       = venue_id
        self.race_no        = race_no
        self.players        = self._fetch_Players()
        self.odds_data      = { "TT":{}, "FF":{}, "KK":{}, "2T":{}, "2F":{}, "3T":{}, "3F":{} }
        self.result         = []
        self.synchronize    = True
        self.after_id       = None
        self.interval       = interval * 60
        self.var_int        = tk.IntVar(value=1)
        self.selected       = []
        self.bought         = []
        self.name_labels    = {}
        self.tbl_rows       = []
        self.grid_items     = {}
        self.amount_btns    = []
        self.formation_vars = {}
        self.formation_chks = {}
        self.mustin_vars    = {}
        self.mustin_chks    = {}
        self.formation      = {n:{1:False, 2:False, 3:False} for n in range(1,8)}
        self.mustin         = {n:{1:False, 2:False} for n in range(1,7)}
        self.amount         = {1:False, 3:False, 5:False, 10:False}
        self.deadline       = self._fetch_deadline()
        self.fetch_state    = True
        self.loading        = False
        self.final_odds     = False

        self._load_bought()
        self._build_ui()
        self._build_all_grids()

        th = threading.Thread(target=self._read_stdin_loop, daemon=True)
        th.start()

        self.after(200, self._start_fetch)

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
                self.after(0, lambda d=data:self._handle_command(d))
        except Exception:
            pass

    # ----------- 受信コマンド処理 ---------------
    def _handle_command(self, d:dict):

        if self.synchronize:
            state = d.get("state")
            if state == "stop":
                self._on_ow_close()
                return

            if   state ==  "withdraw": self.withdraw()
            elif state == "deiconify": self.deiconify()
 
            _date = d.get("date",  self.date)
            venue = d.get("venue", self.venue_id)
            race  = d.get("race",  self.race_no)

            changed = (_date != self.date or int(venue) != self.venue_id or int(race) != self.race_no)

            if changed and not self.loading:
                self.date     = _date
                self.venue_id = int(venue)
                self._switch_race(int(race))

    # ---------------- ウィンドウ終了処理 ------------------
    def _on_ow_close(self):

        if self.after_id:
            self.after_cancel(self.after_id)
            self.after_id = None
        try:
            print("destroyed", flush=True)
            self.destroy()
        except Exception: pass

    #====================== UI 構築 ========================
    def _build_ui(self):

        root = cFr(self, W=1150, H=1395) ;root._grid(py=(0,5))

        fr_hedr = cFr(root, W=1150, H=35,   bg=HDR_BG)   ;fr_hedr._grid(R=0, C=0)
        fr_top  = cFr(root, W=1150, H=1035, bg=PANEL_BG)  ;fr_top._grid(R=1, C=0)
        fr_btm  = cFr(root, W=1150, H=325,  bg="#ECEEF5") ;fr_btm._grid(R=2, C=0)

        tb_L = cFr(fr_hedr, bg=HDR_BG, W=735, H=30) ;tb_L._grid(R=0, C=0, py=3)
        tb_R = cFr(fr_hedr, bg=HDR_BG, W=415, H=30) ;tb_R._grid(R=0, C=1, py=3)

        tb_L.Rconf(0, Min=30)

        d     = dt.fromisoformat(self.date).strftime("%Y 年 %#m 月 %#d 日")
        venue = VENUES[self.venue_id]

        self.lbl_title1 = cLbl(tb_L, text=f"{venue}",          **HDR_BF, font=(MUI,8,BD))
        self.lbl_title2 = cLbl(tb_L, text=f"{self.race_no} R", **HDR_BF, font=(MUI,8,BD))
        self.lbl_title1._grid(R=0, C=0, px=8)
        self.lbl_title2._grid(R=0, C=1, px=(5,25))

        self._race_btns = {}
        for rno in range(1, 13):
            tb_L.Cconf(rno+1, Min=48)
            btn = cBtn( tb_L, W=6, text=f"{rno:2} R", **BTN_OFF, font=(MUI,7,BD),
                        Com=lambda r=rno:self._switch_race(r), px=2)
            btn._grid(R=0, C=rno+1, px=2, py=(1,0), Stk="N")
            self._race_btns[rno] = btn
        self._update_race_btn_style()

        cLbl(tb_R, text="更新間隔", **HDR_BF, font=(MUI,8), Anc="w" )._grid(R=0, C=0, px=3)
        cSpbx( tb_R, W=3, Jst="right", Frm=1, To=10, Txtv=self.var_int, font=(MUI,8)
                                                                    )._grid(R=0, C=1, py=5)
        cLbl(tb_R, text="分",       **HDR_BF, font=(MUI,8)          )._grid(R=0, C=2, px=2)
        self.lbl_next = cLbl(tb_R, W=24, text="", bg=HDR_BG, fg="#AADDFF", font=(MUI,9,BD))
        self.lbl_next._grid(                                                R=0, C=3)
        cBtn( tb_R, text=" 更 新 ", Com=self._start_fetch, **REF_BTN)._grid(R=0, C=4, py=5)
        self.bt_sync = cBtn( tb_R, text=" 同 期 ", font=(MUI,8,BD), **YEL2_ON,
                             Com=self._toggle_sync )
        self.bt_sync._grid(                                     py=5, px=5, R=0, C=5)

        self.grid_frame = cFr(fr_top, W=1150, H=1035, bg=PANEL_BG)
        self.grid_frame._grid()

        # 下部パネル
        fr_table = cFr(fr_btm, W=570, H=325, bg="#ECEEF5", Bd=(1,GR))
        fr_filtr = cFr(fr_btm, W=240, H=325, bg="#883333")
        fr_ctrl  = cFr(fr_btm, W=340, H=325, bg=HDR_BG,    Bd=(1,GR))

        fr_table._grid(R=0, C=0, px=1, py=2)
        fr_filtr._grid(R=0, C=1, px=1, py=2)
        fr_ctrl._grid( R=0, C=2, px=1, py=2)

        fr_hdr  = cFr(fr_filtr, bg=HDR_BG,    Bd=(1,GR))
        fr_fmt  = cFr(fr_filtr, bg="#2A6632", Bd=(1,GR), px=3)
        fr_must = cFr(fr_filtr, bg="#883333", Bd=(1,GR), px=5)

        fr_hdr._pack( side="top",  fill="x",              Anc=CT)
        fr_fmt._pack( side="left", fill="both", Exp=True, Anc="w")
        fr_must._pack(side="left", fill="both", Exp=True, Anc="w")

        cLbl( fr_hdr,  text="FILTER", py=2, font=(MUI,9),   fg="white", bg=HDR_BG
             )._pack(side="top", fill="both")

        cLbl( fr_fmt,  text="FORMATION",   font=(MUI,9,BD), fg=HDR_FG,  bg="#2A6632"
             )._grid(R=0, C=0, Cspan=3)

        cLbl( fr_must, text="  MUST IN  ", font=(MUI,9,BD), fg="white", bg="#883333"
             )._grid(R=0, C=0, Cspan=2, py=2)

        # FORMATION
        for i in range(1,4):
            cLbl( fr_fmt, text=f"{i}着", font=(MUI,9), fg=HDR_FG, bg="#2A6632", px=10
                 )._grid(R=1, C=i-1, py=2)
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
                   padx=1, Anc=CT )._grid(R=1, C=i-1, py=(0,2))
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

        fr1 = cFr(fr_ctrl, W=398, H=41, bg=HDR_BG) ;fr1._grid(R=0, C=0,       py=(8,0))
        fr2 = cFr(fr_ctrl, W=398, H=35, bg=HDR_BG) ;fr2._grid(R=1, C=0, px=5, py=6)
        fr3 = cFr(fr_ctrl, W=398, H=31, bg=HDR_BG) ;fr3._grid(R=2, C=0, px=6, py=2)
        fr4 = cFr(fr_ctrl, W=398, H=31, bg=HDR_BG) ;fr4._grid(R=3, C=0, px=6, py=(2,8))
        fr5 = cFr(fr_ctrl, W=398, H=32, bg=HDR_BG) ;fr5._grid(R=4, C=0, px=6, py=(4,0))
        fr6 = cFr(fr_ctrl, W=398, H=32, bg=HDR_BG) ;fr6._grid(R=5, C=0, px=6, py=(0,2))
        fr7 = cFr(fr_ctrl, W=398, H=33, bg=HDR_BG) ;fr7._grid(R=6, C=0, px=6, py=2)
        fr8 = cFr(fr_ctrl, W=398, H=33, bg=HDR_BG) ;fr8._grid(R=7, C=0, px=6, py=2)

        self.ent_equal_bet = cEnt(fr3, W= 8, Jst="right", Txtv=tk.IntVar(value=1), font=(MUI,9))
        self.ent_equal_div = cEnt(fr4, W= 8, Jst="right",          font=(MUI,9))
        self.low_divid     = cLbl(fr5, W=10, text="",      **opt1, font=(MUI,10))
        self.high_divid    = cLbl(fr5, W=10, text="",      **opt1, font=(MUI,10))
        self.low_marjin    = cLbl(fr6, W=10, text="",      **opt1, font=(MUI,10))
        self.high_marjin   = cLbl(fr6, W=10, text="",      **opt1, font=(MUI,10))
        self.lbl_count     = cLbl(fr7, W= 4, text="0 点",  **opt1, font=(MUI,10))
        self.lbl_synth     = cLbl(fr7, W= 5, text="- -.-", **opt1, font=(MUI,11))
        self.total_bet     = cLbl(fr8, W= 7, text="",      **opt1, font=(MUI,10))

        self.ent_equal_div.insert(1, "")

        opt1 |= dict(font=(MUI,10))
        base = dict(bg=HDR_BG, fg="white", font=(MUI,8))

        cBtn( fr1, W=6, text="更新", font=(MUI,8), bg="#666688", fg="white", Bd=(1,RA),
              Com=lambda:self._on_charge(True))._grid(R=0, C=0, px=10, py=7)

        cLbl(fr1, text="残高", **base)._grid(         R=0, C=1, px=(10,0))
        self.remain = cLbl(fr1, W=9, Anc="e", text="1億", **opt1, px=3, Bd=(1,GR))
        self.remain._grid(                            R=0, C=2, px=5, py=5)
        cLbl(fr1, text="円", **base, py=6)._grid(     R=0, C=3, px=(0,35))
        cBtn( fr1, W=8, text="購  入", bg="yellow", fg="black", font=(MUI,9,BD), Bd=(1,RA),
              Com=self._open_purchase_dialog)._grid(  R=0, C=4, px=4, py=5)

        for c, k in enumerate([1,3,5,10]):
            btn = cBtn( fr2, W=6, text=f"{k},ooo 円", px=6, **AMOUNT_BT,
                                    Com=lambda k=k:self._toggle_amount(k) )
            btn._grid(R=0, C=c, px=2, py=4)
            self.amount_btns.append(btn)

        cBtn(fr2, W=8, text="入 金", py=3, **CHARGE_BT,
                Com=lambda:self._on_charge())._grid(R=0, C=4, px=(18,0), py=2)

        cLbl(fr3,  text="一律 配分",  **base)._grid(R=0, C=0, px=25)
        self.ent_equal_bet._grid(                   R=0, C=1, px=3, py=6)
        cLbl(fr3,  text="00 円",      **base)._grid(R=0, C=2)
        cBtn( fr3, W=8, text="配分実行", **opt3, Com=self._exec_equal_bet
             )._grid(                               R=0, C=3, px=(45,0), py=3)

        cLbl(fr4,  text="均等 配分",  **base)._grid(R=0, C=0, px=25)
        self.ent_equal_div._grid(                   R=0, C=1, px=3, py=6)
        cLbl(fr4,  text="00 円",      **base)._grid(R=0, C=2, Stk="w")
        cBtn( fr4, W=8, text="配分実行", **opt3, Com=self._exec_equal_divide
             )._grid(                               R=0, C=3, px=(45,0), py=3)

        cLbl(fr5, text="期待 配当 :", **base)._grid(R=0, C=0, px=8)
        self.low_divid._grid(                       R=0, C=1)
        cLbl( fr5, text="～",         **base)._grid(R=0, C=2)
        self.high_divid._grid(                      R=0, C=3)

        cLbl(fr6, text="期待 収支 :", **base)._grid(R=0, C=0, px=8)
        self.low_marjin._grid(                      R=0, C=1)
        cLbl(fr6, text="～",          **base)._grid(R=0, C=2)
        self.high_marjin._grid(                     R=0, C=3)

        cLbl(fr7, text="ベット総数:", **opt2)._grid(R=0, C=0, px=( 0,30))
        self.lbl_count._grid(                       R=0, C=1)
        cLbl(fr7, text="合成オッズ:", **opt2)._grid(R=0, C=2, px=(30,10))
        self.lbl_synth._grid(                       R=0, C=3)

        cLbl(fr8, text="ベット 総額:",**opt2)._grid(R=0, C=0, px=(0,10))
        self.total_bet._grid(                       R=0, C=1)

        cBtn( fr8, W=8, text="クリア", font=(MUI,9), bg="#666688", fg="white", Bd=(1,RA),
              Com=self._clear_alloc)._grid(         R=0, C=3, px=(110,0))

        # ベット一覧テーブル
        tbl_hdr = cFr(fr_table, W=545, H= 24, bg=HDR_BG)    ;tbl_hdr._grid(R=0, C=0)
        tbl_frm = cFr(fr_table, W=568, H=295, bg="#ECEEF5") ;tbl_frm._grid(R=1, C=0)

        tbl_hdr.Rconf(0, Min=24)
        for c, (txt, w) in enumerate(COL_DEF):
            tbl_hdr.Cconf(c, Min=w)
            if c == 0: continue 
            cLbl(tbl_hdr, text=txt, bg=HDR_BG, fg=HDR_FG, font=(GUI,8,BD))._grid(R=0, C=c)

        cBtn( tbl_hdr, text="x", bg="#884444", fg="white", font=(GUI,8,BD),
                   Com=self._clear_all_sel )._grid(R=0, C=0, ipx=2)

        self.canvas = cCvs(tbl_frm, W=540, H=295, bg=TBL_BG, highlightthickness=0)
        self.scrlb  = cSrb(tbl_frm, orient="vertical", command=self.canvas.yview)
        self.inner  = cFr(self.canvas, bg=TBL_BG)
        self.canvas.config(yscrollcommand=self.scrlb.set)

        self.canvas._grid(R=0, C=0, Stk=ALL)
        self.scrlb._grid(R=0, C=1, Stk="ns")

        self.window = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        #------
        def _on_conf(event=None):
            self.canvas._config(scrollregion=self.canvas.bbox("all"))
            self.canvas.itemconfig(self.window, width=self.canvas.winfo_width())
        #------
        def _on_mousewheel(e):
            if self.inner.winfo_reqheight() > self.canvas.winfo_height():
                hovered_widget = e.widget.winfo_containing(e.x_root, e.y_root)
                if hovered_widget:
                    self.canvas.yview_scroll(int(-1 *(e.delta / 120)), "units")
        #-----------
        self.bind("<MouseWheel>", _on_mousewheel)
        self.inner.bind("<Configure>", _on_conf)
        self.canvas.bind("<Configure>", _on_conf)

        self.inner.Cconf(0, Min=540)

        self.tbl_rows = []

    #================ オッズグリッド構築 ===================
    def _build_all_grids(self):  # W=1150, H=1035

        blk1 = cFr(self.grid_frame, W=782, H=662, bg=PANEL_BG)
        blk2 = cFr(self.grid_frame, W=803, H=350, bg=PANEL_BG)
        blkR = cFr(self.grid_frame, W=325, H=740, bg=PANEL_BG)

        blk3 = cFr(blkR, W=130, H=920, bg=PANEL_BG)
        blk4 = cFr(blkR, W=130, H=470, bg=PANEL_BG)
        blk5 = cFr(blkR, W=130, H=200, bg=PANEL_BG)
        blk6 = cFr(blkR, W=130, H=200, bg=PANEL_BG)

        blk1._grid(R=0, C=0,          px=(25,4), py=(4,10))
        blk2._grid(R=1, C=0,          px=4, py=0)
        blkR._grid(R=0, C=1, Rspan=2, px=0, py=0)

        blk3._grid(R=0, C=0, Rspan=3, px=(25,0), py=( 4,5))
        blk4._grid(R=0, C=1,          px=(20,0), py=( 4,0))
        blk5._grid(R=1, C=1,          px=(20,0), py=(10,0))
        blk6._grid(R=2, C=1,          px=(20,0), py=(10,0))

        self._build_3T(blk1)
        self._build_3F_KK(blk2)
        self._build_2T(blk3)
        self._build_2F(blk4)
        self._build_others(blk5, "単勝", "TT")
        self._build_others(blk6, "複勝", "FF")

        self.sub_pannel = cFr(blkR, bg=PANEL_BG)
        self.sub_pannel._grid(R=3, C=0, Cspan=2, px=(10,0), py=(5,2))
        self.sub_pannel.grid_propagate(True)

        self.sub_pannel.Cconf(0, Min=30) ;self.sub_pannel.Rconf(0, Min=30)
        self.sub_pannel.Cconf(1, Min=15) ;self.sub_pannel.Rconf(1, Min=30)
        self.sub_pannel.Cconf(2, Min=35) ;self.sub_pannel.Rconf(2, Min=30)
        self.sub_pannel.Cconf(3, Min=35)
        self.sub_pannel.Cconf(4, Min=60)

        self._build_sub_panel()

    #------- ブロック共通フレーム ------
    def _block_header(self, parent, title:str, W:int) -> cFr:

        hdr = cFr(parent, W=W, H=20, bg=HDR_BG) ;hdr._grid(R=0, C=0)
        grid_conf(hdr, W, 20)
        cLbl(hdr, text=title, **HDR_BF, font=(MUI,8))._grid(R=0, C=0)

        return parent

    #----------------------- 3連単 -------------------------
    def _build_3T(self, parent):

        self._block_header(parent, "3連単", 780)
        fr = cFr(parent, W=780, H=640, Bd=(1,GR)) ;fr._grid(R=1, C=0)
        boats = [1,2,3,4,5,6]

        for col, b1 in enumerate(boats):

            nfr = cFr(fr, W=130, H=40,  Bd=(1,GR)) ;nfr._grid(R=0, C=col)
            fr1 = cFr(fr, W=130, H=600, Bd=(1,GR)) ;fr1._grid(R=1, C=col)

            nfr.Rconf(0, Min=16) ;nfr.Cconf(0, Min=130)
            nfr.Rconf(1, Min=24)

            cLbl(nfr, text=str(b1), font=(MUI,8,BD), **FRM_COLS[b1])._grid(R=0, C=0)
            nlbl = cLbl(nfr, text=self.players[b1], font=(MUI,9,BD), **FRM_COLS[b1])
            nlbl.place(y=15, x=0, width=130, height=24)
            self.name_labels[b1] = nlbl

            boats2 = [b for b in boats if b !=b1]
            for r, b2 in enumerate(boats2):

                fr2 = cFr(fr1, W=130, H=120) ;fr2._grid(R=r, C=0)
                fr2.Cconf(0, Min=20) ;fr2.Cconf(1, Min=20) ;fr2.Cconf(2, Min=90)
                cLbl(fr2, text=b2, font=(MUI,9,BD), **FRM_COLS[b2])._grid(R=0, C=0, Rspan=4)

                boats3 = [b for b in boats2 if b !=b2]
                for r2, b3 in enumerate(boats3):

                    fr2.Rconf(r2, Min=30)
                    cLbl(fr2, text=b3, font=(MUI,9,BD), **FRM_COLS[b3])._grid(R=r2, C=1)
      
                    key   = (b1, b2, b3)
                    label = f"{b1}ー{b2}ー{b3}"

                    self._grid_data_cell(fr2, r2, 2, "3T", key, label, 1)

    #------------------------ 3連複 ------------------------
    def _build_3F_KK(self, parent):

        WIDTH = [20, 20, 90]

        self._block_header(parent, "3連複 / 拡連複", 803)
        fr = cFr(parent, W=803, H=330, Bd=(1,GR)) ;fr._grid(R=1, C=0)

        for c in range(19):
            fr.Cconf(c, Min=WIDTH[c %3])
        for r in range(11):
            fr.Rconf(r, Min=30)

        for col, b1 in enumerate(range(1,5)):
            cLbl( fr, text=b1, font=(MUI,9,BD), **FRM_COLS[b1], Bd=(1,GR)
                 )._grid(R=0, C=col*3, Cspan=3)

            row = 1
            for b2, spn in zip(range(2+col, 6), (range(4-col,0, -1))):
                cLbl( fr, text=b2, font=(MUI,9,BD), Bd=(1,GR), **FRM_COLS[b2]
                     )._grid(R=row, C=col*3, Rspan=spn)

                for b3 in range(b2+1, 7):
                    cLbl( fr, text=b3, font=(MUI,9,BD), Bd=(1,GR), **FRM_COLS[b3]
                         )._grid(R=row, C=col*3 +1)

                    key   = (b1, b2, b3)
                    label = f"{b1}={b2}={b3}"
                    self._grid_data_cell(fr, row, col*3+2, "3F", key, label, 1)

                    row += 1

        #----------- 拡連複 ------------

        for i, (row, b1) in enumerate(zip(range(9,4, -1), range(5,0, -1))):
            cLbl( fr, text=b1, font=(MUI,9,BD), Bd=(1,GR), **FRM_COLS[b1]
                 )._grid(R=row, C=i*3 +4, Cspan=3)

            for i2, b2 in enumerate(range(6-i,7), 1):
                cLbl( fr, text=b2, font=(MUI,9,BD), Bd=(1,GR), **FRM_COLS[b2]
                     )._grid(R=row +i2, C=i*3 +4)

                key   = (b1, b2)
                label = f"{b1} ≡ {b2}"

                self._grid_data_cell(fr, row+i2, i*3+5, "KK", key, label, 2)

    #----------------------- 2連単 -------------------------
    def _build_2T(self, parent):

        self._block_header(parent, "2連単", 130)
        fr = cFr(parent, W=130, H=920, bg=PANEL_BG) ;fr._grid(R=1, C=0)

        for c, min in enumerate([20,20,90]):
            fr.Cconf(c, Min=min)

        for row, b1 in enumerate(range(1, 7)):
            cLbl( fr, text=b1, font=(MUI,9,BD), Bd=(1,GR), **FRM_COLS[b1]
                 )._grid(R=row *5, C=0, Rspan=5)

            for row2,  b2 in enumerate([b for b in range(1,7) if b != b1]):
                fr.Rconf(row *5 +row2, Min=30)
                cLbl( fr, text=b2, font=(MUI,9,BD), Bd=(1,GR), **FRM_COLS[b2]
                     )._grid(R=row *5 +row2, C=1)

                key   = (b1, b2)
                label = f"{b1} ー {b2}"

                self._grid_data_cell(fr, row*5+row2, 2, "2T", key, label)

    #------------------------ 2連複 ------------------------
    def _build_2F(self, parent):

        self._block_header(parent, "2連複", 130)
        fr = cFr(parent, W=130, H=450, bg=PANEL_BG) ;fr._grid(R=1, C=0)

        for c, min in enumerate([20,20,90]):
            fr.Cconf(c, Min=min)
        row   = 0
        for i, b1 in enumerate(range(1, 6)):
            cLbl( fr, text=b1, font=(MUI,9,BD), Bd=(1,GR), **FRM_COLS[b1]
                 )._grid(R=row, C=0, Rspan=5 -i)

            for b2 in range(2+i, 7):
                fr.Rconf(row, Min=30)
                cLbl(fr, text=b2, font=(MUI,9,BD), Bd=(1,GR), **FRM_COLS[b2])._grid(R=row, C=1)

                key   = (b1, b2)
                label = f"{b1} ＝ {b2}"

                self._grid_data_cell(fr, row, 2, "2F", key, label)

                row += 1

    #--------------------- 単勝/複勝 -----------------------
    def _build_others(self, parent, bt_str, bet_type):

        self._block_header(parent, bt_str, 130)
        fr = cFr(parent, W=130, H=200, bg=PANEL_BG) ;fr._grid(R=1, C=0)

        fr.Cconf(0, Min=20) ;fr.Cconf(1, Min=110)
        for row, b1 in enumerate(range(1, 7)):
            fr.Rconf(row, Min=30)
            cLbl( fr, text=b1, **FRM_COLS[b1], Bd=(1,GR), font=(MUI,9,BD))._grid(R=row, C=0)

            key   = (b1,)
            label = f"{b1}"

            self._grid_data_cell(fr, row, 1, bet_type,  key, label)

    #-------------------------------------------------------
    def _grid_data_cell(self, fr, row, col, bt, key, lbl, span=1):

        cell = cLbl(fr ,Anc="e", bg=NORM_BG, fg="#222222", Bd=(1,GR), font=(MUI,10), px=7)
        cell._grid(R=row, C=col, Cspan=span)

        self.grid_items[(bt, key)] = {"bet_type":bt, "key":key, "label":lbl, "cell":cell}

    #---------------- サブパネル構築 -----------------------
    def _build_sub_panel(self):

        self.sub_pannel_widgets = {}
        bet_types = [("3T", "3 連単"), ("3F", "3 連複"), ("2T", "2 連単")]

        for row, (bt, title) in enumerate(bet_types):

            cLbl( self.sub_pannel, text=f"{title} 有効数 :", font=(MUI,9), bg=PANEL_BG, Anc="e"
                 )._grid(R=row,  C=0, py=1)

            lbl_cnt = cLbl(self.sub_pannel, text="  0 点", font=(MUI,9,BD), bg=PANEL_BG, Anc="e", W=5)
            lbl_cnt._grid(R=row, C=1, py=1, Stk="w")

            cLbl(self.sub_pannel, text="合成オッズ :", font=(MUI,9), bg=PANEL_BG, Anc="e"
                 )._grid( R=row, C=2, px=(15,0), py=1)
            lbl_syn = cLbl(self.sub_pannel, text="--.-", font=(MUI,9,BD), bg=PANEL_BG, Anc="e", W=4)
            lbl_syn._grid(R=row, C=3, px=(0,8), py=1, Stk="w")

            cBtn( self.sub_pannel, text="全選択", font=(MUI,8), bg="#4A6A9A", fg="white",
                   Rel=RA, Com=lambda b=bt:self._select_all_valid(b) )._grid(R=row, C=4, py=1)

            self.sub_pannel_widgets[bt] = {"count":lbl_cnt, "synth":lbl_syn}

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

    #-------------------------------------------------------
    def _set_check_var(self, var_dict:dict, key:tuple, value:bool):

        var = var_dict.get(key)
        if var is not None:
            var.set(bool(value))

    #---------------------- 一律配分 -----------------------
    def _exec_equal_bet(self):

        if not self.tbl_rows: return
        try: unit = int(self.ent_equal_bet.get()) *100
        except: return
        if unit <= 0: return

        unit_str = f"{(unit//100):,}"
        for alloc_var, ret_lbl, bt, key, odds_str in self.tbl_rows:
            alloc_var.set(unit_str)
            ret = round(unit * parse_odds(odds_str))
            ret_lbl.config(text=f"{ret:,} 円")
        self._update_total_bet()

    #---------------------- 均等配分 -----------------------
    def _exec_equal_divide(self):

        if not self.selected: return
        try: budget = int(self.ent_equal_div.get()) *100
        except: return

        odds_vals = []
        for alloc_var, ret_lbl, bt, key, odds_str in self.tbl_rows:
            odds_vals.append(parse_odds(odds_str))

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

        self._update_total_bet()

    #-------------------------------------------------------
    def _toggle_sync(self):

        self.synchronize = not self.synchronize
        if self.synchronize:
            self.bt_sync._config(**YEL2_ON)
        else:
            self.bt_sync._config(**BTN_OFF)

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
    def _clear_alloc(self):

        for alloc_var, ret_lbl, bt, key, odds_str in self.tbl_rows:
            alloc_var.set("")
            ret_lbl.config(text="")

        self.selected = [ (s[0], s[1], s[2], 0) for s in self.selected ]
        self._update_total_bet()

    #-------------------------------------------------------
    def _clear_all_sel(self):

        self.selected.clear()
        self._refresh_grid_cells()
        self._refresh_table()

    #-------------------------------------------------------
    def _delete_row(self, bt:str, key:tuple):

        existing = [ s for s in self.selected if s[0]==bt and s[1]==key]
        if existing:
            self.selected.remove(existing[0])
            self._refresh_grid_cells()
        self._refresh_table()

    #-------------------------------------------------------
    def _toggle_amount(self, k:int):

        current_state = self.amount.get(k, False)
        for amt in self.amount:
            self.amount[amt] = False

        if not current_state:
            self.amount[k] = True

        self._update_amount_buttons()

    #-------------------------------------------------------
    def _update_amount_buttons(self):

        for btn, k in zip(self.amount_btns, [1,3,5,10]):
            if self.amount.get(k, False):
                btn._config(**YEL2_ON)
            else:
                btn._config(**AMOUNT_BT)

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

        self.selected.clear()

        self.race_no   = race_no
        self.odds_data = { "TT":{}, "FF":{}, "KK":{}, "2T":{}, "2F":{}, "3T":{}, "3F":{} }
        self.result    = []
        self.players   = self._fetch_Players()
        self.deadline  = self._fetch_deadline()
        self.formation = {n:{1:False, 2:False, 3:False} for n in range(1,8)}
        self.mustin    = {n:{1:False, 2:False} for n in range(1,7)}
        self._load_bought()

        self.lbl_title1.config(text=f"{VENUES[self.venue_id]}")
        self.lbl_title2.config(text=f"{self.race_no} R")
        self._update_race_btn_style()
        self._clear_grid_cells()
        self._clear_table()
        self._sync_filter_widgets()
        self._refresh_players_name()

        self._start_fetch()

    #-------------------------------------------------------
    def _refresh_players_name(self):

        for i in range(1,7):
            self.name_labels[i]._config(text=self.players[i])

    #================ フェッチ & タイマー ==================
    def _is_deadline_passed_5min(self) -> bool:

        if not self.deadline:
            return False
        try:
            dl = dt.fromisoformat(self.deadline)
            return dt.now() >= dl + timedelta(minutes=5)
        except Exception:
            return False

    #-------------------------------------------------------
    def _has_db_odds(self, bet_type:str="3T") -> bool:

        row = dal.fetch_one(f"""
                  SELECT 1
                    FROM Odds_{bet_type}
                   WHERE date     = ?
                     AND venue_id = ?
                     AND race_no  = ?
                   LIMIT 1
                  """,
                  (self.date, self.venue_id, self.race_no) )

        return row is not None

    #-------------------------------------------------------
    def _load_odds_from_db(self):

        data = { "TT":{}, "FF":{}, "KK":{}, "2T":{}, "2F":{}, "3T":{}, "3F":{},
                 "final":True, "error":None }

        for bt, keys in ODDS_COMBO_KEYS.items():
            cols = [ f"combo_{k}" if isinstance(k,int) else f"combo_{''.join(str(x) for x in k)}"
                for k in keys ]

            row = dal.fetch_one(f"""
                      SELECT {', '.join(cols)}
                        FROM Odds_{bt}
                       WHERE date     = ?
                         AND venue_id = ?
                         AND race_no  = ?
                       LIMIT 1
                      """,
                      (self.date, self.venue_id, self.race_no) )
            if not row: continue

            for k, v in zip(keys, row):
                val = "欠場" if not v or v =="K" else str(v) if bt in ("FF","KK") else f"{float(v):.1f}"
                data[bt][k] = val

        self.odds_data = data

    #-------------------------------------------------------
    def _load_race_result(self):

        self.result = []
        for rnk in range(1,4):
            rows = dal.fetch_one("""
                       SELECT frame_no
                         FROM Race_entries
                        WHERE date        = ?
                          AND venue_id    = ?
                          AND race_no     = ?
                          AND finish_rank = ?
                       """,
                       (self.date, self.venue_id, self.race_no, rnk))

            if rows: self.result.append(rows[0]) 
        return self.result

    #-------------------------------------------------------
    def _start_fetch(self):

        if self.loading: return
        if self.after_id:
            self.after_cancel(self.after_id)
            self.after_id = None

        self._load_race_result()
        if self._is_deadline_passed_5min() and self._has_db_odds("3T"):
            self._load_odds_from_db()
            self.final_odds  = True
            self.fetch_state = False
            self.lbl_next.config(text="投票締切  確定オッズ", fg="#ff8585")
            self.title("確定オッズ(DB)")
            self._refresh_grid_cells()
            self._refresh_table()
            return

        self.fetch_state = True
        self.loading     = True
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

        self.odds_data  = data
        self.final_odds = data["final"]
        self.loading    = False

        self.title(data["error"] or "更新完了")
        self._refresh_grid_cells()
        self._refresh_table()
        self._schedule_next()

    #-------------------------------------------------------
    def _schedule_next(self): 

        if self.final_odds:
            self.lbl_next.config(text=f"投票締切  確定オッズ", fg="#ff8585")
            self.fetch_state = False
            return

        elif dt.now() +timedelta(minutes=2) >= dt.fromisoformat(self.deadline):
            self.interval = 20
        else:
            self.interval = self.var_int.get() *60

        self._tick_remaining = self.interval

        self._tick()

    #-------------------------------------------------------
    def _tick(self):

        if self.after_id:
            self.after_cancel(self.after_id)
            self.after_id = None
        if self.fetch_state:
            if self._tick_remaining <= 0:
                self.lbl_next.config(text="")
                self._start_fetch()
                return
            self.lbl_next.config(text=f"次回更新 {self._tick_remaining} 秒", fg="#AADDFF")
            self._tick_remaining -= 1

            self.after_id = self.after(1000, self._tick)

    #-------------------------------------------------------
    def _clear_grid_cells(self):

        for meta in self.grid_items.values():

            meta["cell"].config(bg=NORM_BG, fg="#222222", font=(MUI,10), text="", cursor="")
            meta["cell"].unbind("<Button-1>")

        self._update_sub_panel()

    #-------------------------------------------------------
    def _refresh_grid_cells(self):

        for ref_key, meta in self.grid_items.items():
            bt   = meta["bet_type"]
            key  = meta["key"]
            cell = meta["cell"]
            lb   = meta["label"]
            odds = self._current_odds_str(bt, key) or "欠場"
            cut  = self._is_cut(key, bt)

            is_selected = any(s[0]==bt and s[1]==key for s in self.selected)
            is_bought   = any(b[0]==bt and b[1]==key for b in self.bought)
            is_hit      = self._is_hit(bt, key)

            hl = dict(HLth=0)

            if odds == "欠場":
                bgfg = dict(bg=CUT_BG, fg="black")
            elif is_hit and is_bought:
                bgfg = dict(bg=HIT_BOUGHT_BG, fg="black")
                hl   = dict(HLbg=HIT_BOUGHT_BD, HLth=2, Bd=(1,RA))
            elif is_hit:
                bgfg = dict(bg=HIT_BG, fg="black", Bd=(1,RA))
                hl   = dict(HLbg=HIT_BD, HLth=2)
            elif cut:
                bgfg = dict( bg=BOUGHT_CUT if is_bought else CUT_BG,
                             fg="#333333"  if is_bought else CUT_FG )
            else:
                bgfg = dict( fg="blue"     if parse_odds(odds) >= THRESH[bt] else "black",
                             bg=( HIL_BG     if is_selected                 else
                                  BOUGHT_BG  if is_bought                   else
                                  INCLUDE_BG if self._is_linked_3T(bt, key) else "#FEFEFE" ),
                             Bd=(1,GR) )

            cell._config(**bgfg, **hl, text=odds, Csr=("hand2" if (odds and not cut) else ""))
            cell.unbind("<Button-1>")
            if bool(odds and not cut):
                cell.bind("<Button-1>",lambda e, b=bt, k=key, l=lb:self._toggle_select(b,k,l))

        self._update_sub_panel()

    #-------------------------------------------------------
    def _is_hit(self, bt:str, key:tuple) -> bool:

        if ( (bt in ("3T","3F")      and len(self.result) < 3) or
             (bt in ("2T","2F","KK") and len(self.result) < 2) or
             (bt in ("TT","FF")      and len(self.result) < 1)    ):
            return False

        if bt == "3T": return key == (self.result[0], self.result[1], self.result[2])
        if bt == "3F": return set(key) == {self.result[0], self.result[1], self.result[2]}
        if bt == "2T": return key == (self.result[0], self.result[1])
        if bt == "2F": return set(key) == {self.result[0], self.result[1]}
        if bt == "TT": return key == (self.result[0],)
        if bt == "FF": return key[0] in (self.result[0], self.result[1])
        if bt == "KK": return set(key).issubset({self.result[0], self.result[1], self.result[2]})

        return False
    #-------------------------------------------------------
    def _is_linked_3T(self, bet_type:str, key:tuple) -> bool:

        if bet_type != "3T" or len(key) != 3:
            return False

        key_set = set(key)

        for meta in (self.selected, self.bought):
            for s in meta:
                if s[0]=="3F" and len(s[1])==3 and set(s[1])==key_set:
                    return True
                if s[0]=="2T" and len(s[1])==2 and s[1][0]==key[0] and s[1][1]==key[1]:
                    return True

        return False

    #-------------------------------------------------------
    def _toggle_select(self, bt:str, key:tuple, lbl:str):

        existing = [ v for v in self.selected if v[0]==bt and v[1]==key ]

        if existing:
            self.selected.remove(existing[0])
        else:
            self.selected.append((bt, key, lbl, 0))

        self._refresh_grid_cells()
        self._refresh_table()

    #-------------------------------------------------------
    def _is_cut(self, combo_key:tuple, bet_type:str) -> bool:

            allowed = {}
            for pos in (1, 2, 3):
                if self.formation.get(7, {}).get(pos):
                    pos_allowed = list(range(1,7))
                else:
                    pos_allowed = [b for b in range(1,7) if self.formation.get(b, {}).get(pos)]
                allowed[pos] = pos_allowed if pos_allowed else list(range(1,7))

            is_ok = False

            if   bet_type == "3T":
                r1, r2, r3 = combo_key
                is_ok      = ( r1 in allowed[1] and r2 in allowed[2] and r3 in allowed[3] )
            elif bet_type == "2T":
                r1, r2 = combo_key
                is_ok  = ( r1 in allowed[1] and r2 in allowed[2] )
            elif bet_type == "TT":
                is_ok = (combo_key[0] in allowed[1])
            elif bet_type == "3F":
                from itertools import permutations
                is_ok = any( p[0] in allowed[1] and
                             p[1] in allowed[2] and
                             p[2] in allowed[3] for p in permutations(combo_key) )
            elif bet_type == "2F":
                r1, r2 = combo_key
                is_ok  = ( (r1 in allowed[1] and r2 in allowed[2]) or
                           (r2 in allowed[1] and r1 in allowed[2])    )
            elif bet_type == "KK":
                r1, r2   = combo_key
                patterns = [(1,2), (2,1), (1,3), (3,1), (2,3), (3,2)]
                is_ok = any( r1 in allowed[p[0]] and
                             r2 in allowed[p[1]] for p in patterns )
            elif bet_type == "FF":
                r1    = combo_key[0]
                is_ok = ( r1 in allowed[1] or r1 in allowed[2] or r1 in allowed[3] )

            if not is_ok: return True

            combo_set        = set(combo_key)
            remaining_slots  = 3 -len(combo_set)
            must_and_targets = {b for b in range(1,7) if self.mustin.get(b, {}).get(1)}
            must_or_targets  = {b for b in range(1,7) if self.mustin.get(b, {}).get(2)}
            needed_and       = must_and_targets - combo_set

            if len(needed_and) > remaining_slots:
                return True
            if must_or_targets and not (must_or_targets & combo_set):
                return True

            return False

    #-------------------------------------------------------
    def _clear_table(self):

        for w in self.inner.winfo_children(): w.destroy()
        self.tbl_rows.clear()

    #================= BET一覧テーブル 更新 ================
    def _refresh_table(self):

        self._clear_table()

        valid_odds = []
        row_idx    = 0

        for data in self.bought:
            bt, key, label, alloc = data[0], data[1], data[2], data[3]
            odds_str = self._current_odds_str(bt, key)
            v        = parse_odds(odds_str)

            if v > 0: valid_odds.append(v)

            is_hit = self._is_hit(bt, key)
            bg     = HIT_BOUGHT_BG if is_hit else BOUGHT_BG
            ent_bg = "#FFE0A3"     if is_hit else BOUGHT_ENT
            fr     = cFr(self.inner, bg=bg, H=30) ;fr._grid(R=row_idx*2, C=0)

            for ci, (_, w) in enumerate(COL_DEF):
                fr.Cconf(ci, Min=w)

            cLbl( fr, text="的" if is_hit else "済", font=(GUI,8,BD),
                  fg="#B30000"  if is_hit else "#1D6A3A", bg=bg )._grid(R=0, C=0)
            cLbl(fr, text=LABELS[bt], bg=bg, font=(MUI,9))._grid(R=0, C=1)
            cLbl(fr, text=label,      bg=bg, font=(MUI,9))._grid(R=0, C=2)

            cLbl( fr, text=f"{odds_str}      x", bg=bg, font=(MUI,10), px=4
                 )._grid(R=0, C=3, Stk="e")

            cLbl( fr, text=alloc, font=(MUI,10), bg=ent_bg, Bd=(1,GR), Anc="e", px=4
                 )._grid(R=0, C=4, px=(2,0), py=2)

            cLbl(fr, text="00 円  =", bg=bg, font=(MUI,9), Anc="sw")._grid(R=0, C=5)

            ret = f"{round(alloc*100 * parse_odds(odds_str)):,} 円" if alloc else ""
            cLbl(fr, text=ret, bg=bg, font=(MUI,10), Anc="e")._grid(R=0, C=6, px=(0,35))

            row_idx += 1

        for sel_idx, data in enumerate(self.selected):

            bt, key, label = data[0], data[1], data[2]
            alloc          = data[3] if len(data) > 3 else ""
            var            = tk.IntVar(value=alloc)
            odds_str       = self._current_odds_str(bt, key)
            v              = parse_odds(odds_str)

            if v > 0: valid_odds.append(v)

            bg = TBL_BG if sel_idx % 2 == 0 else ALT_BG
            fr = cFr(self.inner, bg=bg, H=30) ;fr._grid(R=row_idx*2, C=0)

            for ci, (_, w) in enumerate(COL_DEF):
                fr.Cconf(ci, Min=w)

            cBtn( fr, text="×", font=(GUI,8,BD), fg="#CC2222", bg=bg, Bd=(1,GR),
                  Com=lambda b=bt, k=key:self._delete_row(b,k) 
                 )._grid(R=0, C=0)

            cLbl(fr, text=LABELS[bt], bg=bg, font=(MUI,9))._grid(R=0, C=1)
            cLbl(fr, text=label,      bg=bg, font=(MUI,9))._grid(R=0, C=2)

            cLbl( fr, text=f"{odds_str}      x", bg=bg, font=(MUI,10), px=4
                 )._grid(R=0, C=3, Stk="e")

            cSpbx( fr, W=1, Txtv=var, font=(MUI,10), Bd=(1,GR), Frm=0, To=100, Inc=1
                  )._grid(R=0, C=4, px=(3,0), py=2)

            cLbl(fr, text="00 円  =", bg=bg, font=(MUI,9), Anc="sw")._grid(R=0, C=5)

            ret = f"{round(alloc*100 * parse_odds(odds_str)):,} 円" if alloc else ""

            ret_lbl = cLbl(fr, text=ret, bg=bg, font=(MUI,10), Anc="e")
            ret_lbl._grid(R=0, C=6, px=(0,35))
            #-----------------
            def _on_alloc_change(*a, idx=sel_idx, av=var, odds=odds_str, rlbl=ret_lbl):
                al, amt = "", ""
                try:
                    al  = av.get()
                    amt = f"{round(int(al)*100 * parse_odds(odds)):,} 円"
                except: pass

                rlbl.config(text=amt)

                if idx < len(self.selected):
                    old = self.selected[idx]
                    self.selected[idx] = (old[0], old[1], old[2], al)
                self._update_total_bet()
            #-----------------
            var.trace_add("write", _on_alloc_change)

            self.tbl_rows.append((var, ret_lbl, bt, key, odds_str))
            row_idx += 1

        self.lbl_count.config(text=f"{len(self.bought) + len(self.selected)} 点")
        self._update_total_bet()

        if valid_odds:
            sv    = synthetic_odds(valid_odds)
            color = "red" if sv <= 1.0 else ("#FFD700" if sv <= 1.5 else "#00DD88")
            self.lbl_synth.config(text=f"{sv:.1f}", fg=color, font=(MUI,11))
        else:
            self.lbl_synth.config(text="- -.-", fg="white", font=(MUI,11))

    #-------------------------------------------------------
    def _update_total_bet(self):

        total  = 0
        divids = []

        for bt, key, _lbl, alloc in self.bought:
            try:
                amt = int(alloc) *100
            except Exception:
                continue
            odds_str = self._current_odds_str(bt, key)
            total   += amt
            divids.append(round(amt *parse_odds(odds_str)))

        for alloc_var, _, bt, key, odds in self.tbl_rows:
            try: alloc = alloc_var.get()
            except: continue
            amt    = int(alloc) *100
            total += amt
            val    = round( amt *parse_odds(odds) )
            divids.append(val)

        self.total_bet.config(text=f"{total:,} 円" if total else "")

        if divids:
            hi_fg = "#00DD88" if max(divids)-total >= 0 else "#FF6666"
            lo_fg = "#00DD88" if min(divids)-total >= 0 else "#FF6666"
            self.high_divid.config( text=f"{max(divids):,} 円")
            self.low_divid.config(  text=f"{min(divids):,} 円")
            self.high_marjin.config(text=f"{max(divids)-total:+,} 円", fg=hi_fg)
            self.low_marjin.config( text=f"{min(divids)-total:+,} 円", fg=lo_fg)
        else:
            self.high_divid.config( text="")
            self.low_divid.config(  text="")
            self.high_marjin.config(text="", fg=HDR_FG)
            self.low_marjin.config( text="", fg=HDR_FG)

    #------------------ サブパネル更新 ---------------------
    def _update_sub_panel(self):

        if not hasattr(self, "sub_pannel_widgets"):
            return

        for bt_s, widgets in self.sub_pannel_widgets.items():
            valid_odds = []
            valid_count = 0

            for meta in self.grid_items.values():
                bt_g = meta["bet_type"]
                key  = meta["key"]
                if bt_s != bt_g or self._is_cut(key, bt_g):
                    continue
                odds = self._current_odds_str(bt_g, key)
                if odds != "欠場":
                    val = parse_odds(odds)
                    if val > 0:
                        valid_count += 1
                        valid_odds.append(val)

            widgets["count"].config(text=f"{valid_count:>3} 点")

            if valid_odds:
                sv    = synthetic_odds(valid_odds)
                color = "red" if sv <= 1.0 else ("black" if sv <= 2.0 else "blue")
                widgets["synth"].config(text=f"{sv:.2f}", fg=color)
            else:
                widgets["synth"].config(text="ーー.ー", fg="#222222")

    #-------------------- 全選択処理 -----------------------
    def _select_all_valid(self, bet_type:str):

        for meta in self.grid_items.values():
            bt  = meta["bet_type"]
            key = meta["key"]
            if bt != bet_type or self._is_cut(key, bt):
                continue
            odds = self._current_odds_str(bt, key)
            if odds != "欠場":
                val = parse_odds(odds)
                if val > 0:
                    if not any(v[0] == bt and v[1] == key for v in self.selected):
                        self.selected.append((bt, key, meta["label"], 0))

        self._refresh_grid_cells()
        self._refresh_table()

    #-------------------------------------------------------
    def _current_odds_str(self, bet_type:str, key:tuple) -> str:

        if bet_type in ("2F", "3F", "KK"):
            key_n = tuple(sorted(key))
        else:
            key_n = tuple(key)

        if bet_type in ("TT", "FF"):
            v = self.odds_data[bet_type].get(key_n[0], "")
            return v.replace("-", " - ") if isinstance(v, str) else ""

        src = self.odds_data.get(bet_type, {})

        if   key   in src:                v = src.get(key, "")
        elif key_n in src:                v = src.get(key_n, "")
        elif tuple(reversed(key)) in src: v = src.get(tuple(reversed(key)), "")
        else:                             v = ""

        return v.replace("-", " - ") if isinstance(v, str) else ""

    #==================== Bet_record 読み書き ====================
    def _get_race_id(self) -> int:

        try:
            sql = """
                SELECT race_id
                  FROM Race_programs
                 WHERE date     = ?
                   AND venue_id = ?
                   AND race_no  = ?
                 LIMIT 1
            """
            row = dal.fetch_one(sql, (self.date, self.venue_id, self.race_no))
            if row and row[0] is not None:
                return int(row[0])
        except Exception:
            pass

        return int(f"{self.date.replace('-', '')}{self.venue_id:02d}{self.race_no:02d}")

    #-------------------------------------------------------
    def _load_bought(self):

        self.bought = []
        sql = """
            SELECT bet_type, combo, bet
              FROM Bet_record
             WHERE date     = ?
               AND venue_id = ?
               AND race_no  = ?
          ORDER BY bet_no ASC
        """
        rows = dal.fetch_all(sql, (self.date, self.venue_id, self.race_no))

        if not rows: return

        for bt, combo, bet_lot in rows:
            key   = combo_to_key(combo)
            label = key_to_label(bt, key)
            self.bought.append((bt, key, label, int(bet_lot)))

    #-------------------------------------------------------
    def _save_bought(self):

        race_id = self._get_race_id()
        del_sql = """
            DELETE FROM Bet_record
             WHERE date     = ?
               AND venue_id = ?
               AND race_no  = ?
        """
        ins_sql = """
            INSERT INTO Bet_record (
                date, venue_id, race_no, race_id, bet_no, bet_id, bet_type, combo, bet
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        rows = []
        for bet_no, (bt, key, _label, lot) in enumerate(self.bought, start=1):
            bet_id = int(f"{race_id}{bet_no:03d}")
            combo  = int("".join(str(x) for x in key))
            rows.append((
                self.date, self.venue_id, self.race_no, race_id,
                bet_no, bet_id, bt, combo, int(lot)
            ))

        dal.execute(del_sql, (self.date, self.venue_id, self.race_no))
        for r in rows:
            dal.execute(ins_sql, r)

    #-------------------------------------------------------
    def _merge_bought(self, purchased_bets:list):

        for bt, key, label, lot in purchased_bets:
            lot_int = int(lot)
            matched = False
            for idx, (b_bt, b_key, b_lbl, b_lot) in enumerate(self.bought):
                if b_bt == bt and b_key == key:
                    self.bought[idx] = (b_bt, b_key, b_lbl, int(b_lot) + lot_int)
                    matched = True
                    break
            if not matched:
                self.bought.append((bt, key, label, lot_int))

        self._save_bought()

    # ----------------------------------
    def _fetch_Players(self):

        sql = """
            SELECT rp.frame_no  AS fr_no,
                   p.name       AS name
              FROM players p
              JOIN Race_programs rp ON p.player_id = rp.player_id
             WHERE rp.date     =?
               AND rp.venue_id =? 
               AND rp.race_no  =?
          ORDER BY frame_no
             """
        rows = dal.fetch_all(sql, (self.date, self.venue_id, self.race_no))

        return {i:p for i, p in rows} if rows else {}

    # ----------------------------------
    def _fetch_deadline(self):

        sql = """
            SELECT deadline_vote AS dline
              FROM Race_programs
             WHERE date     =?
               AND venue_id =? 
               AND race_no  =?
             """

        return dal.fetch_one(sql, (self.date, self.venue_id, self.race_no))[0]

    # =========================== 購入処理 ===========================
    def _on_charge(self, reload:bool=False):

        amount = None
        if not reload:
            for amt, is_sel in self.amount.items():
                if is_sel:
                    amount = amt
                    break
            if not amount:
                mbox.showwarning("入金", "入金 金額を選択してください")
                return

        k  = os.environ.get("MBRACE_KANYUSHA", "")
        a  = os.environ.get("MBRACE_ANSYO", "")
        ap = os.environ.get("MBRACE_AUTHPW", "")
        bp = os.environ.get("MBRACE_BETPW", "")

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
                buyer.login(self.venue_id, self.race_no)
                new_balance = buyer.execute_charge(amount=amount, reload=reload)
                self.after(0, lambda:self._complete_charge(prog, new_balance, amount, reload))
            except Exception as e:
                err_type = type(e).__name__
                err_msg  = str(e)
                self.after(0, lambda:( prog.destroy(),
                                       mbox.showerror(f"{err_type}", f"{err_msg}") ))
            finally:
                if buyer: buyer.shutdown()
        #-----------
        threading.Thread(target=_charge_worker, daemon=True).start()

    # ------------------------------------------------------
    def _complete_charge(self, prog_dlg, new_balance:str, amount:int, reload:bool):

        if prog_dlg: prog_dlg.destroy()

        self.remain.config(text=new_balance)
        if not reload:
            mbox.showinfo("入金完了", f"{amount*1000:,}円 入金\n残高: {new_balance}")

    # ------------------------------------------------------
    def _open_purchase_dialog(self):

        if not self.selected:
            mbox.showwarning("購入", "購入対象が選択されていません")
            return

        no_amount = [ s[2] for s in self.selected if not (len(s) > 3 and s[3]) ]
        not_int   = [ s[2] for s in self.selected if len(s) > 3 and not isinstance(s[3],int)]

        if no_amount:
            msg = "金額未入力の組み合わせがあります:\n"
            msg += "\n".join(no_amount[:5])
            if len(no_amount) > 5:
                msg += f"\n…他 {len(no_amount)-5} 件"
            mbox.showwarning("金額未入力", msg)
            return
        if not_int:
            msg = "金額に数値以外の入力があります:\n"
            msg += "\n".join(not_int[:5])
            if len(not_int) > 5:
                msg += f"\n…他 {len(not_int)-5} 件"
            mbox.showwarning("入力値無効", msg)
            return

        dlg = tk.Toplevel(self)
        dlg.title("自動購入")
        dlg.geometry("420x370+2060+700")
        dlg.resizable(False, False)
        dlg.grab_set()
        dlg.configure(bg="#f5f5f5")

        cLbl( dlg, text="テレボート 自動購入", font=(GUI,13,BD), bg="#1a5276", fg="white"
             ).pack(fill="x", ipady=8)

        frm = cFr(dlg, bg="#f5f5f5", px=24, py=16) ;frm.pack(fill="both", expand=True)
        #-----------
        def make_row(row, label, show=""):
            cLbl( frm, text=label, font=(MUI,10), bg="#f5f5f5", Anc="w", W=16
                 )._grid(R=row, C=0, Stk="w", py=5)
            ent = cEnt(frm, W=22, font=(MUI,10), show=show, Bd=(1,SD))
            ent._grid(R=row, C=1, Stk="w", px=4)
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

        opt_frm = cFr(frm, bg="#f5f5f5") ;opt_frm._grid(R=4, C=0, Cspan=2, Stk="w", py=(10,4))

        dr_var = tk.BooleanVar(value=True)
        hl_var = tk.BooleanVar(value=False)

        cCkbt( opt_frm, Var=dr_var, text="ドライラン（購入なし）", bg="#f5f5f5", font=(MUI,9)
              )._pack(Anc="w")

        cCkbt( opt_frm, var=hl_var, text="ヘッドレス（非表示）", bg="#f5f5f5", font=(MUI,9)
              )._pack(Anc="w")

        n_bets    = sum(1 for s in self.selected if len(s) > 3 and s[3])
        total_yen = 0

        for s in self.selected:
            try:              total_yen += s[3] *100
            except Exception: pass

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
                mbox.showwarning("入力不足", "全項目を入力してください", parent=dlg)
                return
            dlg.destroy()
            self._run_purchase(k, a, ap, bp, dry_run=dr_var.get(), headless=hl_var.get())
        #-----------
        cBtn( btn_frm, text="購入開始", W=14, bg="#1a5276", fg="white", font=(MUI,10,BD),
                        relief="flat", cursor="hand2", Com=_start ).pack(side="left", padx=6)

        cBtn( btn_frm, text="キャンセル", width=10, font=(MUI,10),
                    relief="flat", cursor="hand2", Com=dlg.destroy ).pack(side="left", padx=6)

    # ------------------------------------------------------
    def _run_purchase( self, kanyu_no:str, ansyo_no:str, auth_pw:str, bet_pw:str,
                                                      dry_run:bool, headless:bool ):

        prog = tk.Toplevel(self)
        prog.title("購入処理中...")
        prog.geometry("280x80+2000+600")
        prog.resizable(False, False)
        prog.grab_set()
        cLbl(prog, text="ログイン・購入処理中...", font=(MUI,10), py=16).pack()

        target_bets = list(self.selected)

        def _worker():
            buyer = None
            try:
                buyer = SeleniumBuyer( kanyusha_no = kanyu_no,
                                       ansyo_no    = ansyo_no,
                                       auth_pw     = auth_pw,
                                       bet_pw      = bet_pw,
                                       headless    = headless,
                                       timeout     = 10,       )

                buyer.login(venue_id=self.venue_id, race_no=self.race_no,)

                result = buyer.purchase(bets=target_bets, dry_run=dry_run)

                self.after(0,lambda r=result, tb=target_bets: self._show_purchase_result(r, prog, tb))

            except LoginError as e:
                self.after(0,lambda e=e:( prog.destroy(),
                                          mbox.showerror("ログインエラー", str(e)) ) )
            except ValueError as e:
                self.after(0,lambda e=e:( prog.destroy(),
                                          mbox.showerror("設定エラー",     str(e)) ) ) 
            except Exception as e:
                self.after(0,lambda e=e:( prog.destroy(),
                                          mbox.showerror("エラー", f"{type(e).__name__}: {e}") ) )
            finally:
                if buyer: buyer.shutdown()

        th = threading.Thread(target=_worker, daemon=True)
        th.start()

    #-------------------------------------------------------
    def _show_purchase_result(self, result:dict, prog_dlg=None, target_bets:list=None):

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

        if not dry and success and target_bets:
            if not failed:
                succeeded_bets = list(target_bets)
            else:
                succ_labels = set(success)
                succeeded_bets = [
                    b for b in target_bets if f"{b[2]}   {b[3]}00円" in succ_labels
                ]

            if succeeded_bets:
                try:
                    self._merge_bought(succeeded_bets)
                    for bt, key, _lbl, _lot in succeeded_bets:
                        rem = [s for s in self.selected if s[0] == bt and s[1] == key]
                        if rem:
                            self.selected.remove(rem[0])
                    self._refresh_grid_cells()
                    self._refresh_table()
                except Exception as e:
                    lines.append(f"※ 購入履歴の保存に失敗: {e}")

        msg = "\n".join(lines) if lines else "処理対象がありませんでした。"

        if failed:
            mbox.showwarning("購入結果（一部失敗）", msg)
        else:
            mbox.showinfo("購入結果", msg)

        if balance is not None:
            self.remain.config(text=balance)

#======================== エントリポイント ===========================
def main():

    parser = argparse.ArgumentParser(description="ボートレース オッズウィンドウ")
    parser.add_argument("--date",  required=True,           help="YYYY-MM-DD")
    parser.add_argument("--venue", required=True, type=int, help="会場ID 1-24")
    parser.add_argument("--race",  required=True, type=int, help="レース番号 1-12")
    parser.add_argument("--interval", default=1,  type=int, help="更新間隔(分)")
    args = parser.parse_args()

    app = OddsWindow( date     = args.date,
                      venue_id = args.venue,
                      race_no  = args.race,
                      interval = args.interval, )
    app.mainloop()

#=====================================================================
if __name__ == "__main__":
    main()