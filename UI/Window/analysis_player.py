# -*- coding: utf-8 -*-
# C:\boatrace\UI\Window\analysis_player.py

from tkinter                import ttk, messagebox
from PIL                    import Image, ImageTk
from typing                 import Dict, Optional
from itertools              import product
from dateutil.relativedelta import relativedelta
from collections            import defaultdict
from datetime               import datetime as dt, date, time, timedelta
import os, tkinter as tk, Dal as dal

from Custum_func        import cFr, cLbl, cBtn, cCvs, cSrb, cTxt, cSpbx
from queries            import Query
from widgets            import set_player_image, framing_graph
from classification     import PlayerClassificationWindow
from brouse_play        import brouse_replay
from color_picker       import MyColor ##

GUI, MUI, HNH, CBR = "Yu Gothic UI", "Meiryo UI", "Helvetica Neue Heavy", "Cambria"
GR, SD, RD, RA, SK = "groove", "solid", "ridge", "raised", "sunken"
ALL, CT, BD        = "nsew", "center", "bold"
HS                 = "\u200A"
VENUES    = [ "", " 桐生 "," 戸田 ","江戸川","平和島","多摩川","浜名湖"," 蒲郡 "," 常滑 ",
                  "　津　"," 三国 ","びわこ","住之江"," 尼崎 "," 鳴門 "," 丸亀 "," 児島 ",
                  " 宮島 "," 徳山 "," 下関 "," 若松 "," 芦屋 "," 福岡 "," 唐津 "," 大村 ", ]

PLAYER_ROWS = [ ("name",   "選手名"  ), ("player_id",    "登録番号"),
                ("age",    "年齢"    ), ("regist_period","登録期"  ),
                ("regions","所属支部"), ("birthplace",   "出身地"  ),  
                ("career", "選手歴"  )                                ]

COL_KEYS  = {"":"", "ALL":"全", "SG":"SG", "G1":"G1", "G2":"G2", "G0":"一 般"}

ROW_KEYS  = { "starts":"出走 数",  "series":"出場 節", "sc_ave":"勝 率", "st_ave":"平均 ST",
              "prefin":"準優 出",   "final":"優 出",  "victory":"優 勝",
              "r1":"1 着", "r2":"2 着", "r3":"3 着", "r4":"4 着", "r5":"5 着", "r6":"6 着",
              "F_L":"F / L", "S":"S", "K":"K"       }

WM_COLS   = [ ("逃げ",  "逃げ"  ), ("差し","差し"),("まくり差し","まくり差し"),
              ("まくり","まくり"), ("抜き","抜き"),("恵まれ",    "恵まれ"    ), ]  

GRADE        = ["一般", " G3 ", " G2 ", " G1 ", "PG1", " SG "]

MONTH        = { "1M": 1, "2M": 2, "3M": 3, "4M": 4, "5M": 5, "6M": 6, "7M": 7, "8M": 8, "9M": 9,
                 "1Y":12, "2Y":24, "3Y":36, "4Y":48, "5Y":60,"10Y":120 }

ADJUST       = {"pre_y":-12, "pre_m":-1, "next_y":12, "next_m":1}

FINAL_RNK    = { 1:"①", 2:"②", 3:"③", 4:"④", 5:"⑤", 6:"⑥",
                 "F":"(F)", "L":"(L)", "S0":"(S)", "S1":"(S)", "K":"(K)", "妨":"(妨)" }

PREFINAL_RNK = { 1:"[１]", 2:"[２]", 3:"[３]", 4:"[４]", 5:"[５]", 6:"[６]",
                 "F":"[Ｆ]", "L":"[Ｌ]", "S0":"[Ｓ]", "S1":"[Ｓ]", "K":"[Ｋ]", "妨":"[妨]" }

SRC_COL, SRS_COL = "#A463FF", "#999999"
STC_COL, STS_COL = "#2A9A01", "#999999" 

G_COL   = {0:"#000000", 1:"#000000", 2:"#00B008", 3:"#006FFF", 4:"#006FFF", 5:"RED"}
NOR_COL = dict(bg="white", fg="black")

MAIN_BG = "#F0F4FA"
HDR_BG  = "#2B4A7A"
BTN_BG  = "#385f9b"
WHITE   = "#FFFFFF"
PURPLE  = "#b050d0"
YELL1   = "#FFF0B0"
YELL2   = "#FFFD77"
YELL3   = "#FFFFC5"
GRAY1   = "#EBEBEB"
GRAY2   = "#B9B9B9"
GRAY3   = "#E3E3E3"
BLACK1  = "#000000"
BLACK2  = "#222222"
BLUE1   = "#002AFF"
BLUE2   = "#003ED9"
BLUE3   = "#def7ff"
RED1    = "#FF0000"
RED2    = "#D50202"
GREEN1  = "#007F02"
GREEN2  = "#00980A"
GREEN3  = "#C3FFC3"

HDR_B    = dict(bg=HDR_BG)
NOR_BF   = dict(bg=MAIN_BG, fg=BLACK1)
HDR_BF   = dict(bg=HDR_BG,  fg=WHITE)
BTN1_BF  = dict(bg=GRAY1,   fg=BLACK1)
BTN2_BF  = dict(bg=BTN_BG,  fg=WHITE)
BTN1_OFF = dict(bg=GRAY1,   fg=BLACK1,    Bd=(1,RA))
BTN2_OFF = dict(bg=BTN_BG,  fg="#EDEDED", Bd=(2,RA))
HDR_OPT  = dict(bg=HDR_BG,  fg=WHITE,     Bd=(2,RA))
NOR_OPT  = dict(bg=MAIN_BG, fg=BLACK1,    Bd=(1,GR))
RETIR_OPT = dict(bg=YELL3,  fg="#DD1111",    Bd=(1,GR))

HL_GREEN = dict(bg=GREEN3, fg=BLACK1, Bd=(2,SK))
HL_BLUE  = dict(bg=BLUE3,  fg=BLACK1, Bd=(1,SK))
HL_YELL  = dict(bg=YELL2,  fg=BLACK1, Bd=(1,SK), font=(MUI,8))

TITLE_B  = dict(bg=GRAY3)
TITLE_BF = dict(bg=GRAY3, fg=BLACK1)

GOPT      = { 0: dict(text="一般", bg=GRAY2,  fg=BLACK1, font=(MUI,8,BD)),
              1: dict(text="G3",   bg=GRAY2,  fg=BLACK1, font=(MUI,8,BD)), 
              2: dict(text="G2",   bg=GREEN2, fg=WHITE,  font=(MUI,8,BD)),
              3: dict(text="G1",   bg=BLUE2,  fg=WHITE,  font=(MUI,8,BD)),
              4: dict(text="PG1",  bg=BLUE2,  fg=WHITE,  font=(MUI,8,BD)),
              5: dict(text="SG",   bg=RED2,   fg=WHITE,  font=(MUI,8,BD))  }

GTITLE    = { 0: dict(fg=BLACK1, font=(MUI,8)),
              1: dict(fg=BLACK1, font=(MUI,8)),
              2: dict(fg=GREEN1, font=(MUI,8,BD)),
              3: dict(fg=BLUE1,  font=(MUI,8,BD)),
              4: dict(fg=BLUE1,  font=(MUI,8,BD)),
              5: dict(fg=RED1,   font=(MUI,8,BD)), }

FRM_COLOR = { 0: dict(bg="SystemButtonFace", fg=  "black"),
              1: dict(bg="#FFFFFF",          fg="#000000"),
              2: dict(bg="#000000",          fg="#FFFFFF"),
              3: dict(bg="#D40000",          fg="#FFFFFF"),
              4: dict(bg="#0066CC",          fg="#FFFFFF"),
              5: dict(bg="#FFD400",          fg="#000000"),
              6: dict(bg="#008A2E",          fg="#FFFFFF"), }

