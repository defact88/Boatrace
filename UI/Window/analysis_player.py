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

from Custum_func        import cFr, cLbl, cBtn, cCvs, cSrb, cTxt
from queries            import Query
from widgets            import set_player_image, framing_graph
from classification     import PlayerClassificationWindow
from brouse_play        import brouse_replay
from color_picker       import MyColor ##

GUI, MUI, HNH, CBR     = "Yu Gothic UI", "Meiryo UI", "Helvetica Neue Heavy", "Cambria"
GR, SD, RD, RA, SK, BD = "groove", "solid", "ridge", "raised", "sunken", "bold"
ALL, CT                = "nsew", "center"

VENUES    = [ "", " 桐生 "," 戸田 ","江戸川","平和島","多摩川","浜名湖"," 蒲郡 "," 常滑 ",
                  "　津　"," 三国 ","びわこ","住之江"," 尼崎 "," 鳴門 "," 丸亀 "," 児島 ",
                  " 宮島 "," 徳山 "," 下関 "," 若松 "," 芦屋 "," 福岡 "," 唐津 "," 大村 ", ]

GRADE     = ["一般", " G3 ", " G2 ", " G1 ", "PG1", " SG "]
COL_KEYS  = ["全", "SG", "G1", "G2", "一 般"]

ROW_KEYS  = [ ("starts",      "出走 数"),
              ("series_cnt",  "出場 節"),
              ("score_ave",   "勝率"   ),
              ("st_ave",      "平均 ST"),
              ("to_prefin",   "準優 出"),
              ("to_final",    "優 出"  ),
              ("victory",     "優 勝"  ),
              ("r1",          "1 着"   ),
              ("r2",          "2 着"   ),
              ("r3",          "3 着"   ),
              ("r4",          "4 着"   ),
              ("r5",          "5 着"   ),
              ("r6",          "6 着"   ),
              ("F_L",         "F / L"  ), ]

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

HDR_COL = "#E0E1F4"
HDR_BG  = "#2B4A7A"
BTN_BG  = "#385f9b"
WHITE   = "#FFFFFF"
PURPLE  = "#b050d0"
YELL1   = "#FFF6B0"
YELL2   = "#FFD700"
YELL3   = "#F1EE62"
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
GREEN3  = "#e3ffde"

HDR_B    = dict(bg=HDR_BG)
HDR_BF   = dict(bg=HDR_BG, fg=WHITE)
BTN1_BF  = dict(bg=GRAY1,  fg=BLACK1)
BTN2_BF  = dict(bg=BTN_BG, fg=WHITE)
BTN1_OFF = dict(bg=GRAY1,  fg=BLACK1,    Bd=(1,RA))
BTN2_OFF = dict(bg=BTN_BG, fg="#EDEDED", Bd=(2,RA))
HDR_OPT  = dict(bg=HDR_BG, fg=WHITE,     Bd=(2,RA))

HL_GREEN = dict(bg=GREEN3, fg=BLACK1, Bd=(1,SK))
HL_BLUE  = dict(bg=BLUE3,  fg=BLACK1, Bd=(1,SK))
HL_YELL  = dict(bg=YELL1,  fg=BLACK1, Bd=(1,SK), font=(MUI,8))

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

CLS_COLOR = { "A1": dict(fg="blue",    bg="white", font=(GUI,10,BD)),
              "A2": dict(fg="#008000", bg="white", font=(GUI,10,BD)),
              "B1": dict(fg="black",   bg="white", font=(GUI,10   )),
              "B2": dict(fg="red",     bg="white", font=(GUI,10,BD))  }

CEL_W  = 66
CEL_H  = 26
TBL_W  = CEL_W  *6 -1
TBL_H  = CEL_H *15 -1

C_W    = 72
CLW    = (C_W *5)+2

# ----------------------------
def wid_txt(s:str) -> str:

    s = str(s)
    hair = "\u200A" 

    return hair.join(list(s))
#-----------------------------
def to_date(x) -> date:

    if isinstance(x, date): return x
    if isinstance(x,  str): return date.fromisoformat(x)

    raise ValueError("date conv error")

#-----------------------------
def to_range(df:date, dt:date, n:int) -> str:

    year_f = wid_txt(f"{to_date(df).year}年")
    year_t = wid_txt(f"{to_date(dt).year}年")
    date_f = f"{to_date(df).month:2}月 {to_date(df).day:2}日"
    date_t = f"{to_date(dt).month:2}月 {to_date(dt).day:2}日"

    if n == 1: return f"{year_f}      {date_f}  ～  {date_t}"
    if n == 2: return f"{year_f}  {wid_txt(date_f)}  ～  {year_f}  { wid_txt(date_t)}"

# ----------------------------
def convert_rank(rank:int|str, final:int, prefinal:int):

    if prefinal:
        fg = "blue" if rank in (1,2) else "red" if rank in ("F","L","S1","K","妨") else "black"
        return dict(text=PREFINAL_RNK[rank], font=(GUI,9,BD), fg=fg) 
    elif final:
        font = (MUI,12,BD) if rank in range(1,7) else (GUI,9,BD) if rank == "妨" else (MUI,10,BD)
        fg = "blue" if rank == 1 else "red" if rank in ("F","L","S1","K","妨") else "black"
        return dict(text=FINAL_RNK[rank], font=font, fg=fg)

    else:
        fg = "red" if rank in ("F","L","S1","K","妨") else "black"
        return dict(text=rank, font=(GUI,9,BD), fg=fg) 

