# -*- coding: utf-8 -*-
# C:\boatrace\UI\Window\race_select.py

import tkinter  as tk
import datetime as dt
import Dal      as dal
import subprocess, sys

from tkinter  import messagebox
from typing   import Dict, Optional
from datetime import datetime as dt, date, timedelta, timezone

from Helpers.Custum_func      import cFr, cLbl, cBtn, cEnt
from Helpers.build_series_idx import build_day_lbl
from Widgets.widgets          import framing_held_type_icon  

#===============================================================================

VENUES = [ "桐生", "戸田", "江戸川","平和島","多摩川","浜名湖","蒲郡","常滑", "津",
           "三国","びわこ","住之江","尼崎",  "鳴門",  "丸亀",  "児島","宮島", "徳山",
           "下関","若松",  "芦屋",  "福岡",  "唐津",  "大村",                         ]

GRADE_IDX     = { 0:"一般戦", 1:"G3", 2:"G2", 3:"G1", 4:"PG1", 5:"SG" }
HELD_TYPE_IDX = { 0:"通常", 1:"ﾓｰﾆﾝｸﾞ" ,2:"ｻﾏｰﾀｲﾑ", 3:"ﾅｲﾀｰ", 4:"ﾐｯﾄﾞﾅｲﾄ" }

GUI, MUI               = "Yu Gothic UI", "Meiryo UI"
GR, SD, RD, RA, SK, BD = "groove", "solid", "ridge", "raised", "sunken", "bold"
ALL, CT                = "nsew", "center"

GRADE_OPT = [ {"font":(MUI,10,BD), "bg":"white",   "fg":"black"  },
              {"font":(MUI,10,BD), "bg":"white",   "fg":"black"  },
              {"font":(MUI,10,BD), "bg":"#d2ffd1", "fg":"#ff3939"},
              {"font":(MUI,10,BD), "bg":"#0000ff", "fg":"white"  },
              {"font":(MUI,10,BD), "bg":"#0000ff", "fg":"white"  },
              {"font":(MUI,10,BD), "bg":"#ff3939", "fg":"white"  }  ]

MAIN_BG  = "#F0F4FA"
HDR_BG   = "#2B4A7A"
BTN_BG   = "#4A6A9A"
WHITE    = "#FFFFFF"
YELLOW1  = "#FFD700"
YELLOW2  = "#F1EE62"
GRAY1    = "#ECECEC"
GRAY2    = "#CFCFCF"
BLACK1   = "#000000"
BLACK2   = "#222222"
BLUE     = "#0000FF"
LIT_RED  = "#FF6D6D"

HDR_B    = dict(bg=HDR_BG)
HDR_BF   = dict(bg=HDR_BG,  fg=WHITE)
BTN_BF   = dict(bg=BTN_BG,  fg=WHITE)
BTN_OFF  = dict(bg=BTN_BG,  fg=WHITE,  Bd=(1,RA))
GRAY_OFF = dict(bg=GRAY1,   fg=BLACK1, Bd=(1,RA))
YELL1_ON = dict(bg=YELLOW1, fg=BLACK2, Bd=(1,GR))
YELL2_ON = dict(bg=YELLOW2, fg=BLACK2, Bd=(1,SK))

#===============================================================================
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
def days_pass(d:str, range:int):

    d = to_date(d)

    return to_str(d +timedelta(days=range))