CLS_COLOR = { "A1": dict(fg="blue",    bg="white", font=(GUI,9,BD)),
              "A2": dict(fg="#007000", bg="white", font=(GUI,9,BD)),
              "B1": dict(fg="black",   bg="white", font=(GUI,9,BD)),
              "B2": dict(fg="red",     bg="white", font=(GUI,9,BD))  }

CEL_W  = 66
CEL_H  = 26
TBL_W  = CEL_W  *6 +2 -8
TBL_H  = CEL_H *17 +2 -3

C_W    = 77
CLW    = (C_W *5)+2

# ----------------------------
def w_txt(s:str) -> str:

    s = str(s)

    return HS.join(list(s))
#-----------------------------
def to_date(x) -> date:

    if isinstance(x, date): return x
    if isinstance(x,  str): return date.fromisoformat(x)

    raise ValueError("date conv error")
#-----------------------------
def to_range(df:date, dt:date, n:int) -> str:

    year_f = f"'{str(to_date(df).year)[2:]}{HS}{HS}年"
    year_t = f"'{str(to_date(dt).year)[2:]}{HS}{HS}年"
    date_f = f"{to_date(df).month:2}{HS}月{HS}{HS}{to_date(df).day:2}{HS}日"
    date_t = f"{to_date(dt).month:2}{HS}月{HS}{HS}{to_date(dt).day:2}{HS}日"

    if n == 1: return f"     {date_f}  ～  {date_t}"
    if n == 2: return f"{year_f}  {date_f}     ～     {year_t}  {date_t}"
#-----------------------------
def to_career(regip:int):
    path_months = (regip -1) *6
    debut_date  = date(1957,11,1) +relativedelta(months=path_months)
    diff        = relativedelta(date.today(), debut_date)

    return f"{diff.years} 年  {diff.months} ヶ月"

# ----------------------------
def convert_rank(self, rank:int|str, final:int, prefinal:int, c:int):

    bd = (2,SK) if rank == "F" else (1,GR) 
    if self.course == c:
        fg = "red" if rank in ("F","L","S1","K","妨") else "black"
        bg = YELL1
    else:
        fg = "red" if rank in ("L","S1","K","妨") else YELL2 if rank == "F" else "black"
        bg = "red" if rank == "F" else "white"
    if prefinal:
        if rank in (1,2): fg = "blue"
        return dict(text=PREFINAL_RNK[rank], font=(GUI,9,BD), fg=fg, bg=bg, Bd=bd) 
    elif final:
        font = (MUI,12,BD) if rank in range(1,7) else (GUI,9,BD) if rank == "妨" else (MUI,10,BD)
        if rank == 1:     fg = "blue"
        return dict(text=FINAL_RNK[rank], font=font, fg=fg, bg=bg, Bd=bd)
    else:
        return dict(text=rank, font=(GUI,9,BD), fg=fg, bg=bg, Bd=bd) 