#===============================================================================
class PlayerAnalysisWindow(tk.Toplevel):

    def __init__(self, parent, p_id:int, v_id:int=None, d_iso:str=None, cou:int=0):
        super().__init__(parent)

        self.title("")
        self.geometry("1201x970+85+94")
        self.resizable(False, False)
        self.parent     = parent
        self.date_from  = date.today()
        self.date_to    = date.today()

        self.query       = None
        self.data_rows   = None
        self.series_rows = None
        self.s_years     = []
        self.year_idx    = 0
        self.adjustment  = False
        self.overall     = self.parent.overall

        self.course      = cou
        self.rank        = 0
        self.dist_refs   = {}
        self.ach_mode    = "archive"
        self.cmt_editing = False
        self.txt_comment = None
        self.disp        = 1
        self.player_id   = p_id
        self.venue_id    = v_id
        self.period      = 12
        self.grade_state = {(0,1):not parent.exclude_gen, (2,):True, (3,4):True, (5,):True}
        self.grade_key   = [x for k, v in self.grade_state.items() if v for x in k]

        self.trend_state  = {  "sr_single":True,   "sr_cumltv":True,
                               "st_single":False,  "st_cumltv":False }

        self.filter_state = {   "str_wind":False,      "local":False,
                              "all_ladies":False, "not_ladies":False,
                                    "rain":False,  "sea_water":False,
                             "fresh_water":False,      "river":False,
                                "brackish":False, "has_flying":False, 
                                "point_up":False,                     }

        self.filter_dict  = {   "str_wind":("wind_spd",        5),
                                   "local":("venue_id", self.venue_id),
                              "all_ladies":("all_ladies",      1),
                              "not_ladies":("all_ladies",      0),
                                    "rain":("weather",      "雨"),
                               "sea_water":("water_type", "海水"),
                             "fresh_water":("water_type", "淡水"),
                                   "river":("water_type", "河川"),
                                "brackish":("brackish",   "汽水"),
                              "has_flying":("flying",       True),
                                "point_up":("point_up",     True),   }

        self.bg = MyColor("#336699") ##
        self.fg = MyColor("#FF5733") ##

        self._build_ui()
        self._load_player_basic(self.player_id)
        self._refresh_classes()
        self._apply_period("9M")

        self._update_rows()
        self._refresh_players_data()
        self._refresh_bar_graph()
        self._refresh_trend_graph()
        self._refresh_series_panel()
        self._refresh_achievement_panel()

    # ====================== UI ============================
    def _build_ui(self):

        fr_root  = cFr(   self, W=1181, H=960)
        fr_main  = cFr(fr_root, W= 800, H=720)
        fr_side  = cFr(fr_root, W= 381, H=702, Bd=(1,SD))
        fr_botm  = cFr(fr_root, W=1181, H=230)

        fr_body  = cFr(fr_main, W= 800, H=420)
        fr_grph  = cFr(fr_main, W= 800, H=300)

        fr_left  = cFr(fr_body, W= 390, H=420)
        fr_right = cFr(fr_body, W= 390, H=389)
        fr_term  = cFr(fr_body, W= 350, H= 28)

        fr_plyr  = cFr(fr_left, W= 390, H=210)
        fr_clss  = cFr(fr_left, W= CLW, H= 66)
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
        fr_clss._grid( R=1, C=0,            py=(10,10))
        fr_btnA._grid( R=2, C=0,            py=( 0, 6))
        fr_btnB._grid( R=3, C=0,            py=( 0, 6))
        fr_btnC._grid( R=4, C=0,            py=( 0, 6))
        fr_btnD._grid( R=5, C=0,            py=( 0, 6))
        fr_Gbtn._grid( R=0, C=0, py=(8,0))
        fr_Tbtn._grid( R=0, C=1, py=(8,0))
        fr_trnd._grid( R=1, C=1)
        fr_bar._grid(  R=1, C=0)

        self.fr_b_graph.place(x=0, y=0)
        self.cv_t_graph.place(x=0, y=0)

        self.distr._grid(R=0, C=0)
        self.achiv._grid(R=0, C=1)

        # 選手ﾌﾟﾛﾌｨｰﾙ --------
        lb_img = cLbl(fr_imag)
        lb_img._grid(R=0, C=0)
        set_player_image(lb_img, self.player_id, (140, 198))
        for r in range(7):
            fr_prof.Rconf(r, Min=29)
        fr_prof.Cconf(0, Min=70) ;fr_prof.Cconf(1, Min=146)

        self.basic_vars = {          "name": tk.StringVar(value=""),
                                "player_id": tk.StringVar(value=""),
                            "regist_period": tk.StringVar(value=""),
                                  "regions": tk.StringVar(value=""),
                                      "age": tk.StringVar(value=""),
                               "birthplace": tk.StringVar(value=""),
                                   "career": tk.StringVar(value=""),  }

        rows = [ ("選手名",  "name"   ), ("登録番号", "player_id"    ),
                 ("年齢",    "age"    ), ("登録期",   "regist_period"),
                 ("所属支部","regions"), ("出身地",   "birthplace"   ),  
                 ("選手歴", "career")                                   ]

        for r,(cap,key) in enumerate(rows):
            cLbl(fr_prof, text=cap, **HDR_OPT, font=(MUI,8,BD), py=5)._grid(R=r, C=0)
            lbl = cLbl(fr_prof, Txtv=self.basic_vars[key], font=(MUI,9),Bd=(1,GR))
            lbl._grid(R=r, C=1)
            if r == 3:
                lbl.bind("<Button-1>",lambda e:self._same_period())
                lbl.config(cursor="hand2")
            if r == 4:
                lbl.bind("<Button-1>",lambda e:self._same_region())
                lbl.config(cursor="hand2")

        # 直近5期適用級 ------
        self._class = {}
        self.season = {}
        self.sc_ave = {}

        y_s = self._5seasons()

        for c in range(5):
            frA = cFr(fr_clss, W=C_W, H=20) ;frA._grid(R=0, C=c)
            frB = cFr(fr_clss, W=C_W, H=22) ;frB._grid(R=1, C=c)
            frC = cFr(fr_clss, W=C_W, H=22) ;frC._grid(R=2, C=c)
            frA.Cconf(0, W=1); frA.Rconf(0, W=1)
            frB.Cconf(0, W=1); frB.Rconf(0, W=1)
            frC.Cconf(0, W=1); frC.Rconf(0, W=1)
            l_a = cLbl(frA, font=(MUI,8), **HDR_OPT)  ;l_a._grid(R=0, C=0)
            l_b = cLbl(frB, font=(GUI,10), Bd=(1,GR)) ;l_b._grid(R=0, C=0)
            l_c = cLbl(frC, font=(MUI,8),  Bd=(1,GR)) ;l_c._grid(R=0, C=0)

            key = y_s[4-c]
            l_a.bind("<Button-1>",lambda e, k=key: self._on_switch(k, 0))

            self.season[key] = l_a ;self._class[key] = l_b ;self.sc_ave[key] = l_c

        # 成績データテーブル--
        self.fr_tbl = cFr(fr_right, W=TBL_W, H=TBL_H, Bd=(1,RD))
        self.fr_tbl._grid(R=0, C=0)

        self.fr_tbl.Cconf(0, minsize=CEL_W -8) ;self.fr_tbl.Rconf(0, minsize=CEL_H -3)

        for c in range(1, len(COL_KEYS)+1): self.fr_tbl.Cconf(c, Min=CEL_W)
        for r in range(1, len(ROW_KEYS)+1): self.fr_tbl.Rconf(r, Min=CEL_H)

        self.cells = {}
        # ----------
        def make_cell(r:int, c:int, text:str, f:str):
            opt = HDR_OPT if (r==0 or c==0) else {"bg":"white", "Bd":(1,GR)}
            lbl = cLbl(self.fr_tbl, text=text, font=f, **opt)
            lbl._grid(R=r, C=c)
            self.cells[(r,c)] = lbl
        #-----------
        make_cell(0, 0, text="", f=(MUI,10))
        for c, cap in enumerate(COL_KEYS, start=1):
            make_cell(0, c, text=cap, f=(MUI,8,BD))
        for r, (_, cap) in enumerate(ROW_KEYS, start=1):
            make_cell(r, 0, text=cap, f=(MUI,8,BD))
        for r in range(1, len(ROW_KEYS) +1):
            for c in range(1, len(COL_KEYS) +1):
                make_cell(r, c, text="-", f=(MUI,9))

        fr_term.Rconf(0, Min=31) ;fr_term.Cconf(0, Min=350)
        self.term = cLbl(fr_term, font=(MUI,9)) ;self.term._grid(R=0, C=0)

        # ボタン -------------
        self.btns   = [{}, {}, {}, {}, {}]
        self.length = {}
        # ----------
        def mk_btn(fr, txt, key, idx, w, px):
            if not fr in self.length.keys():
                self.length[fr] = 0
            self.length[fr] += px[0]
            b = cBtn(fr, text=txt, **BTN2_OFF, Cmd=lambda k=key:self._on_switch(k,idx))
            b.place(x=self.length[fr], y=2, height=21, width=w*9)
            self.length[fr] += w *9 +px[1]
            self.btns[idx][key] = b
            return b
        # ----------
        mk_btn(fr_btnA, "全期間",     "ALL",         0,  7,  (2,2))
        mk_btn(fr_btnA, "今期",       "THIS",        0,  7, (0,12))
        for m in [3,6,9]:
            mk_btn(fr_btnA, f"{m} ヶ月", f"{m}M",    0,  6,  (2,2))
        mk_btn(fr_btnA, "1 年",       "1Y",          0,  6,  (2,2))
        mk_btn(fr_btnB, "<<",         "pre_y",       4,  4, (30,2))
        mk_btn(fr_btnB, "<",          "pre_m",       4,  4,  (2,5))
        self.lb_period = cLbl(fr_btnB, text=" 1 年  0 ヶ月", font=(MUI,8), **HL_BLUE, px=8)
        self.lb_period.place(x=self.length[fr_btnB], y=2, height=22, width=90)
        self.length[fr_btnB] += 90
        mk_btn(fr_btnB, ">",          "next_m",      4,  4,  (5,2))
        mk_btn(fr_btnB, ">>",         "next_y",      4,  4,  (2,2))
        mk_btn(fr_btnB, "指定期間",   "adjust",      0,  7, (15,2))
        mk_btn(fr_btnC, "当 地",      "local",       3,  6,  (3,3))
        mk_btn(fr_btnC, "海水",       "sea_water",   3,  6,  (3,3))
        mk_btn(fr_btnC, "淡水",       "fresh_water", 3,  6,  (3,3))
        mk_btn(fr_btnC, "河川",       "river",       3,  6,  (3,3))
        mk_btn(fr_btnC, "混合戦",     "not_ladies",  3,  6,  (3,3))
        mk_btn(fr_btnC, "女子戦",     "all_ladies",  3,  6,  (3,3))

        mk_btn(fr_btnD, "強 風",      "str_wind",    3,  6,  (3,3))
        mk_btn(fr_btnD, "雨",         "rain",        3,  6,  (4,4))
        mk_btn(fr_btnD, "ﾌﾗｲﾝｸﾞ",     "has_flying",  3,  6,  (3,3))
        mk_btn(fr_btnD, "点増し",     "point_up",    3,  7, (50,10))

        mk_btn(fr_Gbtn, "SG",          (5,),         1,  7, (20,4))
        mk_btn(fr_Gbtn, "G1",          (3, 4),       1,  7,  (4,4))
        mk_btn(fr_Gbtn, "G2",          (2,),         1,  7,  (4,4))
        mk_btn(fr_Gbtn, "一般/G3",     (0, 1),       1,  7,  (4,4))

        mk_btn(fr_Tbtn, "勝 率 ( 単 )", "sr_single", 2,  9, (40,5))
        mk_btn(fr_Tbtn, "勝 率 (累 積)","sr_cumltv", 2,  9,  (4,4))
        mk_btn(fr_Tbtn, "ＳＴ ( 単 )",  "st_single", 2,  9, (30,5))
        mk_btn(fr_Tbtn, "ＳＴ (累 積)", "st_cumltv", 2,  9,  (4,4))

        # サイド =======================
        # 節間成績------------
        hdr = cFr(fr_side, W=379, H=30, **HDR_B, Bd=(1,RD))
        bdy = cFr(fr_side, W=379, H=670)
        hdr._grid(R=0, C=0)
        bdy._grid(R=1, C=0)

        self.btn_prev = cBtn(hdr, text="＜", W=6, font=(MUI,7,BD), **HDR_BF, Com=lambda:self._on_series_btn(+1))
        self.btn_next = cBtn(hdr, text="＞", W=6, font=(MUI,7,BD), **HDR_BF, Com=lambda:self._on_series_btn(-1))

        self.lbl_year = cLbl(hdr, text="---- 年", font=(MUI,8,BD), **HDR_BF)

        self.btn_prev._grid(R=0, C=0, px=(90, 0), py=1)
        self.lbl_year._grid(R=0, C=1, px=(30,30), py=1)
        self.btn_next._grid(R=0, C=2, px=( 0,90), py=1)

        self.btn_prev.config(state="disable")
        self.btn_next.config(state="disable")

        self.canvas = cCvs(bdy,    W=352, H=665)
        self.scrbar = cSrb(bdy, orient="vertical", Com=self.canvas.yview)
        self.body   = cFr(self.canvas, bg="#1F1F1F")

        self.canvas._config(YsrCmd=self.scrbar.set)

        self.canvas._grid(R=0, C=0)  ;self.canvas.grid_propagate(False)
        self.scrbar._grid(R=0, C=1, Stk="ns") ;self.scrbar.grid_propagate(False)

        self.window = self.canvas.create_window((0, 0), window=self.body, anchor="nw")
        #----------┐
        def _on_close():
           self.destroy()
        #------
        def _on_conf(event=None):
            self.canvas._config(scrollregion=self.canvas.bbox("all"))
            self.canvas.itemconfig(self.window, width=self.canvas.winfo_width())
        #------
        def _on_mousewheel(e):
            hovered_widget = e.widget.winfo_containing(e.x_root, e.y_root)
            if hovered_widget:
                if str(hovered_widget).startswith(str(self.ach_canvas)):
                    self.ach_canvas.yview_scroll(int(-1 *(e.delta / 120)), "units")
                elif str(hovered_widget).startswith(str(self.canvas)):
                    self.canvas.yview_scroll(int(-1 *(e.delta / 120)), "units")
        #----------┘
        self.bind("<MouseWheel>", _on_mousewheel)
        self.body.bind( "<Configure>", _on_conf)
        self.canvas.bind("<Configure>", _on_conf)
        self.protocol("WM_DELETE_WINDOW", _on_close)

        fr_ach_hdr = cFr(self.achiv, **HDR_B, W=399, H=28) ;fr_ach_hdr._grid(R=0, C=0)

        self.bt_ach_mode = cBtn( fr_ach_hdr, text="切 替", font=(MUI,8), **BTN2_OFF,
                                 Com=self._toggle_ach_mode )
        self.lb_ach_hdr  = cLbl(fr_ach_hdr, text="タイトル 実績", **HDR_BF, font=(MUI,9))
        self.bt_cmt_edit = cBtn( fr_ach_hdr, text="編 集", font=(MUI,8), **BTN2_OFF,
                                 Com=self._start_comment_edit )
        self.bt_cmt_save = cBtn( fr_ach_hdr, text="更 新", font=(MUI,8), **BTN2_OFF,
                                 Com=self._save_player_comment )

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

        self.ach_canvas = cCvs(fr_ach_body, W=376, H=198, HLth=0)
        self.ach_scrbar = cSrb(fr_ach_body, orient="vertical", Com=self.ach_canvas.yview)
        self.ach_list   = cFr(self.ach_canvas)

        self.ach_canvas._config(YsrCmd=self.ach_scrbar.set)

        self.ach_canvas._grid(R=0, C=0)  ;self.ach_canvas.grid_propagate(False)
        self.ach_scrbar._grid(R=0, C=1, Stk="ns") ;self.ach_scrbar.grid_propagate(False)

        self.ach_window = self.ach_canvas.create_window((0,0), window=self.ach_list, anchor="nw")
        #----------┐
        def _ach_on_conf(event=None):
            self.ach_canvas.config(scrollregion=self.ach_canvas.bbox("all"))
            self.ach_canvas.itemconfig(self.ach_window, width=self.ach_canvas.winfo_width())
        #----------┘
        self.ach_list.bind( "<Configure>", _ach_on_conf)
        self.ach_canvas.bind("<Configure>", _ach_on_conf)

        self._update_radio_btn_state( 0, "9M")
        self._update_toggle_btn_state(1, self.grade_state)
        self._update_toggle_btn_state(2, self.trend_state)

        self._build_distribute_ui()

    # ======================================================
    def _update_toggle_btn_state(self, idx:int, filter_dict:dict):

        for k, b in self.btns[idx].items():
            if filter_dict.get(k): b._config(**HL_GREEN)
            else:                  b._config(**BTN2_OFF)

    # --------------------------------------------
    def _update_radio_btn_state(self, idx:int, key:str|tuple):

        for k, b in self.btns[idx].items():
            if k == key: b._config(**HL_YELL)
            else:        b._config(**BTN2_OFF)
        for k, lbl in self.season.items():
            if k == key: lbl._config(**HL_YELL)
            else:        lbl._config(**HDR_OPT)

    # --------------------------------------------
    def _on_switch(self, key:str ,idx:int):

        if idx == 0:
            if key == "adjust": self.adjustment = True
            else:               self.adjustment = False
            self._apply_period(key)
            self._update_radio_btn_state(0, key)
        if idx == 1:
            self.grade_state[key] = not self.grade_state.get(key, False)
            if self.grade_state[key]:
                self.grade_key.extend(key)
            else: self.grade_key = [k for k in self.grade_key if k not in key]
            self._update_toggle_btn_state(idx, self.grade_state)
        if idx == 2:
            self.trend_state[key] = not self.trend_state.get(key, False)
            self._update_toggle_btn_state(idx, self.trend_state)
            self._refresh_trend_graph() ;return
        if idx == 3:   
            self.filter_state[key] = not self.filter_state.get(key, False)
            self._update_toggle_btn_state(idx, self.filter_state)
        if idx == 4:   
            self.period += ADJUST[key]
            if self.period < 0: self.period = 0
            self.adjustment = True
            self._update_radio_btn_state(0,"adjust")
            self._apply_period("adjust")

        self._update_rows()
        self._refresh_bar_graph()
        self._refresh_trend_graph() 
        self._refresh_players_data()
        self._refresh_series_panel()

    # --------------------------------------------
    def _on_series_btn(self, step:int):

        self.year_idx += step
        self._refresh_series_panel(read_only=True)

    # --------------- data 更新 ------------------
    def _update_rows(self):

        opts   = {}
        for key, state in self.filter_state.items():
            if state:
                (opt, param) = self.filter_dict[key]
                opts[opt]    = param

        self.query = Query( self.date_from.isoformat(), self.date_to.isoformat(),
                                     q_results= True,
                                 q_self_others= True,
                                     player_id= self.player_id,
                                         grade= self.grade_key,
                                exclude_rookie= [False,False],
                                        **opts                  )
        self.data_rows = self.query._pack(for_distribute=True)

        self._render_distribute_table()

    # ---------------------------------------------------------------
    def _apply_period(self, key:str|tuple):

        today        = date.today()
        self.date_to = today

        if isinstance(key, tuple):
            self.date_from, self.date_to = self._period_for_calc(key[0], key[1])

        elif key == "ALL":
            row = dal.fetch_one("""
                SELECT MIN(r.date)
                  FROM Races r 
                  JOIN Race_entries e 
                    ON r.race_id = e.race_id
                 WHERE e.player_id=?
                 """,
                (self.player_id,)            )

            dmin           = row[0] if row and row[0] else today
            self.date_from = to_date(dmin)

        elif key == "THIS":
            self.date_from = self._this_term_start(today)

        elif key == "adjust":
            m = f"{(self.period %12):2}"
            self.lb_period.config(text=f" {self.period // 12} 年 {m} ヶ月 ")
            self.date_from = today -relativedelta(months=self.period)

        else: self.date_from = today -relativedelta(months=MONTH[key])

        self.term._config(text=to_range(self.date_from, self.date_to, 2))

    #---------------------- 選手ﾌﾟﾛﾌｨｰﾙ 取得・更新 -------------------
    def _load_player_basic(self, player_id:int):

        # ----------
        def _date_to_career(regip:int):
            path_months   = (regip - 1) * 6
            debut_date    = date(1957, 11, 1) + relativedelta(months=path_months)
            return relativedelta(date.today(), debut_date)
        # ----------
        sql = """
            SELECT player_id, name, regist_period,
                   regions,   age,  birthplace
              FROM Players 
             WHERE player_id=?
              """
        row = dal.fetch_one(sql, (player_id,))
        if not row: return

        pid, name, regip, reg, age, birth = row
        diff                              = _date_to_career(regip)
        career                            = f"{diff.years} 年  {diff.months} ヶ月"
        self.regist_period                = regip
        self.regions                      = reg

        self.basic_vars["name"         ].set(name.split() or "")
        self.basic_vars["player_id"    ].set(str(pid))
        self.basic_vars["regist_period"].set("" if regip is None else f"{str(regip)} 期")
        self.basic_vars["regions"      ].set(f"{reg} 支部" or "")
        self.basic_vars["age"          ].set(f"{age} 歳" if age else "")
        self.basic_vars["birthplace"   ].set(birth.split() if birth else "")
        self.basic_vars["career"       ].set(f"{career}")

    #-------------------- 直近5期適用級 取得・更新 -------------------
    def _refresh_classes(self):

        y_s = self._5seasons()

        for idx, (y, s) in enumerate(y_s):
            key = (y, s)

            row = dal.fetch_one("""
                SELECT class_in, score_ave
                  FROM Season_result
                 WHERE player_id =?
                   AND year      =?
                   AND season    =?
                """ ,
                (self.player_id, y, s))

            if row:
                txt = f"'{y % 100:02d} {'前 期' if s == 1 else '後 期'}"
                self.season[key].configure(text=txt)
                self._class[key].configure(text=row["class_in"], **CLS_COLOR[row["class_in"]])
                self.sc_ave[key].configure(text=f"{float(row["score_ave"])/100:.2f}", **NOR_COL)

    #----------------------- 選手成績ﾃﾞｰﾀ 更新 -----------------------
    def _refresh_players_data(self):

        # --------------
        def _fmt(value):
            if value == 0: return "ー"
            return f"{value:.2f}"
        # --------------
        data = self.query._pack(by_grade=True)

        for c, grade in enumerate(["ALL","SG","G1","G2","G0"], start=1):
            s = data[grade]

            if s["starts"] == 0: cells = ["-"] * len(ROW_KEYS)
            else:                cells = [      s["starts"],        s["series"],
                                           _fmt(s["sc_ave"]),  _fmt(s["st_ave"]),
                                                s["to_pref"],
                                                s["to_final"],      s["victory"],
                                                s["r1"],  s["r2"], s["r3"],
                                                s["r4"],  s["r5"], s["r6"],
                                                s["F_L"],                    ]

            for r, val in enumerate(cells, start=1):
                if (c in [2,3,4]) and (r == 7) and (s["victory"] >= 1):
                    self.cells[(r, c)].config(text=wid_txt(val), fg="blue", bg="white", font=(MUI,10,BD))
                else: self.cells[(r, c)].config(text=wid_txt(val), fg="black", bg="white")

    #------------------------ ｺｰｽ別ｸﾞﾗﾌ描画 --------------------------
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

    #------------------------ 折れ線グラフ描画 -----------------------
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

        show_sr = (self.trend_state["sr_cumltv"] or self.trend_state["sr_single"])
        show_st = (self.trend_state["st_cumltv"] or self.trend_state["st_single"])

        if show_sr:                  # Y軸ﾗﾍﾞﾙ(右)
            for yv in [3.0, 6.0, 10]:
                y = T + YH - int( (yv / 10.0) * YH )
                cv._crtxt(W-R +5, y, text=f"{yv}", Anc="w", font=(GUI,9))
                if yv != 10:
                    cv.create_line(L, y, XW+L, y, fill="#d7d7d7", width=1)
        if show_st:                   # Y軸ﾗﾍﾞﾙ(左)
            for tv in [0.10, 0.15, 0.20]:
                y   = _fixed(tv)
                cv.create_line(L, y, L+XW, y, fill="#d7d7d7", width=1)
                if tv != 0.15:
                    cv._crtxt(13, y, text=f"{tv:.2f}"[1:], font=(GUI,9))

        for i, x in enumerate(xs, 1): # X軸ﾗﾍﾞﾙ
            cv.create_text(x, T+YH+5, text=str(i), anchor="n", font=(GUI,8))
        for i, d in enumerate(data):  # ﾌﾗｲﾝｸﾞ線
            if d["has_F"]:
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

        if self.trend_state["sr_cumltv"]: draw_line(xs, ys_sr_c, SRC_COL, True)
        if self.trend_state["sr_single"]: draw_line(xs, ys_sr_s, SRS_COL)
        if self.trend_state["st_cumltv"]: draw_line(xs, ys_st_c, STC_COL, True)
        if self.trend_state["st_single"]: draw_line(xs, ys_st_s, STS_COL)

    #-------------------------- 節間 成績 ----------------------------
    def _apply_series_year_state(self):

        if self.s_years: self.lbl_year.config(text=f"{self.s_years[self.year_idx]} 年")
        else:            self.lbl_year.config(text="----")

        if self.year_idx < len(self.s_years) -1: self.btn_prev.config(state="normal")
        else:                                    self.btn_prev.config(state="disable")
        if self.year_idx >= 1:                   self.btn_next.config(state="normal")
        else:                                    self.btn_next.config(state="disable")

    #-----------------------  節間成績 更新 --------------------------
    def _refresh_series_panel(self, read_only:bool=False):

        for w in self.body.winfo_children(): w.destroy()

        if not read_only:
            self.s_years     = []
            self.year_idx    = 0
            self.series_rows = self.query._pack(by_series=True, for_index=True)
            if not self.series_rows:
                self.canvas.configure(scrollregion=self.canvas.bbox("all")) ;return

            for year in reversed(self.series_rows.keys()): self.s_years.append(year)

            active_year = self.s_years[0]

        else: active_year = self.s_years[self.year_idx]

        self._apply_series_year_state()

        for year in self.series_rows.keys():
            if year == active_year:
                row = self.series_rows[year]

        for r, seri in enumerate(reversed(row.values())):
            d_min, d_max, vid, title, grade, _, slots = seri.values()

            fr_grid = cFr(self.body, W=352, H= 172, **TITLE_B, Bd=(1,GR))
            fr_term = cFr(fr_grid,   W=350, H=  20, **TITLE_B, px=1)
            fr_grde = cFr(fr_grid,   W= 45, H=  20,            px=1)
            fr_titl = cFr(fr_grid,   W=300, H=  20, **TITLE_B)
            fr_cell = cFr(fr_grid,   W=350, H= 120)

            fr_grid._grid(R=r, C=0,          py=3    )
            fr_term._grid(R=0, C=0, Cspan=2, py=1    )
            fr_grde._grid(R=1, C=0,          py=3    )
            fr_titl._grid(R=1, C=1,          py=(0,7))
            fr_cell._grid(R=2, C=0, Cspan=2          )

            fr_grde.Cconf(0, Min= 45) ;fr_grde.Rconf(0, Min=20)
            fr_term.Cconf(0, Min=300) ;fr_term.Rconf(0, Min=20)
            fr_term.Cconf(1, Min= 45)
            fr_titl.Cconf(0, Min=300) ;fr_titl.Rconf(0, Min=20)

            term = to_range(d_min, d_max, 1)

            cLbl(fr_term, text=term, **TITLE_BF, font=(MUI,8), Anc="w")._grid(R=0, C=0, px=2)
            cLbl( fr_term, text=wid_txt(VENUES[vid]), font=(MUI,8), **HDR_BF, Bd=(1,RD), px=3
                 )._grid(R=0, C=1)
            cLbl(fr_grde, **GOPT[grade], Bd=(2,RA))._grid(R=0, C=0)
            cLbl(fr_titl, text=title, Anc="w", **GTITLE[grade])._grid(R=0, C=0, px=8, py=(3,0))

            for col, item in enumerate(slots):
                d     = item['date'].strip()
                r_no  = f"{item['r_no']:2}R" if item['r_no'] else ""
                frn   = item["frn"]
                cour  = item["cour"]
                s_adj = float(abs(item['s_adj'])) if item['s_adj'] else None
                slit  = f"{s_adj:.2f}"[1:] if s_adj else ""
                rnk   = convert_rank(item["finish"], item["final"], item["prefnl"])
                opt0  = dict(fg="blue", font=(GUI,8,BD)) if item["final"] or item["prefnl"] else(
                        dict(fg="black", font=(GUI,8)) )
                fg2   = "red" if item["finish"] == "F" else "black"
                bg    = YELL1 if cour == self.course else "white"
                fr_cell.Cconf(col, Min=25)

                for r in range(4):
                    fr_cell.Rconf(r, Min=30)

                    py  = (0,2) if item["final"] and r == 3 else 0
                    opt = { 0:dict(text=r_no, **opt0,                            Bd=(1,GR)),
                            1:dict(text=cour, **FRM_COLOR[frn], font=(GUI,9,BD), Bd=(2,RD)),
                            2:dict(text=slit, fg=fg2, bg=WHITE, font=(MUI,8   ), Bd=(1,GR)),
                            3:dict(**rnk,             bg=bg,                     Bd=(1,GR)), }

                    lbl = cLbl(fr_cell, **opt[r]) ;lbl._grid(R=r, C=col, py=py)
                    if r == 0 and item["finish"]:
                        lbl.bind("<Button-1>", lambda e, d=d, v=vid, r=item['r_no']:brouse_replay(d,v,r))
                        lbl._config(Csr="hand2")
                    if r == 3 and item["finish"]:
                        lbl.bind("<Button-1>", lambda e, d=d, v=vid, r=item['r_no']:
                                               self.parent.parent.open_race_window(d,v,90,False,race_no=r) )
                        lbl._config(Csr="hand2")

        self.canvas.configure(scrollregion= self.canvas.bbox("all"))

    # --------------- 実績 / コメント 切替・更新 ----------------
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
        self.txt_comment.focus_set()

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

        self.txt_comment = cTxt( self.ach_list, W=44, H=9, wrap=tk.WORD, font=(MUI,9),
                                 bg=bg, fg=BLACK1, Rel=relief, bd=bd)
        self.txt_comment.insert("1.0", text)
        self.txt_comment.configure(state=state)
        self.txt_comment.place(x=0, y=0, width=376, height=198)

        if self.cmt_editing:
            self.txt_comment.focus_set()

        self.ach_canvas.configure(scrollregion=self.ach_canvas.bbox("all"))

    # --------------- 優勝実績 (G2以上) / コメント更新 ---------------
    def _refresh_achievement_panel(self):

        for w in self.ach_list.winfo_children(): w.destroy()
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
            fr_row = cFr(self.ach_list, W=381, H=24, bg=bg)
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

        self.ach_canvas.configure(scrollregion=self.ach_canvas.bbox("all"))

    #------------------------- 分布図 描画 ---------------------------
    def _build_distribute_ui(self):

        for w in self.distr.winfo_children(): w.destroy()

        fr_left  = cFr(self.distr, W=430, H=205)
        fr_right = cFr(self.distr, W=330, H=205)

        fr_left._grid( R=0, C=0, py=(15,0))
        fr_right._grid(R=0, C=1, py=(15,0))

        for r in range(7):
            fr_left.Rconf(r, minsize=27)
            fr_right.Rconf(r, minsize=27)
            for c in range(7):
                fr_left.Cconf(c, minsize=60)
                if c <= 5:
                    fr_right.Cconf(c, minsize=55)

        self.dist_refs = {   "fr_left": fr_left, "fr_right": fr_right,
                            "rank_btn": {}, "cells": {}, "move_cells": {},
                          "course_btn": {},
                           "move_cols": [ ("逃げ",       "逃げ"),
                                          ("差し",       "差し"),
                                          ("まくり差し", "まくり差し"),
                                          ("まくり",     "まくり"),
                                          ("抜き",       "抜き"),
                                          ("恵まれ",     "恵まれ"),    ],  }

        self.lb_totl = cLbl(fr_left, text="", font=(MUI,8,BD), bg="#4A6A9A", fg="white", Bd=(1,RA))
        self.lb_totl._grid(R=0, C=0, px=1, py=1)
        self.lb_totl.bind("<Button-1>",lambda e:self._change_disp())

        for rnk in range(1, 7):
            rbtn = cBtn( fr_left, text=f"{rnk} 着", font=(MUI,8), **HDR_OPT,
                             Com=lambda r=rnk: self._toggle_subject_rank(r) )
            rbtn._grid(R=0, C=rnk, py=(0,1))
            self.dist_refs["rank_btn"][rnk] = rbtn

        for c in range(1, 7):
            cbtn = cBtn( fr_left, text=f"{c}コース", font=(MUI,8,BD), **HDR_OPT,
                              Com=lambda c=c:self._toggle_subject_course(c) )
            cbtn._grid(R=c, C=0, px=1)
            self.dist_refs["course_btn"][c] = cbtn

            for rnk in range(1, 7):
                cell = cLbl(fr_left, text="", Bd=(1,RD))
                cell._grid(R=c, C=rnk)
                self.dist_refs["cells"][(c, rnk)] = cell

        for j, (label, keys) in enumerate(self.dist_refs["move_cols"]):
            cLbl(fr_right, text=label, py=1, font=(MUI,8,BD), **HDR_OPT
                 )._grid(R=0, C=j, py=(0,1))

        for r in range(1, 7):
            for c, (label, keys) in enumerate(self.dist_refs["move_cols"]):
                bg ="#e9e6e6" if r >=2 and c == 0 else "white"
                cell = cLbl(fr_right, text="", py=1, Bd=(1,RD), bg=bg)
                cell._grid(R=r, C=c)
                self.dist_refs["move_cells"][(r,label)] = cell

        self._refresh_course_btn()
        self._render_distribute_table()

    #-----------------------------------------------------------------
    def _render_distribute_table(self):

        if not getattr(self, "dist_refs", None): return
        if not getattr(self, "data_rows", None): return

        subj_c  = self.course
        subj_r  = self.rank
        own_cnt = self.data_rows["own_cnt"]
        oth_cnt = self.data_rows["oth_cnt"]
        oth_by  = self.data_rows["oth_by_r"]
        mv_all  = self.data_rows["win_move"]
        starts  = self.data_rows["starts"]

        total = own_cnt[subj_c][subj_r] if subj_r else starts[subj_c]
        self.lb_totl.config(text=f"{total}")

        for c in range(1, 7):
            vt = 0
            for rk in range(1, 7):
                cell = self.dist_refs["cells"][(c, rk)]

                if rk <= 3: bg="white"
                else:       bg="#e9e6e6"

                if subj_c == 0:
                    v  = own_cnt[c][rk]
                elif subj_c == c and (subj_r == 0 or subj_r == rk):
                    bg = "#cce8ff"
                    v  = own_cnt[subj_c][rk]
                elif subj_r == 0:
                    v = oth_cnt[subj_c][c][rk]
                else:
                    v = oth_by[subj_c][subj_r][c][rk]

                if self.disp == 1:
                    if rk == 1: f=(MUI,8,BD)
                    else:       f=(MUI,8)
                else:
                    if rk == 1: f=(MUI,8,BD)
                    else:       f=(MUI,8)

                vt += v
                if v: text = f"{v}" if self.disp else f"{(vt / total *100):.1f}"
                else: text = ""
                cell.config(text=text, bg=bg, font=f)

        for cou in range(1, 7):
            if subj_r in range(1,7):
                win_move = self.data_rows["subj_wm"][subj_c][subj_r] or None
            else:
                if subj_c == 0:
                    win_move = mv_all.get(cou, None)
                else:
                    win_move = mv_all.get(subj_c, None)
            if win_move is None:
                win_move = {c:{} for c in range(1, 7)}
            wmv = win_move.get(cou, {})

            for col, (label, key) in enumerate(self.dist_refs["move_cols"]):
                if cou >= 2 and col == 0: continue
                lb_wm = self.dist_refs["move_cells"][(cou, label)]
                cnt   = wmv.get(key, 0)

                if cou == subj_c: bg="#cce8ff"
                elif col >= 4:    bg="#e9e6e6"
                else:             bg="white"
                lb_wm.config(text=cnt if cnt else "", font=(MUI,9), bg=bg)

    #-----------------------------------
    def _change_disp(self):

        if self.disp == 1:
            self.disp = 0
            self.lb_totl._config(Bd=(1,GR))
        else:
            self.disp = 1
            self.lb_totl._config(Bd=(1,RA))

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

        for c, b in self.dist_refs["course_btn"].items():
            if self.course == c: b._config(**HL_GREEN)
            else:                b._config(**HDR_OPT)
    #-----------------------------------
    def _toggle_subject_rank(self, rk:int):

        if self.rank == rk:
            self.rank = 0
        else:
            if self.course != 0:
                self.rank = rk
            else: return

        for rk, b in self.dist_refs["rank_btn"].items():
            if self.rank == rk: b._config(**HL_GREEN)
            else:               b._config(**HDR_OPT)

        self._render_distribute_table()
    #-----------------------------------
    @staticmethod
    def _this_term_start(today:date) -> date:

        if 5 <= today.month <= 10: return date(today.year,  5, 1)
        if      today.month >= 11: return date(today.year, 11, 1)

        return date(today.year-1, 11, 1)
    #-----------------------------------
    @staticmethod
    def _add_months(d:date, n:int) -> date:

        y    = d.year + (d.month-1 + n)//12
        m    =          (d.month-1 + n) %12 +1
        last = (date(y + (m==12), (m%12) +1, 1) - timedelta(days=1)).day

        return date(y, m, min(d.day, last))
    #-----------------------------------
    @staticmethod
    def _period_for_calc(year:str, season:int):

        if season == 1: d_frm = f"{year -1}-05-01" ; d_to = f"{year -1}-10-31"
        if season == 2: d_frm = f"{year -1}-11-01" ; d_to = f"{year   }-04-30"

        return date.fromisoformat(d_frm), date.fromisoformat(d_to)
    # ----------------------------------
    @staticmethod
    def _5seasons():

        year  = date.today().year
        month = date.today().month
        y = year if       month <= 10  else year+1
        s = 2    if (5 <= month <= 10) else 1

        if s == 1: y_s = [(y, 1),(y-1, 2),(y-1, 1),(y-2, 2),(y-2, 1)]
        else:      y_s = [(y, 2),(y,   1),(y-1, 2),(y-1, 1),(y-2, 2)]

        return y_s
    # ----------------------------------
    def _same_period(self):

        PlayerClassificationWindow(self, regist_period=self.regist_period)
    # ----------------------------------
    def _same_region(self):

        PlayerClassificationWindow(self, region=self.regions)

    # 外部から選手切替--------------------------------------
    def set_player(self, player_id:int, venue_id:int=None):

        self.player_id = player_id
        self.venue_id  = venue_id
