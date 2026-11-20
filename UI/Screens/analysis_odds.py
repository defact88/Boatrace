# -*- coding: utf-8 -*-
# C:\boatrace\UI\odds_window.pyw

import argparse, threading, time, sys, os, sqlite3, logging, json
import tkinter as tk
from tkinter        import ttk, messagebox, font as tkfont
from datetime       import timedelta, timezone, date, datetime as dt

import Dal as dal
from Custum_func    import cFr, cLbl, cBtn, cEnt, cCvs, cSpbx, cSrb
from scraper_odds   import fetch_all_odds

#=====================================================================

GUI, MUI, HNH, CBR = "Yu Gothic UI", "Meiryo UI", "Helvetica Neue Heavy", "Cambria"
GR, SD, RD, RA, SK = "groove", "solid", "ridge", "raised", "sunken"
ALL, CT ,BD        = "nsew", "center", "bold"

DATE_KEYS = [("fy","%Y"), ("fm","%m"), ("fd","%d"), ("ty","%Y"), ("tm","%m"), ("td","%d")]

VENUES  = [ " 桐生 ", " 戸田 ", "江戸川", "平和島", "多摩川", "浜名湖", " 蒲郡 ", " 常滑 ",
            "  津  ", " 三国 ", "びわこ", "住之江", " 尼崎 ", " 鳴門 ", " 丸亀 ", " 児島 ",
            " 宮島 ", " 徳山 ", " 下関 ", " 若松 ", " 芦屋 ", " 福岡 ", " 唐津 ", " 大村 ", ]

G_LIST  = [ ["SG",(5,)], ["G1",(4,3)] ,["G2",(2,)], ["一般",(0,1)] ]
GRADES  = ["一般", "G3", "G2", "G1", "PG1", "SG"]
FRM_BG  = {1:"#FFFFFF",2:"#333333",3:"#D40000",4:"#0066CC",5:"#FFD400",6:"#008A2E"}
FRM_FG  = {1:"#000000",2:"#FFFFFF",3:"#FFFFFF",4:"#FFFFFF",5:"#000000",6:"#FFFFFF"}

_VALUES = ["出現 回数","出現 確率","平均 配当","適正 オッズ","満適正 率"]

MAIN_BG = "#F0F4FA"
HDR_BG  = "#2B4A7A"
BTN_BG  = "#4A6A9A"
HIL_BG  = "#FFD700"
WHITE   = "#FFFFFF"
YELL1   = "#FFD700"
YELL2   = "#F1EE62"
GRAY1   = "#ECECEC"
GRAY2   = "#CFCFCF"
BLACK1  = "#000000"
BLACK2  = "#222222"
BLUE    = "#0001da"
LIT_RED = "#ff5b5b"

HDR_B   = dict(bg=HDR_BG)
HDR_BF  = dict(bg=HDR_BG, fg=WHITE)
BTN_BF  = dict(bg=BTN_BG, fg=WHITE)
BTN_OFF = dict(bg=BTN_BG, fg=WHITE,  Bd=(1,RA))
GRY_OFF = dict(bg=GRAY1,  fg=BLACK1, Bd=(1,RA))
YEL1_ON = dict(bg=YELL1,  fg=BLACK2, Bd=(1,GR))
YEL2_ON = dict(bg=YELL2,  fg=BLACK2, Bd=(1,SK))

BG          = dict(bg=MAIN_BG)
FG          = dict(fg=WHITE)
MAIN_OPT    = dict(bg=MAIN_BG, fg=BLACK1, font=(MUI,10))
HDR_OPT     = dict(bg=HDR_BG,  fg=WHITE,  font=(MUI,10), Bd=(1,RD))
BTN_OPT     = dict(bg=BTN_BG,  font=(MUI,9),  Bd=(2,RA))
D_LABEL_OPT = dict(bg=HDR_BG,  fg=WHITE,  font=(MUI, 8), Bd=(1,RD))

ROW_H  = 30
CELL_H = 26

# ===========  共通ヘルパー  ===========
def _today() -> date:
    JST = timezone(timedelta(hours=9))
    return dt.now(JST).date()
# ------------------
def _past(d) -> date:
    JST = timezone(timedelta(hours=9))
    return dt.now(JST).date() -timedelta(days=d)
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
# ------------------
def to_range(df, dt) -> date:
    return f"{to_date(df).strftime('%m/%d')} ～ {to_date(dt).strftime('%m/%d')}"