#===============================================================================
class PlayerAnalysisWindow(tk.Toplevel):

    def __init__(self, parent, p_id:int, v_id:int=None, d_iso:str=None, cou:int=0):
        super().__init__(parent)

        self.title("")
        self.geometry("1201x1022+85+94")
        self.resizable(False, False)
        self.parent        = parent
        self.date_from     = date.today()
        self.date_to       = date.today()
        self.year          = tk.IntVar(value=dt.now().year)
        self.p_year        = tk.IntVar(value=1)
        self.p_month       = tk.IntVar(value=0)
        self.assign_year   = False
        self.assign_period = False
        self.player_id     = p_id
        self.venue_id      = v_id
        self.course        = cou
        self.rank          = 0
        self.overall       = self.parent.overall
        self.query         = None
        self.data_rows     = None
        self.basic_cells   = {}
        self.seasons       = {0:{}, 1:{}, 2:{}, 3:{}}
        self.table_cells   = {}
        self.btns          = [{}, {}, {}, {}, {}]
        self.series_rows   = None
        self.s_years       = []
        self.s_year_idx    = 0
        self.dist_refs     = {"disp":1, "rk_btn":{}, "c_btn":{}, "cells":{}, "wm_cells":{}}
        self.ach_mode      = "archive"
        self.cmt_editing   = False
        self.txt_comment   = None

        self.flags         = { 1:{   "str_wind":[False, "wind_spd",        5],
                                        "local":[False, "venue_id", self.venue_id],
                                   "all_ladies":[False, "all_ladies",      1],
                                   "not_ladies":[False, "all_ladies",      0],
                                         "rain":[False, "weather",      "雨"],
                                    "sea_water":[False, "water_type", "海水"],
                                  "fresh_water":[False, "water_type", "淡水"],
                                        "river":[False, "water_type", "河川"],
                                     "brackish":[False, "brackish",   "汽水"],
                                   "has_flying":[False, "flying",       True],
                                     "point_up":[False, "point_up",     True],   
                                   "per_season":[False, "per_season",   True]  },
                               2:{ (0,1):[not parent.exclude_gen,],
                                    (2,):[True,], (3,4):[True,], (5,):[True,], },
                               3:{  "sr_single":[True, ], "sr_cumltv":[True, ],
                                    "st_single":[False,], "st_cumltv":[False,], 
                                  "disp_flying":[True, ]},                     }

        self.bg = MyColor("#336699") ##
        self.fg = MyColor("#FF5733") ##

        self._build_ui()
        self._load_player_basic(self.player_id)
        self._refresh_classes()
        self._apply_period("9M")

        self._update_data_rows()
        self._refresh_achievement_panel()

    # ====================== UI ============================
    def _build_ui(self):

        fr_root  = cFr(   self, W=1181, H=1012)

        fr_main  = cFr(fr_root, W= 800, H=772)
        fr_side  = cFr(fr_root, W= 381, H=754, Bd=(1,SD))
        fr_botm  = cFr(fr_root, W=1181, H=230)

        fr_body  = cFr(fr_main, W= 800, H=472)
        fr_grph  = cFr(fr_main, W= 800, H=300)

        fr_left  = cFr(fr_body, W= 390, H=472)
        fr_right = cFr(fr_body, W= 390, H=441)
        fr_term  = cFr(fr_body, W= 350, H= 28)

        fr_plyr  = cFr(fr_left, W= 390, H=210)
        fr_clss  = cFr(fr_left, W= CLW, H=118, Bd=(1,SD))
        fr_btnA  = cFr(fr_left, W= 390, H= 26)
        fr_btnB  = cFr(fr_left, W= 390, H= 26)
        fr_btnC  = cFr(fr_left, W= 390, H= 26)
        fr_btnD  = cFr(fr_left, W= 390, H= 26)

        fr_imag  = cFr(fr_plyr, W= 140, H=198)
        fr_prof  = cFr(fr_plyr, W= 218, H=205, Bd=(1,SD))

        fr_Gbtn  = cFr(fr_grph, W= 320, H= 32)
        fr_Tbtn  = cFr(fr_grph, W= 480, H= 32)
        fr_bar   = cFr(fr_grph, W= 320, H=268)
        fr_trnd  = cFr(fr_grph, W= 480, H=268)

        self.fr_b_graph =  cFr(fr_bar,  W=320, H=268)
        self.cv_t_graph = cCvs(fr_trnd, W=480, H=268)

        self.distr = cFr(fr_botm, W=780, H=230)
        self.achiv = cFr(fr_botm, W=401, H=230, Bd=(1,SD))

        fr_root._grid( R=0, C=0, px=10,     py=( 0,10))
        fr_main._grid( R=0, C=0                       )
        fr_side._grid( R=0, C=1,            py=( 0, 8))
        fr_botm._grid( R=1, C=0, Cspan=2              )
        fr_body._grid( R=0, C=0                       )
        fr_grph._grid( R=1, C=0                       )
        fr_left._grid( R=0, C=0, Rspan=2              )
        fr_right._grid(R=0, C=1                       )
        fr_term._grid( R=1, C=1, px=( 0,40),py=( 3, 0))
        fr_plyr._grid( R=0, C=0                       )
        fr_imag._grid( R=0, C=0                       )
        fr_prof._grid( R=0, C=1, px=(15,10),py=( 3, 0))
        fr_clss._grid( R=1, C=0, px=(0,13), py=(10,10))
        fr_btnA._grid( R=2, C=0,            py=( 0, 5))
        fr_btnB._grid( R=3, C=0,            py=( 0, 5))
        fr_btnC._grid( R=4, C=0,            py=( 0, 5))
        fr_btnD._grid( R=5, C=0,            py=( 0, 5))
        fr_Gbtn._grid( R=0, C=0, py=(8,0))
        fr_Tbtn._grid( R=0, C=1, py=(8,0))
        fr_trnd._grid( R=1, C=1)
        fr_bar._grid(  R=1, C=0)

        self.fr_b_graph.place(x=0, y=0)
        self.cv_t_graph.place(x=0, y=0)

        self.distr._grid(R=0, C=0)
        self.achiv._grid(R=0, C=1)

        # 選手ﾌﾟﾛﾌｨｰﾙ
        lb_img = cLbl(fr_imag) ;lb_img._grid()
        set_player_image(lb_img, self.player_id, (140, 198))

        fr_prof.Cconf(0, Min=70) ;fr_prof.Cconf(1, Min=146)

        for r,(key, lbl) in enumerate(PLAYER_ROWS):
            fr_prof.Rconf(r, Min=29)
            cLbl(fr_prof, text=lbl, **HDR_OPT, font=(MUI,8,BD), py=5)._grid(R=r, C=0)
            lbl = cLbl(fr_prof, font=(MUI,9), Bd=(1,GR))
            lbl._grid(R=r, C=1)
            self.basic_cells[key] = lbl

        # 直近5期適用級
        self.cv_cls = cCvs(fr_clss, W=CLW-2, H=98, HLth=0)
        self.sr_cls = cSrb(fr_clss, orient="horizontal", Cmd=self.cv_cls.xview)
        self.bd_cls = cFr(self.cv_cls)

        self.cv_cls._config(XsrCmd=self.sr_cls.set)
        self.cv_cls._grid(R=0, C=0, Stk=ALL)
        self.sr_cls._grid(R=1, C=0, Stk="ew")
        fr_clss.Rconf(0, Wgt=1)
        fr_clss.Cconf(0, Wgt=1)

        self.wd_cls = self.cv_cls.create_window((0, 0), window=self.bd_cls, anchor="nw")
        #-----------
        def _cls_on_conf(event=None):
            self.cv_cls.configure(scrollregion=self.cv_cls.bbox("all"))
        #-----------
        self.bd_cls.bind("<Configure>",  _cls_on_conf)
        y_s = self._get_seasons_key()
        for r, i in enumerate([20,22,22,25]): self.bd_cls.Rconf(r, Min=i)

        for c, key in enumerate(y_s):
            self.bd_cls.Cconf(c, Min=C_W)
            for r in range(4):
                opt = HDR_OPT if r == 0 else dict(Bd=(1,GR))
                lbl = cLbl(self.bd_cls, font=(MUI,8), **opt) ;lbl._grid(R=r, C=c)
                if r == 0:
                    lbl._cBind("<Button-1>",lambda e, k=key: self._on_switch(k,0))
                self.seasons[r][key] = lbl

        # 成績データテーブル
        # ----------
        def make_cell(fr, r:int, c:int, text:str, f:tuple, keys:tuple=None):
            opt = dict(bg="white", Bd=(1,GR)) if r and c else HDR_OPT
            lbl = cLbl(fr, text=text, font=f, **opt)
            lbl._grid(R=r, C=c)
            if keys: self.table_cells[keys] = lbl
        #-----------
        fr_tbl = cFr(fr_right, W=TBL_W, H=TBL_H, Bd=(1,SD))
        fr_tbl._grid()

        fr_tbl.Cconf(0, Min=CEL_W -8) ;fr_tbl.Rconf(0, Min=CEL_H -3)
        for c in range(1, len(COL_KEYS)):   fr_tbl.Cconf(c, Min=CEL_W)
        for r in range(1, len(ROW_KEYS)+1): fr_tbl.Rconf(r, Min=CEL_H)

        for c, lbl in enumerate(COL_KEYS.values()):
            make_cell(fr_tbl, 0, c, lbl, (MUI,8,BD), (0,0) if c == 0 else None)
        for r, (rk,lbl) in enumerate(ROW_KEYS.items(), 1):
            make_cell(fr_tbl, r, 0, lbl, (MUI,8,BD))
            for c, ck in enumerate(COL_KEYS.keys()):
                if c == 0: continue
                make_cell(fr_tbl, r, c, "-", (MUI,9), (rk,ck))

        self.table_cells[(0,0)]._cBind("<Button-1>", lambda e:self._on_switch("point_up",1))
        self.btns[1]["point_up"] = self.table_cells[(0,0)]

        # ボタン
        length = {}
        # ----------
        def mk_btn(fr, txt, key, idx, w, px, bd=False):
            if not fr in length.keys():
                length[fr] = 0
            f = (MUI,8,BD) if bd else (MUI,8)
            b = cBtn(fr, text=txt, font=f, **BTN2_OFF, Cmd=lambda k=key:self._on_switch(k,idx))
            b.place(x=length[fr]+px[0], y=0, height=22, width=w*9)
            length[fr] += w *9 +px[0] +px[1]
            self.btns[idx][key] = b
        # ----------
        mk_btn(fr_btnA, "全期間",     "ALL",          0,  6,  (0,2), True)
        mk_btn(fr_btnA, "今期",       "THIS",         0,  6,  (0,18), True)
        for m in [3,6,9]:
            mk_btn(fr_btnA, f"{m}\u200Aヶ月", f"{m}M", 0,  5, (3,0), True)
        mk_btn(fr_btnA, f"1{HS}年",  "1Y",            0,  5,  (3,0), True)
        mk_btn(fr_btnA, f"2{HS}年",  "2Y",            0,  5,  (3,0), True)

        cSpbx( fr_btnB, Txtv=self.year, font=(MUI,9), Frm=2005, To=dt.now().year, Bd=(1,SK)
              ).place(x=10, y=0, height=24, width=55)
        cLbl(fr_btnB, text="年", font=(MUI,8)).place(x=65, y=3)
        length[fr_btnB] = 80
        mk_btn(fr_btnB, "年間 指定",  "assign_y",    0,  7, (7,25), True)
        cSpbx( fr_btnB, Txtv=self.p_year, font=(MUI,9), Frm=0, To=25, Bd=(1,SK)
              ).place(x=length[fr_btnB], y=0, height=22, width=35)
        cLbl(fr_btnB, text="年", font=(MUI,8)).place(x=length[fr_btnB]+35, y=3)
        cSpbx( fr_btnB, Txtv=self.p_month, font=(MUI,9), Frm=0, To=12, Bd=(1,SK)
              ).place(x=length[fr_btnB]+53, y=0, height=22, width=35)
        cLbl(fr_btnB, text="ヶ月", font=(MUI,8)).place(x=length[fr_btnB]+90, y=2)
        length[fr_btnB] += 115

        mk_btn(fr_btnB, "期間 指定",  "assign_p",    0,  7,  (5,5), True)
        mk_btn(fr_btnC, "当 地",      "local",       1,  6,  (3,3), True)
        mk_btn(fr_btnC, "海 水",      "sea_water",   1,  6,  (3,3), True)
        mk_btn(fr_btnC, "淡 水",      "fresh_water", 1,  6,  (3,3), True)
        mk_btn(fr_btnC, "河 川",      "river",       1,  6,  (3,3), True)
        mk_btn(fr_btnC, "混合戦",     "not_ladies",  1,  6,  (3,3), True)
        mk_btn(fr_btnC, "女子戦",     "all_ladies",  1,  6,  (3,3), True)

        mk_btn(fr_btnD, "強 風",      "str_wind",    1,  6,  (3,3), True)
        mk_btn(fr_btnD, "雨",         "rain",        1,  6,  (4,4), True)
        mk_btn(fr_btnD, "ﾌﾗｲﾝｸﾞ",     "has_flying",  1,  6,  (3,3), True)

        mk_btn(fr_Gbtn, "SG",          (5,),         2,  7, (20,4))
        mk_btn(fr_Gbtn, "G1",          (3, 4),       2,  7,  (4,4))
        mk_btn(fr_Gbtn, "G2",          (2,),         2,  7,  (4,4))
        mk_btn(fr_Gbtn, "一般/G3",     (0, 1),       2,  7,  (4,4))

        mk_btn(fr_Tbtn, f"Ｆ",              "disp_flying", 3,  5, (40,5))
        mk_btn(fr_Tbtn, f"/ 期",             "per_season", 1,  5, ( 0,5))
        mk_btn(fr_Tbtn, f"勝{HS}率 [単] ",    "sr_single", 3,  7, (20,0))
        mk_btn(fr_Tbtn, f"勝{HS}率{HS}[累積]","sr_cumltv", 3,  7,  (5,0))
        mk_btn(fr_Tbtn, "ＳＴ (単) ",         "st_single", 3,  7, (10,0))
        mk_btn(fr_Tbtn, "ＳＴ(累積)",         "st_cumltv", 3,  7,  (5,0))

        fr_term.Rconf(0, Min=28) ;fr_term.Cconf(0, Min=300)
        self.term = cLbl(fr_term, font=(MUI,8,BD), bg="white", Bd=(2,SK))
        self.term._grid(R=0, C=0, px=(25,0), py=(4,0))

        # 節間成績
        hdr = cFr(fr_side, W=379, H=30, **HDR_B, Bd=(1,RD))
        bdy = cFr(fr_side, W=379, H=722)
        hdr._grid(R=0, C=0)
        bdy._grid(R=1, C=0)

        self.btn_prev = cBtn(hdr, text="＜", W=6, font=(MUI,7,BD), **HDR_BF, Cmd=lambda:self._on_series_btn(+1))
        self.btn_next = cBtn(hdr, text="＞", W=6, font=(MUI,7,BD), **HDR_BF, Cmd=lambda:self._on_series_btn(-1))

        self.lbl_year = cLbl(hdr, text="---- 年", font=(MUI,9,BD), **HDR_BF)

        self.btn_prev._grid(R=0, C=0, px=(90, 0), py=1)
        self.lbl_year._grid(R=0, C=1, px=(30,30), py=1)
        self.btn_next._grid(R=0, C=2, px=( 0,90), py=1)

        self.btn_prev.config(state="disable")
        self.btn_next.config(state="disable")

        self.cv_seri = cCvs(bdy, W=352, H=717)
        self.sr_seri = cSrb(bdy, orient="vertical", Cmd=self.cv_seri.yview)
        self.bd_seri = cFr(self.cv_seri, bg="#1F1F1F")

        self.cv_seri._config(YsrCmd=self.sr_seri.set)

        self.cv_seri._grid(R=0, C=0)  ;self.cv_seri.grid_propagate(False)
        self.sr_seri._grid(R=0, C=1, Stk="ns") ;self.sr_seri.grid_propagate(False)

        self.wd_seri = self.cv_seri.create_window((0, 0), window=self.bd_seri, anchor="nw")
        #----------┐
        def _on_close():
           self.destroy()
        #------
        def _on_conf(event=None):
            self.cv_seri._config(scrollregion=self.cv_seri.bbox("all"))
            self.cv_seri.itemconfig(self.wd_seri, width=self.cv_seri.winfo_width())
        #------
        def _on_mousewheel(e):
            hovered_widget = e.widget.winfo_containing(e.x_root, e.y_root)
            if hovered_widget:
                w = str(hovered_widget)
                if w.startswith(str(self.cv_cls)):
                    self.cv_cls.xview_scroll(int(-1 * (e.delta / 120)), "units")
                    return "break"
                elif w.startswith(str(self.cv_ach)):
                    self.cv_ach.yview_scroll(int(-1 * (e.delta / 120)), "units")
                elif w.startswith(str(self.cv_seri)):
                    self.cv_seri.yview_scroll(int(-1 * (e.delta / 120)), "units")
        #----------┘
        self.bind("<MouseWheel>", _on_mousewheel)
        self.bd_seri.bind( "<Configure>", _on_conf)
        self.cv_seri.bind("<Configure>", _on_conf)
        self.protocol("WM_DELETE_WINDOW", _on_close)

        # ｱｰｶｲﾌﾞ ｳｨﾝﾄﾞｳ
        fr_ach_hdr = cFr(self.achiv, **HDR_B, W=399, H=28) ;fr_ach_hdr._grid(R=0, C=0)

        self.bt_ach_mode = cBtn( fr_ach_hdr, text="切 替", font=(MUI,8), **BTN2_OFF,
                                 Cmd=self._toggle_ach_mode )
        self.lb_ach_hdr  = cLbl(fr_ach_hdr, text="タイトル 実績", **HDR_BF, font=(MUI,9))
        self.bt_cmt_edit = cBtn( fr_ach_hdr, text="編 集", font=(MUI,8), **BTN2_OFF,
                                 Cmd=self._start_comment_edit )
        self.bt_cmt_save = cBtn( fr_ach_hdr, text="更 新", font=(MUI,8), **BTN2_OFF,
                                 Cmd=self._save_player_comment )

        self.bt_ach_mode.place(x=  8, y=4, height=20, width= 50)
        self.lb_ach_hdr.place( x=135, y=3, height=22, width=100)
        self.bt_cmt_edit.place(x=290, y=4, height=20, width= 45)
        self.bt_cmt_save.place(x=340, y=4, height=20, width= 45)

        self.place_info = { "edit":self.bt_cmt_edit.place_info(),
                            "save":self.bt_cmt_save.place_info() }
        self.bt_cmt_edit.place_forget()
        self.bt_cmt_save.place_forget()

        fr_ach_body = cFr(self.achiv, W=399, H=198)
        fr_ach_body._grid(R=1, C=0)

        self.cv_ach = cCvs(fr_ach_body, W=376, H=198, HLth=0)
        self.sr_ach = cSrb(fr_ach_body, orient="vertical", Cmd=self.cv_ach.yview)
        self.bd_ach = cFr(self.cv_ach)

        self.cv_ach._config(YsrCmd=self.sr_ach.set)

        self.cv_ach._grid(R=0, C=0)  ;self.cv_ach.grid_propagate(False)
        self.sr_ach._grid(R=0, C=1, Stk="ns") ;self.sr_ach.grid_propagate(False)

        self.wd_ach = self.cv_ach.create_window((0,0), window=self.bd_ach, anchor="nw")
        #----------┐
        def _ach_on_conf(event=None):
            self.cv_ach.config(scrollregion=self.cv_ach.bbox("all"))
            self.cv_ach.itemconfig(self.wd_ach, width=self.cv_ach.winfo_width())
        #----------┘
        self.bd_ach.bind("<Configure>", _ach_on_conf)
        self.cv_ach.bind("<Configure>", _ach_on_conf)

        self._update_radio_btn( 0,"9M")
        self._update_toggle_btn(1)
        self._update_toggle_btn(2)
        self._update_toggle_btn(3)

        self._build_distribute_ui()

    # ======================================================
    def _update_toggle_btn(self, idx:int):

        for k, b in self.btns[idx].items():
            if self.flags[idx][k][0]: b._config(**HL_GREEN)
            else:                     b._config(**BTN2_OFF)
    # --------------------------------------------
    def _update_radio_btn(self, idx:int, key:str|tuple):

        for k, b in self.btns[idx].items():
            if k == key: b._config(**HL_YELL)
            else:        b._config(**BTN2_OFF)
        for k, lbl in self.seasons[0].items():
            if k == key: lbl._config(**HL_YELL)
            else:        lbl._config(**HDR_OPT)
    # --------------------------------------------
    def _on_series_btn(self, step:int):

        self.s_year_idx += step
        self._refresh_series_panel(read_only=True)
    # --------------------------------------------
    def _on_switch(self, key:str ,idx:int):

        if idx == 0:
            self._apply_period(key)
            self._update_radio_btn(0, key)
            self._update_toggle_btn(1)
        else:
            self.flags[idx][key][0] = not self.flags[idx][key][0]
            self._update_toggle_btn(idx)
        if idx == 3:
            self._refresh_trend_graph()
            return
        if key == "point_up":
            self.btns[1]["point_up"].config(text="点増し" if self.flags[1]["point_up"][0] else "")
        self._update_data_rows()

    # -------------------- 期間 設定 -----------------------
    def _apply_period(self, key:str|tuple):

        self.flags[1]["per_season"][0] = False
        self.assign_year   = False
        self.assign_period = False
        today              = date.today()
        self.date_to       = today

        if isinstance(key, tuple):
            self.date_from, self.date_to = self._period_for_season(key[0], key[1])
        elif key == "ALL":
            self.flags[1]["per_season"][0] = True
            row = dal.fetch_one("""
                SELECT MIN(r.date)
                  FROM Races r 
                  JOIN Race_entries e 
                    ON r.race_id = e.race_id
                 WHERE e.player_id=?
                 """,
                (self.player_id,) )

            dmin           = row[0] if row and row[0] else today
            self.date_from = to_date(dmin)

        elif key == "THIS":
            self.date_from = self._this_term_start(today)
        elif key == "assign_y":
            self.assign_year = True
            self.date_from   = date(self.year.get(),  1,  1)
            self.date_to     = date(self.year.get(), 12, 31)
        elif key == "assign_p": 
            self.assign_period = True
            period             = self.p_year.get() *12 + self.p_month.get()
            self.date_from     = today -relativedelta(months=period)
            if self.p_year.get() >= 5: self.flags[1]["per_season"][0] = True

        else: self.date_from = today -relativedelta(months=MONTH[key])

        self.term._config(text=to_range(self.date_from, self.date_to, 2))

    #--------------- 選手ﾌﾟﾛﾌｨｰﾙ 取得・更新 ----------------
    def _load_player_basic(self, player_id:int):
        # ----------
        def modifier(r, txt):
            match r:
                case 2: return f"{txt} 歳"
                case 3: return f"{txt} 期"
                case 4: return f"{txt} 支部"
                case 6: return to_career(int(txt))
                case _: return txt
        # ----------
        sql = """
            SELECT player_id, name, regist_period,
                   regions,   age,  birthplace
              FROM Players 
             WHERE player_id=?
              """
        row = dal.fetch_one(sql, (player_id,))
        if not row: return

        for r, (key, _) in enumerate(PLAYER_ROWS):
            if r == 6: txt = modifier(r, row["regist_period"])
            else:      txt = modifier(r, row[key])
            self.basic_cells[key].config(text=txt)
            if r == 3:
                self.basic_cells[key]._cBind("<Button-1>",lambda e, k=row[key]:self._same_period(k))
            if r == 4:
                self.basic_cells[key]._cBind("<Button-1>",lambda e, k=row[key]:self._same_region(k))

    #--------------- 直近5期適用級 取得・更新 --------------
    def _refresh_classes(self):

        y_s = self._get_seasons_key()

        for idx, k in enumerate(y_s):

            row = dal.fetch_one("""
                SELECT class_in     as cls,
                       score_ave    as sc,
                       penalty_rate as pnlty,
                       starts       as st
                  FROM Season_result
                 WHERE player_id =?
                   AND year      =?
                   AND season    =?
                """ ,
                (self.player_id, k[0], k[1]))

            if row:
                opt1 = dict(fg="red") if float(row["pnlty"] or 0) > 0.70 else dict(fg="black")
                opt2 = dict(fg="red") if row["st"] < 70 else dict(fg="black")
                txt0 = f"'{HS}{k[0] % 100:02d}  {'前 期' if k[1] == 1 else '後 期'}"
                txt1 = f"{row['cls']}     {float(row["sc"])/100:.2f}  "
                self.seasons[0][k]._config(text=txt0, font=(GUI,8,BD))
                self.seasons[1][k]._config(text=txt1, Anc="e", **CLS_COLOR[row["cls"]])
                self.seasons[2][k]._config(text=f"{row['st']}", **NOR_COL)
                self.seasons[3][k]._config(text=f"{row['pnlty'] or "-"}", **NOR_COL)

        self.bd_cls.update_idletasks()
        self.cv_cls.configure(scrollregion=self.cv_cls.bbox("all"))
        self.cv_cls.xview_moveto(1.0)

    #------------------ 選手成績ﾃﾞｰﾀ 更新 ------------------
    def _refresh_table_data(self):
        # --------------
        def fmt(value):
            return f"{value:.2f}" if value else ""
        # --------------
        data = self.query._pack(by_grade=True)

        for c, ck in enumerate(COL_KEYS.keys()):
            if c ==0: continue
            s = data[ck]
            for r, rk in enumerate(ROW_KEYS.keys(),1):
                val = "-" if s["starts"] == 0 else fmt(s[rk]) if r in (3,4) else s[rk] 
                if isinstance(val,int) and (c in [2,3,4] and r == 7 and val >= 1):
                    opt = dict(fg="blue", font=(MUI,9,BD))
                else:
                    opt = dict(fg="black", font=(MUI,9))
                self.table_cells[(rk,ck)].config(text=w_txt(val), **opt)

    # ------------------ data_rows 更新 --------------------
    def _update_data_rows(self):

        opts = {}
        for (flag, opt, param) in self.flags[1].values():
            if flag: opts[opt] = param
        grades = [x for k, v in self.flags[2].items() if v[0] for x in k]

        self.query = Query( self.date_from.isoformat(), self.date_to.isoformat(),
                                     q_results= True,
                                 q_self_others= True,
                                     player_id= self.player_id,
                                         grade= grades,
                                exclude_rookie= [False,False],
                                        **opts                  )
        self.data_rows = self.query._pack(for_distribute=True)

        self._refresh_table_data()
        self._refresh_bar_graph()
        self._refresh_trend_graph()
        self._refresh_series_panel()
        self._render_distribute_table()

    #------------------- ｺｰｽ別ｸﾞﾗﾌ描画 ---------------------
    def _refresh_bar_graph(self):

        row = self.query._pack(by_course=True)
        lb1 = cFr(self.fr_b_graph, W= 38, H=252) ;lb1._grid(R=0, C=0)
        fr  = cFr(self.fr_b_graph, W=250, H=252) ;fr._grid( R=0, C=1)
        lb2 = cFr(self.fr_b_graph, W= 32, H=252) ;lb2._grid(R=0, C=2)

        framing_graph(self, fr, [1,2,3,4,5,6], rows1=row, rows2=self.overall, W=250, H=246)

        for ln in range(6):
            cnt   = row[ln+1]["cnt"]
            st    = float(row[ln+1]["st_ave"])
            fg1   = "red" if st >= 0.20 else "blue" if st <= 0.12 else "black"
            fg2   = "red" if cnt < 10 else "black"
            lbl_A = row[ln+1]["st_ave"] or "ー"
            lbl_B = f" / {cnt} "

            cLbl(lb1, anchor="w", text=lbl_A, font=(MUI,8,BD), fg=fg1).place(x=0, y=ln*41+8)
            cLbl(lb2, anchor="w", text=lbl_B, font=(MUI,7,BD), fg=fg2).place(x=0, y=ln*41+8)

    #------------------- 折れ線グラフ描画 ------------------
    def _refresh_trend_graph(self):

        # ----------
        def _fixed(v:float):
            vv = 0.0 if v is None else max(0.0, min(0.4, float(v)))
            return T + YH -int((vv / 0.4) *YH)
        # ----------
        cv = self.cv_t_graph ;cv.delete("all")

        W, H       = 465, 260
        L, R, T, B = 25, 20, 5, 24
        XW, YH     = W -(L+R), H -(T+B)

        cv.create_rectangle(L, T, L+XW, T+YH, outline="#a4b7cb", width=1, fill="white")

        data = self.query._pack(by_series=True, for_trend=True)
        if not data:
            cv.create_text(L+XW / 2, T+YH / 2, text="No data", font=(MUI,11))
            return

        n     = len(data)
        step  = XW / max(1,(n-1))
        xs    = [L +int(round(i *step)) for i in range(n)]
        grade = [d["grade"] for d in data]

        show_sr = (self.flags[3]["sr_cumltv"][0] or self.flags[3]["sr_single"][0])
        show_st = (self.flags[3]["st_cumltv"][0] or self.flags[3]["st_single"][0])

        if show_sr:                  # Y軸ﾗﾍﾞﾙ(右)
            for yv in [3.0, 6.0, 10]:
                y = T +YH -int((yv / 10.0) *YH)
                cv._crtxt(W-R +5, y, text=f"{yv}", Anc="w", font=(GUI,9))
                if yv != 10:
                    cv.create_line(L, y, XW+L, y, fill="#d7d7d7", width=1)
        if show_st:                   # Y軸ﾗﾍﾞﾙ(左)
            for tv in [0.10, 0.20]:
                y   = _fixed(tv)
                cv.create_line(L, y, L+XW, y, fill="#d7d7d7", width=1)
                if tv != 0.15:
                    cv._crtxt(13, y, text=f"{tv:.2f}"[1:], font=(GUI,9))

        for i, x in enumerate(xs, 1): # X軸ﾗﾍﾞﾙ
            cv.create_text(x, T+YH+5, text=str(i), anchor="n", font=(GUI,8))

        for i, d in enumerate(data):  # ﾌﾗｲﾝｸﾞ線
            if d["has_F"] and self.flags[3]["disp_flying"][0]:
                cv.create_line(xs[i], T, xs[i], T+YH, fill="#FF2A2A", width=1)
        #-----------
        def draw_line(xs, ys, color, line=False):
            pts = [(xs[i], ys[i]) for i in range(n)]
            for i in range(1, len(pts)):
                g = grade[i-1] ;x1, y1 = pts[i-1] ;x2, y2 = pts[i]
                cv.create_line(x1, y1, x2, y2, fill=color, width=1)
                if not line:
                    cv.create_oval(x1-2, y1-2, x1+2, y1+2, fill=G_COL[g], outline="")
        #-----------
        ys_sr_c = [T +YH -int((min(max(d["sr_cumltv"], 0.0), 10.0)/ 10.0) *YH) for d in data]
        ys_sr_s = [T +YH -int((min(max(d["sr_single"], 0.0), 10.0)/ 10.0) *YH) for d in data]
        ys_st_c = [_fixed(d["st_cumltv"] or None) for d in data]
        ys_st_s = [_fixed(d["st_single"] or None) for d in data]

        if self.flags[3]["sr_cumltv"][0]: draw_line(xs, ys_sr_c, SRC_COL, True)
        if self.flags[3]["sr_single"][0]: draw_line(xs, ys_sr_s, SRS_COL)
        if self.flags[3]["st_cumltv"][0]: draw_line(xs, ys_st_c, STC_COL, True)
        if self.flags[3]["st_single"][0]: draw_line(xs, ys_st_s, STS_COL)

    #-----------------------  節間成績 更新 --------------------------
    def _refresh_series_panel(self, read_only:bool=False):

        for w in self.bd_seri.winfo_children(): w.destroy()

        if not read_only:
            self.s_years    = []
            self.s_year_idx = 0
            self.series_rows = self.query._pack(by_series=True, for_index=True)
            if not self.series_rows:
                self.cv_seri.configure(scrollregion=self.cv_seri.bbox("all")) ;return

            for year in reversed(self.series_rows.keys()): self.s_years.append(year)

            active_year = self.s_years[0]

        else: active_year = self.s_years[self.s_year_idx]

        self._apply_series_year_state()

        for year in self.series_rows.keys():
            if year == active_year:
                row = self.series_rows[year]

        for r1, seri in enumerate(reversed(row)):
            start, end, vid, title, grade, fin_d, interval, _, slots = seri.values()

            fr_grid = cFr(self.bd_seri, W=352, H= 183, **TITLE_B, Bd=(1,GR))
            fr_term = cFr(fr_grid,   W=350, H=  20, **TITLE_B, px=1)
            fr_grde = cFr(fr_grid,   W= 45, H=  20,            px=1)
            fr_titl = cFr(fr_grid,   W=300, H=  20, **TITLE_B)
            fr_cell = cFr(fr_grid,   W=350, H= 132)

            fr_grid._grid(R=r1, C=0,          py=3    )
            fr_term._grid(R=0,  C=0, Cspan=2, py=1    )
            fr_grde._grid(R=1,  C=0,          py=3    )
            fr_titl._grid(R=1 , C=1,          py=(0,7))
            fr_cell._grid(R=2 , C=0, Cspan=2          )

            fr_grde.Cconf(0, Min= 45) ;fr_grde.Rconf(0, Min=20)
            fr_term.Cconf(0, Min=300) ;fr_term.Rconf(0, Min=20)
            fr_term.Cconf(1, Min= 45)
            fr_titl.Cconf(0, Min=300) ;fr_titl.Rconf(0, Min=20)

            intvl = f"[節間 {interval}{HS}{HS}日]" if interval else f"[節間  ー  ]"
            term  = f"{intvl} {to_range(start, end, 1)}"

            cLbl(fr_term, text=term, **TITLE_BF, font=(MUI,8), Anc="w")._grid(R=0, C=0, px=2)
            cLbl( fr_term, text=w_txt(VENUES[vid]), font=(MUI,8), **HDR_BF, Bd=(1,RD), px=3
                 )._grid(R=0, C=1)
            cLbl(fr_grde, **GOPT[grade], Bd=(2,RA))._grid(R=0, C=0)
            cLbl(fr_titl, text=title, Anc="w", **GTITLE[grade])._grid(R=0, C=0, px=8, py=(3,0))
            for row, n in zip(range(5),[23,24,27,30,28]):
                fr_cell.Rconf(row, Min=n)

            for col, item in enumerate(slots):
                d     = item['date']
                r_no  = f"{item['r_no']}" if item['r_no'] else ""
                frn   = item["frn"]
                cour  = item["cour"]
                s_adj = float(abs(item['s_adj'])) if item['s_adj'] else None
                slit  = f"{s_adj:.2f}"[1:] if s_adj else ""
                rnk   = convert_rank(self, item["finish"], item["final"], item["prefnl"], cour)
                opt1  = dict(font=(MUI,7,BD), Bd=(1,RA), HLth=2, HLbg="#B3FFC2") if item["prefnl"] else (
                        dict(font=(MUI,7,BD), Bd=(1,RA), HLth=2, HLbg="#70BBFF")  if item["final" ] else
                        dict(font=(MUI,7,BD), Bd=(1,GR), HLth=0, HLbg="black"))
                fg3   = ( "red"  if item["finish"] == "F" or s_adj >= 0.20 else
                          "blue" if s_adj < 0.10 else "black" ) if s_adj else "black"
                opt0  = ( dict(text="", font=(MUI,7,BD), **NOR_OPT) if item["day_no"] is None else
                          dict(text=w_txt("初日"), font=(MUI,7,BD), **BTN2_OFF)   if item["day_no"] == 1 else
                          dict(text=w_txt("最終日"), font=(MUI,7,BD), **BTN2_OFF) if fin_d          == d else
                          dict(text=f"帰{HS}郷", font=(MUI,8), **RETIR_OPT) if item["day_no"] == 0 else
                          dict(text=f"{item['day_no']}{HS}{HS}日目", font=(MUI,7,BD), **BTN2_OFF)                  )

                fr_cell.Cconf(col, Min=25)
                for r2 in range(5):
                    py  = (0,3) if item["final"] and r2 == 4 else 0
                    opt = { 0:dict(           **opt0,                                     ),
                            1:dict(text=r_no, **opt1                    ),
                            2:dict(text=cour, **FRM_COLOR[frn], font=(GUI,9,BD), Bd=(2,RD)),
                            3:dict(text=slit, fg=fg3, bg=WHITE, font=(MUI,8), Bd=(1,GR)),
                            4:dict(**rnk,                                                 ), }
                    lbl = cLbl(fr_cell, **opt[r2])
                    if r2 == 0:
                        if col % 2 == 1:
                            continue
                        lbl._grid(R=0, C=col, Cspan=2)
                    else:
                        lbl._grid(R=r2, C=col, py=py)
                    if r2 == 1 and item["finish"]:
                        lbl.bind("<Button-1>", lambda e, d=d, v=vid, r=item['r_no']:brouse_replay(d,v,r))
                        lbl._config(Csr="hand2")
                    if r2 == 4 and item["finish"]:
                        lbl.bind("<Button-1>", lambda e, d=d, v=vid, r=item['r_no']:
                                               self.parent.parent.open_race_window(d,v,90,False,race_no=r) )
                        lbl._config(Csr="hand2")

        self.cv_seri.configure(scrollregion= self.cv_seri.bbox("all"))

    #---------------------------------------------
    def _apply_series_year_state(self):

        if self.s_years: self.lbl_year.config(text=f"{self.s_years[self.s_year_idx]} 年")
        else:            self.lbl_year.config(text="----")

        if self.s_year_idx < len(self.s_years) -1: self.btn_prev.config(state="normal")
        else:                                    self.btn_prev.config(state="disable")
        if self.s_year_idx >= 1:                   self.btn_next.config(state="normal")
        else:                                    self.btn_next.config(state="disable")

    #------------------------- 分布図 描画 ---------------------------
    def _build_distribute_ui(self):

        fr_left  = cFr(self.distr, W=430, H=205) ;fr_left._grid( R=0, C=0, py=(15,0))
        fr_right = cFr(self.distr, W=330, H=205) ;fr_right._grid(R=0, C=1, py=(15,0))

        self.lb_totl = cLbl(fr_left, font=(MUI,8,BD), bg="#4A6A9A", fg="white", Bd=(1,RA))
        self.lb_totl._grid(R=0, C=0, px=1, py=1)
        self.lb_totl._cBind("<Button-1>",lambda e:self._change_disp())

        for r in range(7):
            fr_left.Rconf(r, Min=27) ;fr_right.Rconf(r, Min=27)
        for c in range(7):
            fr_left.Cconf(c, Min=60)
            if c <= 5: fr_right.Cconf(c, Min=55)

        for col in range(1,7):
            btn = cBtn( fr_left, text=f"{col} 着", font=(MUI,8), **HDR_OPT,
                               Cmd=lambda r=col:self._toggle_subject_rank(r) )
            btn._grid(R=0, C=col, py=(0,1))
            self.dist_refs["rk_btn"][col] = btn

        for row in range(1,7):
            btn = cBtn( fr_left, text=f"{row}コース", font=(MUI,8,BD), **HDR_OPT,
                                  Cmd=lambda c=row:self._toggle_subject_course(c) )
            btn._grid(R=row, C=0, px=1)
            self.dist_refs["c_btn"][row] = btn

            for col in range(1,7):
                cell = cLbl(fr_left, Bd=(1,RD))
                cell._grid(R=row, C=col)
                self.dist_refs["cells"][(row,col)] = cell

        for col, (key,lbl) in enumerate(WM_COLS):
            cLbl( fr_right, text=lbl, py=1, font=(MUI,8,BD), **HDR_OPT
                 )._grid(R=0, C=col, py=(0,1))
            for row in range(1, 7):
                bg   ="#e9e6e6" if row >=2 and col == 0 else "white"
                cell = cLbl(fr_right, py=1, Bd=(1,RD), bg=bg)
                cell._grid(R=row, C=col)
                self.dist_refs["wm_cells"][(row,key)] = cell

        self._refresh_course_btn()

    #-----------------------------------------------------------------
    def _render_distribute_table(self):

        own_cnt = self.data_rows["own_cnt"]
        oth_cnt = self.data_rows["oth_cnt"]
        oth_by  = self.data_rows["oth_by_r"]
        own_row = self.data_rows["win_move"]
        oth_row = self.data_rows["subj_wm"]
        starts  = self.data_rows["starts"]

        total = own_cnt[self.course][self.rank] if self.rank else starts[self.course]
        self.lb_totl.config(text=f"{total}")

        for row in range(1,7):
            vt  = 0
            ttl = starts[row] if self.course == 0 else total
            for col in range(1,7):

                bd = (1,RD)
                f  = (MUI,8,BD) if col == 1 else (MUI,8)
                bg = "white"    if col <= 3 else "#e9e6e6"

                if self.course == row and (self.rank == 0 or self.rank == col):
                    v  = own_cnt[row][col]
                    bg = "#cce8ff" ;bd = (1,GR)
                elif self.course == 0: v = own_cnt[row][col]
                elif self.rank   == 0: v = oth_cnt[self.course][row][col]
                else:                  v = oth_by[self.course][self.rank][row][col]

                vt += v
                if v: text = v if self.dist_refs["disp"] else f"{(vt / ttl *100):.1f}"
                else: text = ""
                self.dist_refs["cells"][(row,col)]._config(text=text, bg=bg, font=f, Bd=bd)

        for row in range(1,7):
            if self.rank in range(1,7): wmv = oth_row[self.course][self.rank][row]
            else:
                if self.course == 0:    wmv = own_row[row][row]
                else:                   wmv = own_row[self.course][row]

            for col, (key,lbl) in enumerate(WM_COLS):
                if row >= 2 and col == 0: continue
                cnt = wmv[key] or ""

                if row == self.course: opt =dict(bg="#cce8ff", font=(MUI,9,BD), Bd=(1,GR))
                elif col >= 4:         opt =dict(bg="#e9e6e6", font=(MUI,9),    Bd=(1,RD))
                else:                  opt =dict(bg="white",   font=(MUI,9),    Bd=(1,RD))
                self.dist_refs["wm_cells"][(row,key)]._config(text=cnt, **opt)

    #-----------------------------------
    def _change_disp(self):

        if self.dist_refs["disp"] == 1:
            self.dist_refs["disp"] = 0
            self.lb_totl._config(Bd=(1,GR))
        else:
            self.dist_refs["disp"] = 1
            self.lb_totl._config(Bd=(1,RA))

        self._render_distribute_table()
    #-----------------------------------
    def _toggle_subject_rank(self, rk:int):

        if self.rank == rk:
            self.rank = 0
        else:
            if self.course != 0:
                self.rank = rk
            else: return

        for rk, b in self.dist_refs["rk_btn"].items():
            if self.rank == rk: b._config(**HL_GREEN)
            else:               b._config(**HDR_OPT)

        self._render_distribute_table()
    #-----------------------------------
    def _toggle_subject_course(self, c:int):

        if self.course == c:
            if self.rank ==0:
                self.course = 0
            else: return
        else:
            self.course = c
        self._refresh_course_btn()
        self._render_distribute_table()
        self._refresh_series_panel()
    #-----------------------------------
    def _refresh_course_btn(self):

        for c, b in self.dist_refs["c_btn"].items():
            if self.course == c: b._config(**HL_GREEN)
            else:                b._config(**HDR_OPT)


    # --------------- 優勝実績(G2以上) / コメント更新 ----------------
    def _refresh_achievement_panel(self):

        for w in self.bd_ach.winfo_children(): w.destroy()
        self.txt_comment = None

        self._sync_ach_header_buttons()

        if self.ach_mode == "comment":
            self._render_comment_panel()
            return

        sql = """
            SELECT e.date,
                   r.venue_id,
                   r.grade,
                   r.series_title

              FROM Race_entries e
              JOIN Races r
                ON e.race_id  = r.race_id
             WHERE e.player_id   = ?
               AND e.finish_rank = 1
               AND r.grade      IN (2, 3, 4, 5)
               AND r.is_final    = 1
               AND r.status      = 'held'
               AND e.date BETWEEN ? AND ?
          ORDER BY e.date DESC
              """
        params       = (self.player_id, date(2005, 1, 1).isoformat(), self.date_to)
        rows         = dal.fetch_all(sql, params) or []
        grade_color  = ["black", "black", "black", "blue", "blue", "red"]

        for r, row in enumerate(rows):
            d_disp = to_date(row["date"]).strftime("%y/%m/%d")
            v_name = VENUES[int(row["venue_id"])]
            grade  = GRADE[int(row["grade"])]
            title  = row["series_title"]
            bg     = "white" if r %2 == 0 else "#EFEFEF"
            fg     = grade_color[int(row["grade"])]
            fr_row = cFr(self.bd_ach, W=381, H=24, bg=bg)
            fr_row._grid(R=r, C=0)

            fr_row.Cconf(3, W=1)

            cLbl(fr_row, text=d_disp, bg=bg, font=(MUI,8   ), Anc="w"
                 )._grid(R=0, C=0, px=(2,0))
            cLbl(fr_row, text=v_name, bg=bg, font=(MUI,7,  ), Anc="w", W=4
                 )._grid(R=0, C=1, px=(0,0))
            cLbl(fr_row, text=grade,  bg=bg, font=(GUI,8,BD), Anc="w", fg=fg
                 )._grid(R=0, C=2, px=(0,2))
            cLbl(fr_row, text=title,  bg=bg, font=(GUI,8   ), Anc="w"
                 )._grid(R=0, C=3, px=(0,0))

        self.cv_ach.configure(scrollregion=self.cv_ach.bbox("all"))

    # -------- 実績/コメント 切替・更新 ----------
    def _toggle_ach_mode(self):

        if self.cmt_editing:
            ans = messagebox.askyesno("確認", "編集を破棄して切替えますか？", parent=self)
            if not ans:
                return
            self.cmt_editing = False

        if self.ach_mode == "archive":
            self.ach_mode = "comment"
        else:
            self.ach_mode = "archive"

        self._sync_ach_header_buttons()
        self._refresh_achievement_panel()

    # --------------------------------------------
    def _sync_ach_header_buttons(self):

        if self.ach_mode == "comment":
            self.lb_ach_hdr.config(text="選手 コメント")
            self.bt_cmt_edit.place(**self.place_info["edit"])
            self.bt_cmt_save.place(**self.place_info["save"])
            self.bt_cmt_edit._config( state="disabled" if self.cmt_editing else "normal",
                                      **(HL_YELL if self.cmt_editing else BTN2_OFF)       )
            self.bt_cmt_save._config(state="normal" if self.cmt_editing else "disabled")
        else:
            self.lb_ach_hdr.config(text="タイトル 実績 一覧")
            self.bt_cmt_edit.place_forget() 
            self.bt_cmt_save.place_forget() 

    # --------------------------------------------
    def _fetch_player_comment(self) -> str:

        row = dal.fetch_one("""
                   SELECT comment
                     FROM Players
                    WHERE player_id = ?
                   """,
                   (self.player_id,) )

        if not row: return ""
        val = row["comment"] if isinstance(row, dict) or hasattr(row, "keys") else row[0]
        return val or ""

    # --------------------------------------------
    def _start_comment_edit(self):

        if self.ach_mode != "comment" or self.txt_comment is None:
            return
        self.cmt_editing = True
        self._sync_ach_header_buttons()
        self.txt_comment.configure( state=tk.NORMAL, bg=WHITE, relief=SK, bd=1)
        self.txt_comment._focus_set(self.parent.app)

    # --------------------------------------------
    def _save_player_comment(self):

        if self.ach_mode != "comment" or self.txt_comment is None:
            return
        new_comment = self.txt_comment.get("1.0", "end-1c")

        dal.execute("""
            UPDATE Players
               SET comment   = ?
             WHERE player_id = ?
            """,
            (new_comment, self.player_id) )

        self.cmt_editing = False
        self._sync_ach_header_buttons()
        self.txt_comment.configure(state=tk.DISABLED, bg="#F7F9FC", relief="flat", bd=0)

    # --------------------------------------------
    def _render_comment_panel(self):

        text   = self._fetch_player_comment()
        state  = tk.NORMAL if self.cmt_editing else tk.DISABLED
        bg     = WHITE     if self.cmt_editing else "#F7F9FC"
        relief = SK        if self.cmt_editing else "flat"
        bd     = 1         if self.cmt_editing else 0

        self.txt_comment = cTxt( self.bd_ach, W=44, H=9, wrap=tk.WORD, font=(MUI,10),
                                 bg=bg, fg=BLACK1, Rel=relief, bd=bd)
        self.txt_comment.insert("1.0", text)
        self.txt_comment.configure(state=state)
        self.txt_comment.place(x=0, y=0, width=376, height=198)

        if self.cmt_editing:
            self.txt_comment.focus_set()

        self.cv_ach.configure(scrollregion=self.cv_ach.bbox("all"))
    # ----------------------------------
    def _get_seasons_key(self):

        rows = dal.fetch_all("""
            SELECT DISTINCT year, season
              FROM Season_result
             WHERE player_id = ?
               AND year >= 2005
          ORDER BY year ASC, season ASC
            """,
            (self.player_id,) )

        return [(r["year"], r["season"]) for r in rows]

    #-----------------------------------
    @staticmethod
    def _this_term_start(today:date):

        if 5 <= today.month <= 10: return date(today.year,  5, 1)
        if      today.month >= 11: return date(today.year, 11, 1)

        return date(today.year-1, 11, 1)
    #-----------------------------------
    @staticmethod
    def _add_months(d:date, n:int):

        y    = d.year + (d.month-1 + n)//12
        m    =          (d.month-1 + n) %12 +1
        last = (date(y + (m==12), (m%12) +1, 1) - timedelta(days=1)).day

        return date(y, m, min(d.day, last))
    #-----------------------------------
    @staticmethod
    def _period_for_season(year:str, season:int):

        if season == 1: d_frm = f"{year -1}-05-01" ; d_to = f"{year -1}-10-31"
        if season == 2: d_frm = f"{year -1}-11-01" ; d_to = f"{year   }-04-30"

        return to_date(d_frm), to_date(d_to)
    # ----------------------------------
    def _same_period(self, p):

        PlayerClassificationWindow(self, regist_period=p)
    # ----------------------------------
    def _same_region(self, r):

        PlayerClassificationWindow(self, region=r)

    # 外部から選手切替--------------------------------------
    def set_player(self, player_id:int, venue_id:int=None):

        self.player_id = player_id
        self.venue_id  = venue_id