# ======================== レース選択画面 ============================
class RaceSelectScreen(tk.Frame):

    def __init__(self, parent, app):
        super().__init__(parent)

        self.app        = app
        self.date       = today_iso()
        self.range_var  = tk.StringVar(value="270")
        self.sub_window = False
        self.cells:dict[int, dict[str,tk.Widget]] = {}

        fr_root = cFr(self,         W=830, H=630, px=21) ;fr_root._grid(R=0, C=0, py=(0,28))

        fr_hedr      = cFr(fr_root, W=788, H= 50)                 ;fr_hedr._grid(R=0, C=0)
        fr_ctrl      = cFr(fr_root, W=788, H= 50)                 ;fr_ctrl._grid(R=1, C=0)
        self.fr_grid = cFr(fr_root, W=788, H=522, Bd=(1,SD)) ;self.fr_grid._grid(R=2, C=0)

        fr_hedr.Cconf(0, Min=130) ;fr_hedr.Rconf(0, Min=50)
        fr_hedr.Cconf(1, Min=448)
        fr_hedr.Cconf(2, Min= 85)
        fr_hedr.Cconf(3, Min= 75)
        fr_hedr.Cconf(4, Min= 50)
        fr_ctrl.Cconf(0, Min=240) ;fr_ctrl.Rconf(0, Min=50)
        fr_ctrl.Cconf(1, Min=240)
        fr_ctrl.Cconf(2, Min=188)
        fr_ctrl.Cconf(3, Min=120)

        cBtn( fr_hedr, W=9, text="メイン 画面", font=(MUI,9), bg="white",
               Com=lambda:self.app.show_screen("Main") )._grid(  R=0, C=0, Stk="w")
        cLbl(fr_hedr, text="Race Window 表示レース  選 択", font=(GUI,11,BD))._grid(R=0, C=1)
        cLbl(fr_hedr, text="データ算出期間", font=(MUI,10))._grid(R=0, C=2, Stk="w")
        self.ent_range = cEnt(fr_hedr, W=8, Txtv=self.range_var, font=(MUI,10), Jst="right")
        self.ent_range._grid(                                     R=0, C=3, Stk="we")
        cLbl(fr_hedr, W= 3, text="日",       font=(MUI,10))._grid(R=0, C=4, Stk="w")

        txt = f"{to_date(self.date).month} 月 {to_date(self.date).day} 日    開催一覧"

        self.bt_prev = cBtn(fr_ctrl, W=5, text="＜", font=(MUI,8,BD), Bd=(1,RA), **BTN_BF)
        self.lb_date = cLbl(fr_ctrl,      text=txt,  font=(MUI,10), bg=MAIN_BG)
        self.bt_next = cBtn(fr_ctrl, W=5, text="＞", font=(MUI,8,BD), Bd=(1,RA), **BTN_BF)                                                    
        self.bt_sub  = cBtn(fr_ctrl, W=8, text="SUB OFF", font=(MUI,9), bg="white", Rel=RA)

        self.bt_prev._config(Com=lambda:self._shift_date(-1)) 
        self.bt_next._config(Com=lambda:self._shift_date( 1))
        self.bt_sub._config( Com=lambda:self._odds_on()     )

        self.bt_prev._grid(R=0, C=0, Stk="e")
        self.lb_date._grid(R=0, C=1)
        self.bt_next._grid(R=0, C=2, Stk="w")
        self.bt_sub._grid( R=0, C=3, Stk="e")

        for r in range(4):
            self.fr_grid.Rconf(r, Min=130)
        for c in range(6):
            self.fr_grid.Cconf(c, Min=131)

        self._render_for_date()

    # --------------------------------------------
    def _render_for_date(self):

        txt = f"{to_date(self.date).month} 月 {to_date(self.date).day} 日    開催一覧"
        self.lb_date.config(text=txt)
        dayinfo = self._load_day_info(self.date)
 
        for vid, vname in enumerate(VENUES, start=1):
            info = dayinfo.get(vid, None)
            self._render_cell((vid-1)//6, (vid-1)%6, vid, vname, info)

    # --------------------------------------------
    def _render_cell(self, row:int, col:int, v_id:int, v_name:str, info:dict|None):

        widg = self.cells.get(v_id)

        if widg is None:                   #786  520
            fr_cell = cFr(self.fr_grid, W=131, H=130, Bd=(1,GR), bg=MAIN_BG)
            fr_cell._grid(R=row, C=col)

            fr_cell.Rconf(0, Min=25) ;fr_cell.Cconf(0, Min=83)
            fr_cell.Rconf(1, Min=21) ;fr_cell.Cconf(1, Min=48)
            fr_cell.Rconf(2, Min=48)
            fr_cell.Rconf(3, Min=30)

            lb_hedr = cLbl(fr_cell, text=v_name, font=(GUI,9,BD), Bd=(1,RA), **HDR_BF)
            lb_topL = cLbl(fr_cell, text="",Anc="e")
            lb_topR = cLbl(fr_cell, text="")
            lb_cntr = cLbl(fr_cell, text="",     font=(MUI,8), Wrap=125)
            lb_btmL = cLbl(fr_cell, text="",     font=(MUI,9,BD))
            lb_btmR = cLbl(fr_cell, text="",     font=(MUI,9,BD))

            lb_hedr._grid(R=0, C=0, Cspan=2)
            lb_topL._grid(R=1, C=0, Stk="we", py=(3.0), px=(7,0))
            lb_topR._grid(R=1, C=1, Stk="we", py=(3.0), px=(0,7))
            lb_cntr._grid(R=2, C=0, Cspan=2)
            lb_btmL._grid(R=3, C=0,           py=(0,3))
            lb_btmR._grid(R=3, C=1,           py=(0,3))

            widg = self.cells[v_id] = {  "frm":fr_cell, "hedr":lb_hedr, "cntr":lb_cntr,
                                        "topL":lb_topL, "topR":lb_topR,
                                        "btmL":lb_btmL, "btmR":lb_btmR,                 }

        if info is None:
            widg["frm" ]._config(bg=MAIN_BG)
            widg["topL"]._config(text="", bg=MAIN_BG, fg="black")
            widg["topR"]._config(text="", bg=MAIN_BG, fg="black")
            widg["cntr"]._config(text="", bg=MAIN_BG, fg="black")
            widg["btmL"]._config(text="", bg=MAIN_BG, fg="black")
            widg["btmR"]._config(text="", bg=MAIN_BG, fg="black")

            framing_held_type_icon(self, widg["topR"], 0)

            self._apply_click_binding(widg, v_id, None, enabled=False)

        else:
            grade   = GRADE_IDX[info["grade"] or 0]
            day_lbl = self._calc_day_label(self.date, v_id)
            g_opt   = GRADE_OPT[info["grade"] or 0]
            h_type  = info["held_type"]
            title   = info["title"]

            if info["status"] == "cancelled":
                nr_opt = dict(text="中止", fg="red")
            else:
                nr_opt = ( dict(text=f"{info['next_race']}R", fg="blue") if info["next_race"]
                           else dict(text="終了", fg="red") )

            widg["frm" ]._config(                 bg="white")
            widg["topL"]._config(text=f"{grade:3}", **g_opt)
            widg["topR"]._config(text=f"",        **g_opt)
            widg["cntr"]._config(text=f"{title}", bg="white")
            widg["btmL"]._config(text=day_lbl,    bg="white")
            widg["btmR"]._config(**nr_opt,        bg="white")

            framing_held_type_icon(self, widg["topR"], h_type)   

            self._apply_click_binding(widg, v_id, info["grade"], enabled=True)

    # --------------------------------------------
    def _apply_click_binding(self, cell:dict, v_id:int, grade:int, enabled:bool):

        if enabled:
            for w in cell.values():
                w.config(cursor="hand2")
                w.bind("<Button-1>", lambda e:self._open_race_window(v_id, grade) )
        else:
            for w in cell.values():
                w.config(cursor="")
                w.unbind("<Button-1>")

    # ---------- public hooks ----------
    def on_show(self):

        self._render_for_date()

    # ----------------------------------
    def _shift_date(self, diff_days:int):

        self.date = days_pass(self.date, diff_days)
        self._render_for_date()

    #---------------------------------------------
    def _odds_on(self):

        if self.sub_window:
            self.bt_sub._config(text="SUB OFF", **GRAY_OFF)
        else:
            self.bt_sub._config(text="SUB  ON", **YELL2_ON)

        self.sub_window = not self.sub_window

    # --------------------------------------------
    def _open_race_window(self, venue_id:int, grade:int):

        try:
            range_d = int(self.range_var.get().strip())
        except Exception:
            range_d = 270

        self.app.open_race_window(self.date, venue_id, range_d, self.sub_window, 1, grade)

    # ----------------- DB access -----------------
    def _load_day_info(self, d_iso:str):

        rows = dal.fetch_all("""
                   SELECT p.venue_id,
                          p.grade        AS grade,
                          p.held_type    AS held_type,
                          p.series_title AS title,
                          MIN( CASE WHEN p.deadline_vote > datetime('now', 'localtime')
                                    THEN p.race_no ELSE NULL END ) AS next_race,
                          r.status

                     FROM Race_programs p
                LEFT JOIN         Races r ON r.race_id = p.entry_id
                    WHERE p.date = ?
                 GROUP BY p.venue_id
                   """,
                   (d_iso,) )

        return {row["venue_id"]:dict(row) for row in rows} if rows else {}

    # --------------------------------------------
    def _calc_day_label(self, d_iso:str, venue_id:int):

        labels, _ = build_day_lbl(d_iso, venue_id)

        for items in labels:
            if items["date"] == d_iso:
                if items["final_day"]:   return "最終日"
                if items["day_no"] == 1: return "初日"
                else:                    return f"{items["day_no"]} 日目"

        return "ー"

    # --------------------------------------------
