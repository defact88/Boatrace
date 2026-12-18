# -*- coding: utf-8 -*-
# C:\boatrace\UI\Widgets\center_widgets.py

from typing              import Union, Dict, List, Optional, Tuple, Any
from Helpers.Custum_func import cFr, cLbl, cBtn, cCvs
from tkinter             import ttk
import tkinter as tk

GUI, MUI, HNH, CBR     = "Yu Gothic UI", "Meiryo UI", "Helvetica Neue Heavy", "Cambria"
GR, SD, RD, RA, SK, BD = "groove", "solid", "ridge", "raised", "sunken", "bold"
ALL, CT                = "nsew", "center"

MOVE_COLS = [ ("", ""),        (" 差 し ","差し"), 
              ("捲り差し","まくり差し"), ("まくり","まくり"), ("抜き","抜き") ]

BLANK_C  = "#E9E6E6"
CNT_CEL  = "#E0E1F4"
YEL2     = "#b3e5a0"
HL_YEL   = "#fff7ca" #"#CCE8FF"
BLUE2    = "#0D7DDA"
WHITE    = "#FFFFFF"
BLACK    = "#000000"
HDR_BG   = "#2B4A7A"
BTN_BG   = "#4A6A9A"

HDR_B    = dict(bg=HDR_BG)
HDR_BF   = dict(bg=HDR_BG, fg=WHITE)
BTN_BF   = dict(bg=BTN_BG, fg=WHITE)
HDR_OFF  = dict(bg=HDR_BG, fg=WHITE, Bd=(1,RA))
BTN_OFF  = dict(bg=BTN_BG, fg=WHITE, Bd=(1,RA))
BLUE1_ON = dict(bg=HL_YEL, fg=BLACK, Bd=(1,SK))
BLUE2_ON = dict(bg=BLUE2,  fg=WHITE, Bd=(1,SK))
YEL_ON   = dict(bg=YEL2,   fg="black", Bd=(1,SK))
#===============================================================================
class WidgetDistribute:
    def __init__(self, lane:int, overall:dict):
 
        self.rows      = {}
        self.subj_r    = 0
        self.subj_c    = lane
        self.overall   = overall
        self.disp      = 0
        self.dist_refs = {"rank_btn":{}, "course_btn":{}, "cells":{}, "labels":{}, "move_cells":{}}

    #-------------------------------------------------------
    def _build_ui(self, fr:tk.Frame):

        for child in fr.winfo_children(): child.destroy()

        for r in range(8):
            if r == 0: fr.Rconf(r, W=1, minsize=23)
            else:      fr.Rconf(r, W=1, minsize=24)
        for c in range(9):
            if   c == 0:      fr.Cconf(c, W=1, minsize=40)
            if   1 <= c <= 3: fr.Cconf(c, W=1, minsize=57)
            elif c == 4:      fr.Cconf(c, W=1, minsize=2)
            elif c == 8:      fr.Cconf(c, W=1, minsize=40)
            else:             fr.Cconf(c, W=1, minsize=43)

        self.totl = cLbl(fr, font=(GUI,9,BD), bg="#8c9fbc", fg="black", Bd=(1,RD), Csr="hand2")
        self.totl._grid(R=0, C=0)
        self.totl.bind("<Button-1>", lambda e:self._change_disp())

        for rnk in range(1, 4):
            rbtn = cLbl(fr, text=f"{rnk} 着", font=(GUI,8), **HDR_OFF, Csr="hand2")
            rbtn.bind("<Button-1>",lambda e, r=rnk:self._toggle_subject_rank(r))
            rbtn._grid(R=0, C=rnk)
            self.dist_refs["rank_btn"][rnk] = rbtn

        for cou in range(1, 7):
            cbtn = cBtn(fr, text=f"{cou} コース", font=(MUI,7,BD), **HDR_OFF, Csr="hand2",
                                  Com=lambda c=cou:self._toggle_subject_course(c) )
            cbtn._grid(R=cou, C=0)
            self.dist_refs["course_btn"][cou] = cbtn

            for rnk in range(1, 4):
                cell = cLbl(fr, Bd=(1,RA)) ;cell._grid(R=cou, C=rnk)
                lb   = cLbl(fr, text="%", font=(GUI,6)) ;lb.place(x=rnk*57 +22, y=cou*24 +4)
                self.dist_refs["cells"][(cou, rnk)] = cell
                self.dist_refs["labels"][(cou, rnk)] = lb

        for col, (label, _) in enumerate(MOVE_COLS):
            cLbl(fr, text=label, font=(GUI,8), Bd=(1,RA), **HDR_BF)._grid(R=0, C=col+4)

        for row in range(1, 7):
            for col, (label, _) in enumerate(MOVE_COLS):
                cell = cLbl(fr, W=4, text="")
                cell._grid(R=row, C=col+4)
                self.dist_refs["move_cells"][(row, label)] = cell

        self._refresh_buttons()

    #-------------------------------------------------------
    def _render_table(self, rows:dict):

        if not self.dist_refs: return

        self.rows = rows
        own_cnt   = self.rows["own_cnt"]
        oth_cnt   = self.rows["oth_cnt"]
        oth_by    = self.rows["oth_by_r"]
        mv_all    = self.rows["win_move"]
        starts    = self.rows["starts"]

        total = own_cnt[self.subj_c][self.subj_r] if self.subj_r else starts[self.subj_c]
        fg    = "yellow" if total < 10 else "black"
        self.totl.config(text=f"/ {total}", fg=fg)

        for c in range(1, 7):
            vt = 0
            for rk in range(1, 4):
                overall = self.overall[c]["rate"][rk]
                opt     = dict(bg="white", fg="black", font=(MUI,8), Bd=(1,RD))

                if self.subj_c == c and (self.subj_r == 0 or self.subj_r == rk):
                    v = own_cnt[self.subj_c][rk]
                    opt = dict(bg=HL_YEL, Bd=(1,GR))
                    if v != 0:
                        if   (v / total) > overall*1.25 and v >= 3:
                            opt |= dict(fg="blue", font=(MUI,8,BD))
                        elif (v / total) < overall*0.5  and v >= 3:
                            opt |= dict(fg="red", font=(MUI,8))
                        else:
                            opt |= dict(fg="#000000", font=(MUI,8))
                    elif total >= 10:
                        opt |= dict(fg="red", font=(MUI,8))
                    else:
                        opt |= dict(fg="#333333", font=(MUI,8))

                elif self.subj_r == 0:
                    v = oth_cnt[self.subj_c][c][rk]
                    if total >= 10 and not (c == 1 and rk in (2,3)):
                        if v == 0:
                            v = "-"
                            opt = dict(bg="#dedede", fg="red", font=(MUI,8,BD), Bd=(1,SK))
                        elif (v / total) < overall*0.4:
                            opt = dict(bg="#dedede", fg="red", font=(MUI,8), Bd=(1,RD))
                        elif (v / total) > overall*1.40 and v >= 3:
                            opt = dict(bg="#e1ebff", fg="blue", font=(MUI,8,BD), Bd=(1,RD))
                        else:
                            opt = dict(bg="white", fg="#222222", font=(MUI,8), Bd=(1,RD))  
                    elif v == 0:
                        opt = dict(bg="white", fg="#222222", font=(MUI,7), Bd=(1,RD)) 
                    else:
                        opt = dict(bg="white", fg="#222222", font=(MUI,8), Bd=(1,RD))              
                else:
                    v = oth_by[self.subj_c][self.subj_r][c][rk]
                    if v:
                        opt = dict(bg="white", fg="#222222", font=(MUI,8), Bd=(1,RD))
                    else:
                        opt = dict(bg="#dedede", font=(MUI,8), Bd=(1,SK))
                if v:
                    txt = f"{v}" if self.disp == 1 or isinstance(v,str) else f"{int(v / total *100):3} "
                else:
                    txt = ""
                self.dist_refs["cells"][(c,rk)]._config(text=txt, **opt)
                del opt["font"] ;del opt["Bd"]
                self.dist_refs["labels"][(c,rk)]._config(text="" if v in (0,"-") or self.disp == 1 else "%", **opt)

        if self.subj_r:
            win_move = self.rows["subj_wm"][self.subj_c][self.subj_r] or None
        else:
            win_move = mv_all.get(self.subj_c, None)
        if win_move is None: win_move = {c:{} for c in range(1, 7)}

        for row in range(1, 7):
            wmvs = win_move.get(row, {})
            for col, (label, key) in enumerate(MOVE_COLS):
                cnt   = wmvs.get(key, 0) or ""
                lb_wm = self.dist_refs["move_cells"][(row, label)]
                opt   = dict(text=cnt, bg="white", fg="black", font=(MUI,8), Bd=(1,RD), HLth=0, HLbg=None)
                if col == 0:
                    opt = dict( bg=HL_YEL   if row == self.subj_c else BLANK_C ,
                                Bd=(1,GR)   if row == self.subj_c else (1,SD), 
                                HLbg=HL_YEL if row == self.subj_c and row != 1 else "#888888",
                                HLth=0      if row == self.subj_c and row != 1 else 1       )
                elif row == 1 and 1 <= col <= 3:
                    opt = dict(text=cnt, bg="#CCCCCC", fg="black", Bd=(1,SK), font=(MUI,8), HLth=0, HLbg=None)
                elif col == 4 and row != self.subj_c:
                    opt = dict(text=cnt, bg=BLANK_C, fg="black", Bd=(1,RD), font=(MUI,8), HLth=0, HLbg=None)
                else:
                    if self.subj_c == row and (self.subj_r == 0 or (self.subj_r == 1 and cnt)):
                        opt = dict(text=cnt, font=(MUI,8,BD), bg=HL_YEL, Bd=(1,GR), HLth=0, HLbg=None)
                    elif total >= 20 and not cnt:
                        if (self.subj_c == 1 and row == 3 and col == 3):
                            opt = dict(text = "CUT", bg="#999999", fg="yellow", font=(MUI,7,BD), Bd=(1,RD), HLth=1, HLbg="#555555")
                        if (self.subj_c == 2 and row == 3 and col == 2):
                            opt = dict(text = "CUT", bg="#999999", fg="yellow", font=(MUI,7,BD), Bd=(1,RD), HLth=1, HLbg="#555555")
                        if (self.subj_c == 3 and row == 4 and col == 3):
                            opt = dict(text = "BLOCK", bg="#999999", fg="yellow", font=(MUI,7,BD), Bd=(1,RD), HLth=1, HLbg="#555555")

                lb_wm._config(**opt)

    #-------------------------------------------------------
    def _change_disp(self):

        self.disp = 1 - self.disp
        self.totl.config(relief=RD if self.disp else GR)
        self._render_table(self.rows)

    #-----------------------------------
    def _toggle_subject_course(self, c:int):

        self.subj_c = c
        self._refresh_buttons()
        self._render_table(self.rows)

    #-----------------------------------
    def _toggle_subject_rank(self, rk:int):

        self.subj_r = 0 if self.subj_r == rk else rk
        self._refresh_buttons()
        self._render_table(self.rows)

    #-----------------------------------
    def _refresh_buttons(self):

        for c, b in self.dist_refs["course_btn"].items():
            b._config(**BLUE2_ON if self.subj_c == c  else HDR_OFF)
        for rk, b in self.dist_refs["rank_btn"].items():
            b._config(**BLUE2_ON if self.subj_r == rk else HDR_OFF)

    #-----------------------------------
    def reset_state(self, lane):

        self.subj_r = 0
        self.subj_c = lane
        self.disp   = 0

    #-----------------------------------
    def _select_disp(self, select):
        self.disp = select
        self.totl.config(relief=RD if self.disp else GR)
        self._render_table(self.rows)

#===============================================================================
def framing_center_widgets(self, wdgt_no:int, fr:tk.Frame, lane:int, rows:dict, oa:dict):

    if wdgt_no == 1:
        if lane not in self.lane_managers:
            for w in fr.winfo_children(): w.destroy()
            manager = WidgetDistribute(lane, oa)
            manager._build_ui(fr)
            manager._render_table(rows)
            self.lane_managers[lane] = manager
            if lane == 6:
                for w in self.bt_ctw.winfo_children(): w.destroy()
                self.bt_disp = cBtn(self.bt_ctw, text="RATE", font=(MUI,8,BD), **BTN_OFF)
                self.bt_disp._config(Com=lambda:change_all_disp(self))
                self.bt_disp.place(x=0, y=2, width=60, height=22)
                #change_all_disp(self, rows, self.cw_display)
        else:
            manager = self.lane_managers[lane]
            manager._render_table(rows)
#---------------------------------------
def change_all_disp(self, set:int=None):

    self.cw_display = set if set else (1 -self.cw_display)
    self.bt_disp._config(text="COUNT" if self.cw_display == 1 else "RATE")
    for lane in range(1,7):
        self.lane_managers[lane]._select_disp(self.cw_display)