# ------------------
def days_ago(d:str, range:int)-> str:
    d = to_date(d)
    return to_str(d -timedelta(days=range))

# ─── 合成オッズ計算 ───
def synthetic_odds(odd_list:list[float]) -> float:

    s = sum(1.0/o for o in odd_list if o > 0)
    return round(1.0/s, 2) if s > 0 else 0.0

#===============================================================================
class AnalysisOddsScreen(tk.Frame):

    def __init__(self, parent, app):
        super().__init__(parent)

        self.app            = app
        self.configure(bg=MAIN_BG)

        style = ttk.Style()
        style.configure("aos.TCheckbutton", font=(MUI,10,BD), background=MAIN_BG)
        style.configure("aos.TRadiobutton", font=(MUI,10,BD), background=MAIN_BG)

        self.data       = {}
        self.selected   = []
        self.cell_refs  = {}
        self.grid_items = {}
        self.date_vars  = {}
        self.ven_vars   = {}
        self.grd_vars   = {}
        self.value_btns = {}
        self.value      = 0

        self._build_ui()
        self._build_all_grids()

    #====================== UI 構築 ========================
    def _build_ui(self):

        root = cFr(self, W=1150, H=1395) ;root._grid(py=(0,5))

        fr_hedr = cFr(root, W=1150, H=35,   bg=HDR_BG)              ;fr_hedr._grid(R=0, C=0)
        fr_top  = cFr(root, W=1150, H=1035, bg=MAIN_BG)              ;fr_top._grid(R=1, C=0)
        fr_btm  = cFr(root, W=1140, H=325,  bg="#ECEEF5", Bd=(1,SD)) ;fr_btm._grid(R=2, C=0, px=5)

        hdr_L = cFr(fr_hedr, bg=HDR_BG, W=735, H=30) ;hdr_L._grid(R=0, C=0, py=3)
        hdr_R = cFr(fr_hedr, bg=HDR_BG, W=415, H=30) ;hdr_R._grid(R=0, C=1, py=3)

        for i, val in enumerate(_VALUES):
            bt = cBtn(hdr_L, W=8, text=val, **BTN_OFF, font=(MUI,8), Com=lambda i=i:self._switch_value(i))
            bt._grid(R=0, C=i, px=(15,3) if i == 0 else 3)
            self.value_btns[i] = bt
        self._update_btn_lbl()

        self.grid_frame = cFr(fr_top, W=1150, H=1035, bg=MAIN_BG)
        self.grid_frame._grid()

        fr_ctrlL = cFr(fr_btm, W=490,  H=323, bg=MAIN_BG, Bd=(1,GR), px=8, py=5)
        fr_ctrlR = cFr(fr_btm, W=648,  H=323, bg=MAIN_BG, Bd=(1,GR))
        fr_ctrlL._grid( R=0, C=0) ;fr_ctrlL.Pgate()
        fr_ctrlR._grid( R=0, C=1) ;fr_ctrlR.Pgate()

        fr_date  = cFr(fr_ctrlL, W=490, H= 63, **BG, py= 5)  ;fr_date._grid(R=0, C=0)
        fr_dbtn  = cFr(fr_ctrlL, W=490, H= 40, **BG, py= 5)  ;fr_dbtn._grid(R=1, C=0)
        fr_venue = cFr(fr_ctrlL, W=490, H=140, **BG, py= 5) ;fr_venue._grid(R=2, C=0)
        fr_grade = cFr(fr_ctrlL, W=490, H= 35, **BG, py= 5) ;fr_grade._grid(R=3, C=0)
        fr_sbtn  = cFr(fr_ctrlL, W=490, H= 40, **BG, py= 3)  ;fr_sbtn._grid(R=4, C=0)

        cLbl(fr_date, text="DATE ( FROM )", **D_LABEL_OPT, py=2)._grid(R=0, C=0, Cspan=6) 
        cLbl(fr_date, text=" DATE ( TO ) ", **D_LABEL_OPT, py=2)._grid(R=0, C=8, Cspan=6)
        cLbl(fr_date, text=" ～ ",             **MAIN_OPT)._grid(R=1, C=6,    px=3)

        opts1 = [dict(W=5, Frm=2000, To=2030), dict(W=3, Frm=1, To=12), dict(W=3, Frm=1, To=31)]
        opts2 = dict(Inc=1, font=(MUI,10), Jst="right")
        texts = ["年 ","月 ","日 "]
        for (c, n), keys in zip(enumerate([0,1,2,0,1,2]), DATE_KEYS):
            col = (c if c < 3 else c +1)*2
            var = tk.IntVar(value=None)
            cSpbx(fr_date, **opts1[n], **opts2, Txtv=var)._grid(R=1, C=col, px=2, py=4, ipady=1)
            cLbl(fr_date, text=texts[n], **MAIN_OPT)._grid(R=1, C=col+1, Stk=ALL) 
            self.date_vars[keys[0]] = var

        cBtn( fr_dbtn, W=8, text="直近 1年",  **BTN_OPT, **FG, Com=lambda:self._past_days(365)
             )._grid(R=0, C=0, Stk=ALL, px=5, py=(0,5))
        cBtn( fr_dbtn, W=8, text="直近 半年", **BTN_OPT, **FG, Com=lambda:self._past_days(182)
             )._grid(R=0, C=1, Stk=ALL, px=3, py=(0,5))

        for r in range(4):
            for c in range(6):
                key = c +(6 *r) +1
                txt = VENUES[key -1]
                var = tk.BooleanVar(value=False if key == 3 else True)
                ttk.Checkbutton(fr_venue, text=f"{txt:7}", variable=var, style="aos.TCheckbutton"
                                ).grid(row=r, column=c, sticky="w", padx=(4,0), pady=1)
                self.ven_vars[key] = var

        cBtn( fr_venue, W=8, text="全 選択", **BTN_OPT, **FG, Com=self._select_all
             )._grid(R=4, C=0, px=5, py=5)
        cBtn( fr_venue, W=8, text="全 解除", **BTN_OPT, **FG, Com=self._reset_all
             )._grid(R=4, C=1, px=3, py=5)

        for c in range(4):
            var = tk.BooleanVar(value=True)
            px  = (5,15) if c == 0 else 15
            ttk.Checkbutton( fr_grade, text=f"{G_LIST[c][0]}", variable=var, style="aos.TRadiobutton"
                            ).grid(row=0, column=c, sticky="w", padx=px, pady=2)
            self.grd_vars[(G_LIST[c][1])] = var

        cBtn( fr_sbtn,  W=11, text="実 行", **BTN_OPT, **FG, Com=lambda:self._calc_data()
             )._grid(R=0, C=0, px=(350,0))

        self._past_days(365)

    #================= オッズグリッド構築 ==================
    def _build_all_grids(self):

        blk1  = cFr(self.grid_frame, bg=MAIN_BG, Bd=(1,GR))
        blk2  = cFr(self.grid_frame, bg=MAIN_BG, Bd=(1,GR))
        blk_R = cFr(self.grid_frame, bg=MAIN_BG)

        blk3  = cFr(blk_R, bg=MAIN_BG, Bd=(1,GR))
        blk4  = cFr(blk_R, bg=MAIN_BG, Bd=(1,GR))

        blk1._grid( R=0, C=0, Stk="nw", px=(23,4), py=(4,6))
        blk2._grid( R=1, C=0, Stk="nw", px=4, py=0)
        blk_R._grid(R=0, C=1, Rspan=2, Stk="nw") ;blk_R.grid_propagate(True)

        blk3._grid( R=0, C=0, Stk="nw", px=(25,0), py=(10,5))
        blk4._grid( R=0, C=1, Stk="nw", px=(25,0), py=(10,5))

        self._build_3T(blk1)
        self._build_3F_KK(blk2)
        self._build_2T(blk3)
        self._build_2F(blk4)
        self._build_others(blk4, "単勝", "TT")
        self._build_others(blk4, "複勝", "FF")

    #---------------- ブロック共通フレーム -----------------
    def _block_header(self, parent, title:str) -> cFr:

        hdr = cFr(parent, bg=HDR_BG, py=1) ;hdr._pack(fill="x")
        cLbl(hdr, text=title, bg=HDR_BG, fg=WHITE, font=(MUI,8), py=1)._pack(side="top")

        return parent

    #----------------------- 3連単 -------------------------
    def _build_3T(self, parent):

        self._block_header(parent, "3連単")
        fr = cFr(parent, bg=MAIN_BG) ;fr._pack(px=0, py=1)

        boats = [1, 2, 3, 4, 5, 6]

        for col, num1 in enumerate(boats):
            bg = FRM_BG[num1]
            fg = FRM_FG[num1]

            hf = cFr(fr, W=100, H=40, bg=bg)
            hf._grid(R=0, C=col*3, Cspan=3) ;hf.Pgate()

            cLbl(hf, text=str(num1), bg=bg, fg=fg, font=(MUI,8,BD))._grid(R=0, C=0, px=(60,0))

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
                    label = f"{num1}ー{num2}ー{num3}"

                    self._grid_data_cell(fr, "3T", 90, ROW_H, row, col*3+2, key, label)

                    row += 1

    #------------------------ 3連複 ------------------------
    def _build_3F_KK(self, parent):

        boats_2 = [2, 3, 4, 5]
        boats_3 = [3, 4, 5, 6]

        self._block_header(parent, "3連複 / 拡連複")
        fr = cFr(parent, bg=MAIN_BG) ;fr._pack(px=0, py=1)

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
                    label = f"{num1}={num2}={num3}"

                    self._grid_data_cell(fr, "3F", 90, ROW_H, row, col*3+2, key, label)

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
                label = f"{num1} ≡ {num2}"

                self._grid_data_cell(fr, "KK", 110, ROW_H, row+i2, i*3+5, key, label, 2)

            try:    del out[0]
            except: pass

    #----------------------- 2連単 -------------------------
    def _build_2T(self, parent):

        self._block_header(parent, "2連単")
        fr = cFr(parent, bg=MAIN_BG) ;fr._pack(px=0, py=1)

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
                label = f"{num1} ー {num2}"

                self._grid_data_cell(fr, "2T", 80, ROW_H, row*5+row2, 2, key, label)

    #------------------------ 2連複 ------------------------
    def _build_2F(self, parent):

        self._block_header(parent, "2連複")
        fr = cFr(parent, bg=MAIN_BG) ;fr._pack(px=0, py=1)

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
                label = f"{num1} ＝ {num2}"

                self._grid_data_cell(fr, "2F", 80, ROW_H, row, 2, key, label)

                row += 1

            try:    del boats[0]
            except: pass

    #--------------------- 単勝/複勝 -----------------------
    def _build_others(self, parent, bt_str, bet_type):

        self._block_header(parent, bt_str)
        frm = cFr(parent, bg=MAIN_BG) ;frm._pack(px=4, py=10)

        for row, num1 in enumerate(range(1, 7)):
            fr = cFr(frm, W=20, H=30, bg=FRM_BG[num1], Rel=GR, bd=1)
            fr._grid(R=row, C=0, Stk="nsew") ;fr.pack_propagate(False)
            cLbl(fr, text=num1, bg=FRM_BG[num1], fg=FRM_FG[num1], font=(MUI,9,BD))._pack(Exp=True)

            key   = (num1,)
            label = f"{num1}"

            self._grid_data_cell(frm, bet_type, 80, ROW_H, row, 1,  key, label)

    #-------------------------------------------------------
    def _grid_data_cell(self, fr, bet_type, W, H, row, col, key, label, span=1):

        cell = cFr(fr, bg=WHITE, W=W, H=H, Bd=(1,GR))
        cell.pack_propagate(False)
        cell._grid(R=row, C=col, Cspan=span)
        lb = cLbl(cell, text="", bg=WHITE, fg="#222222", font=(MUI,10), Anc="e", cursor="" )
        lb._pack(fill="both", expand=True, px=5)

        self.grid_items[(bet_type, key)] = { "cell":cell, "label":lb, "bet_type":bet_type,
                                              "key":key,  "table_lbl":label                    }

    #-------------------------------------------------------
    def _refresh_grid_cells(self):

        self.cell_refs.clear()

        for meta in self.grid_items.values():
            bt   = meta["bet_type"]
            key  = meta["key"]
            cell = meta["cell"]
            lb   = meta["label"]
            val  = self.data[bt][key][self.value]

            if self.value == 4:
                if   val <   75.0: opt = dict(fg="#CC0000" ,bg=WHITE, font=(MUI,10))
                elif val >= 100.0: opt = dict(fg="blue",    bg=WHITE, font=(MUI,9,BD))
                else: opt = dict(fg="#222222" ,bg=WHITE, font=(MUI,10))
            else:
                opt = dict(fg="#222222" ,bg=WHITE, font=(MUI,10))

            if any(s[0] == bt and s[1] == key for s in self.selected):
                cell_bg = HIL_BG

            cell.config(bg=WHITE)
            lb.config(text=val, **opt, cursor=("hand2" if val else "") )

            self._bind_grid_item(bt, key, meta["table_lbl"], cell, lb, bool(val))

    #-------------------------------------------------------
    def _bind_grid_item(self, bet_type:str, key:tuple, label:str, cell, lb, active:bool):

        ref_key = (bet_type, key)
        cell.unbind("<Button-1>")
        lb.unbind("<Button-1>")

        if active:
            self.cell_refs[ref_key] = (cell, lb, WHITE)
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

    #-------------------------------------------------------
    def _switch_value(self, i):

        self.value = i
        self._update_btn_lbl()

        self._refresh_grid_cells()
    # --------------------------------------------
    def _update_btn_lbl(self):
        for i in range(len(_VALUES)):
            opt = YEL2_ON if i == self.value else BTN_OFF
            self.value_btns[i]._config(**opt)
    # --------------------------------------------
    def _select_all(self):
        for var in self.ven_vars.values():
            var.set(True)
    # --------------------------------------------
    def _reset_all(self):
        for var in self.ven_vars.values():
            var.set(False)
    # --------------------------------------------
    def _past_days(self, d):

        for n, (k, v) in enumerate(DATE_KEYS):
            if n < 3: self.date_vars[k].set(int(_past(d).strftime(v)))
            else:     self.date_vars[k].set(int(_today().strftime(v))) 

    #-------------------------------------------------------
    def _calc_data(self):

        self.data = { "TT":{}, "FF":{}, "KK":{}, "2T":{}, "2F":{}, "3T":{}, "3F":{} }

        fy, fm, fd = self.date_vars['fy'].get(), self.date_vars['fm'].get(), self.date_vars['fd'].get()
        ty, tm, td = self.date_vars['ty'].get(), self.date_vars['tm'].get(), self.date_vars['td'].get()
        d_f = f"{fy:04d}-{fm:02d}-{fd:02d}"
        d_t = f"{ty:04d}-{tm:02d}-{td:02d}"

        venues = [k for k, v in self.ven_vars.items() if v.get()]
        venues = [v for v in range(1, 25)] if not venues else venues
        grades = [g for k, v in self.grd_vars.items() if v.get() for g in k]
        grades = [5, 4, 3, 2, 1, 0] if not grades else grades

        ph_ven = ",".join("?" * len(venues))
        ph_grd = ",".join("?" * len(grades))

        query_total = f"""
            SELECT COUNT(*)
              FROM Races 
             WHERE date BETWEEN ? AND ? 
               AND venue_id IN ({ph_ven}) 
               AND grade    IN ({ph_grd})
               AND status = 'held'
        """
        total_races = dal.fetch_one(query_total, [d_f, d_t] + venues + grades)[0]

        if total_races <= 0:
            total_races = 1

        def fetch_agg(bet_type):
            if bet_type in ["3T", "3F", "2T", "2F", "TT"]:
                col_combo = f"combo_{bet_type}"
                col_pay   = f"payout_{bet_type}"

                q = f"""
                    SELECT p.{col_combo},
                           COUNT(*),
                           AVG(p.{col_pay})
                      FROM Payouts p
                      JOIN Races r ON p.race_id = r.race_id
                     WHERE r.date BETWEEN ? AND ? 
                       AND r.venue_id IN ({ph_ven}) 
                       AND r.grade    IN ({ph_grd})
                       AND p.{col_combo} > 0
                       AND p.{col_combo} != 8
                       AND p.{col_combo} != 9
                  GROUP BY p.{col_combo}
                """
                rows = dal.fetch_all(q, [d_f, d_t] + venues + grades)

                return {row[0]: (row[1], row[2] or 0.0) for row in rows}

            elif bet_type == "FF":
                q = f"""
                    SELECT combo,
                           COUNT(*),
                           AVG(payout)
                      FROM( SELECT combo_FF1  AS combo,
                                   payout_FF1 AS payout
                              FROM Payouts p
                              JOIN Races r ON p.race_id = r.race_id
                             WHERE r.date BETWEEN ? AND ?
                               AND r.venue_id IN ({ph_ven})
                               AND r.grade    IN ({ph_grd})
                               AND combo_FF1 > 0
                               AND combo_FF1 != 8
                               AND combo_FF1 != 9
                             UNION ALL
                            SELECT combo_FF2  AS combo,
                                   payout_FF2 AS payout
                              FROM Payouts p JOIN Races r ON p.race_id = r.race_id
                             WHERE r.date BETWEEN ? AND ?
                               AND r.venue_id IN ({ph_ven})
                               AND r.grade IN ({ph_grd})
                               AND combo_FF2 > 0
                               AND combo_FF2 != 8
                               AND combo_FF2 != 9 )
                  GROUP BY combo
                """
                params = [d_f, d_t] + venues + grades + [d_f, d_t] + venues + grades
                rows   = dal.fetch_all(q, params)
                return {row[0]:(row[1], row[2] or 0.0) for row in rows}

            elif bet_type == "KK":
                q = f"""
                    SELECT combo,
                           COUNT(*),
                           AVG(payout)
                      FROM( SELECT combo_KK1  AS combo,
                                   payout_KK1 AS payout
                              FROM Payouts p JOIN Races r ON p.race_id = r.race_id
                             WHERE r.date BETWEEN ? AND ?
                               AND r.venue_id IN ({ph_ven})
                               AND r.grade    IN ({ph_grd})
                               AND combo_KK1 > 0
                               AND combo_KK1 != 8
                               AND combo_KK1 != 9
                             UNION ALL
                            SELECT combo_KK2  AS combo,
                                   payout_KK2 AS payout
                              FROM Payouts p JOIN Races r ON p.race_id = r.race_id
                             WHERE r.date BETWEEN ? AND ?
                               AND r.venue_id IN ({ph_ven})
                               AND r.grade    IN ({ph_grd})
                               AND combo_KK2 > 0
                               AND combo_KK2 != 8 
                               AND combo_KK2 != 9
                             UNION ALL
                            SELECT combo_KK3  AS combo,
                                   payout_KK3 AS payout
                              FROM Payouts p JOIN Races r ON p.race_id = r.race_id
                             WHERE r.date BETWEEN ? AND ?
                               AND r.venue_id IN ({ph_ven})
                               AND r.grade    IN ({ph_grd})
                               AND combo_KK3 > 0
                               AND combo_KK3 != 8
                               AND combo_KK3 != 9 )
                  GROUP BY combo
                """

                params = [d_f, d_t] + venues + grades + [d_f, d_t] + venues + grades + [d_f, d_t] + venues + grades
                rows = dal.fetch_all(q, params)
                return {row[0]:(row[1], row[2] or 0.0) for row in rows}

            return {}

        for bt in ["TT", "FF", "KK", "2T", "2F", "3T", "3F", "total"]:
            res_dict = fetch_agg(bt)

            for (item_bt, key), meta in self.grid_items.items():
                if item_bt != bt:
                    continue

                if bt == "3T":
                    combo_val = key[0] * 100 + key[1] * 10 + key[2]
                elif bt in ["3F", "2F", "KK"]:
                    combo_val = int("".join(map(str, sorted(key))))
                elif bt == "2T":
                    combo_val = key[0] * 10 + key[1]
                elif bt in ["TT", "FF"]:
                    combo_val = key[0]
                else:
                    combo_val = 0

                cnt, pay_ave = res_dict.get(combo_val, (0, 0.0))
                rate      = (cnt / total_races *100) if total_races > 0 else 0.0
                rate_str  = f"{rate:.2f}"
                fair_odds  = 100.00 / rate if rate else 0.0
                fair_rate = pay_ave / fair_odds if fair_odds else 0.0

                self.data[bt][key] = ( cnt, rate_str, f"{int(round(pay_ave,-1)):,}",
                                       round(fair_odds,1), round(fair_rate,1))

        self. selected = []
        self._refresh_grid_cells()

#=================== エントリポイント ======================
class App(tk.Tk):
    def __init__(self):
        super().__init__()

        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self.title("")
        self.geometry("1150x1400+1295+0")
        self.resizable(False, False)
        self.configure(bg=MAIN_BG)
        self.contanr = cFr(self, bg=MAIN_BG) ;self.contanr.pack(fill=tk.BOTH, expand=True)

        screen = AnalysisOddsScreen(parent=self.contanr, app=self)
        screen.pack(fill=tk.BOTH, expand=True)
    # --------------------------------------------
    def _on_close(self):

        try: self.destroy()
        except Exception: pass
#===========================================================
if __name__ == "__main__":
    app = App()
    app.mainloop()