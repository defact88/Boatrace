# -*- coding: utf-8 -*-
# C:\boatrace\UI\Widgets\center_widgets.py

from typing              import Union, Dict, List, Optional, Tuple, Any
from Helpers.Custum_func import cFr, cLbl, cBtn, cCvs
from tkinter             import ttk
import tkinter as tk

GUI, MUI, HNH, CBR     = "Yu Gothic UI", "Meiryo UI", "Helvetica Neue Heavy", "Cambria"
GR, SD, RD, RA, SK, BD = "groove", "solid", "ridge", "raised", "sunken", "bold"
ALL, CT                = "nsew", "center"

MOVE_COLS = [ ("", ""),        (" 差 し ", "差し"), 
              ("捲り差し", "まくり差し"), ("まくり", "まくり") ]

BLANK_C  = "#E9E6E6"
CNT_CEL  = "#E0E1F4"
YEL2     = "#b3e5a0"
HL_YEL   = "#fffbe3" #"#CCE8FF"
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
class LaneCenterManager:
    def __init__(self, lane:int, overall:dict):
 
        self.rows      = {}
        self.subj_r    = 0
        self.subj_c    = lane
        self.overall   = overall
        self.disp      = 0
        self.dist_refs = {"rank_btn":{}, "course_btn":{}, "cells":{}, "move_cells":{}}

    #-------------------------------------------------------
    def _build_distribute_ui(self, fr:tk.Frame):

        for child in fr.winfo_children(): child.destroy()

        for r in range(8):
            if r == 0: fr.Rconf(r, W=1, minsize=24)
            else:      fr.Rconf(r, W=1, minsize=24)
        for c in range(8):
            if   c <= 3: fr.Cconf(c, W=1, minsize=57)
            elif c == 4: fr.Cconf(c, W=1, minsize=2)
            else:        fr.Cconf(c, W=1, minsize=44)

        self.totl = cLbl(fr, text="", font=(GUI,9,BD), **BTN_BF, Bd=(1,RD), Csr="hand2")
        self.totl._grid(R=0, C=0)
        self.totl.bind("<Button-1>", lambda e:self._change_disp())

        for rnk in range(1, 4):
            rbtn = cLbl(fr, text=f"{rnk} 着", font=(GUI,8), **HDR_OFF, Csr="hand2")
            rbtn.bind("<Button-1>",lambda e, r=rnk:self._toggle_subject_rank(r))
            rbtn._grid(R=0, C=rnk)
            rbtn.grid_propagate(True)
            self.dist_refs["rank_btn"][rnk] = rbtn

        for cou in range(1, 7):
            cbtn = cBtn(fr, text=f"{cou} コース", font=(MUI,7,BD), **HDR_OFF, Csr="hand2",
                                  Com=lambda c=cou:self._toggle_subject_course(c) )
            cbtn._grid(R=cou, C=0)
            cbtn.grid_propagate(True)
            self.dist_refs["course_btn"][cou] = cbtn

            for rnk in range(1, 4):
                cell = cLbl(fr, Bd=(1,RA)) ;cell._grid(R=cou, C=rnk)
                cell.grid_propagate(True)
                self.dist_refs["cells"][(cou, rnk)] = cell

        for col, (label, _) in enumerate(MOVE_COLS):
            cLbl(fr, text=label, font=(GUI,8), Bd=(1,RA), **HDR_BF)._grid(R=0, C=col+4)

        for row in range(1, 7):
            for col, (label, _) in enumerate(MOVE_COLS):
                cell = cLbl(fr, W=4, text="")
                cell._grid(R=row, C=col+4)
                cell.grid_propagate(True)
                self.dist_refs["move_cells"][(row, label)] = cell

        self._toggle_buttons()

    #-------------------------------------------------------
    def _render_distribute_table(self, rows:dict):

        if not self.dist_refs: return

        self.rows = rows
        own_cnt   = self.rows["own_cnt"]
        oth_cnt   = self.rows["oth_cnt"]
        oth_by    = self.rows["oth_by_r"]
        mv_all    = self.rows["win_move"]
        starts    = self.rows["starts"]

        total = own_cnt[self.subj_c][self.subj_r] if self.subj_r else starts[self.subj_c]
        fg    = "yellow" if total < 10 else "white"
        self.totl.config(text=f"{total}", fg=fg)

        for c in range(1, 7):
            vt = 0
            for rk in range(1, 4):
                cell    = self.dist_refs["cells"][(c, rk)]
                overall = self.overall[c]["rate"][rk]
                opt = dict(bg="white", fg="black", font=(MUI,8), Bd=(1,RD))
                if c  == self.subj_c and (     self.subj_r == 0
                                           or (self.subj_r != 0 and rk == self.subj_r) ):
                    v = own_cnt[self.subj_c][rk]
                    if v != 0:
                        opt = dict(bg=HL_YEL, fg="black", font=(MUI,8,BD), Bd=(1,GR))
                        if (v / total) > overall*1.5:
                            opt = dict(bg=HL_YEL, fg="#004fff", font=(MUI,8,BD), Bd=(1,GR))
                        if (v / total) < overall*0.2:
                            opt = dict(bg=HL_YEL, fg="red", font=(MUI,8), Bd=(1,GR))
                    else:
                        opt = dict(bg=HL_YEL, fg="red", font=(MUI,7), Bd=(1,GR))
                elif self.subj_r == 0:
                    v = oth_cnt[self.subj_c][c][rk]
                    if v != 0:
                        if (v / total) > overall*1.5:
                            opt = dict(bg="#e1ebff", fg="blue", font=(MUI,8,BD), Bd=(1,RD))
                        if (v / total) < overall*0.2:
                            opt = dict(bg="#fff0f0", fg="red", font=(MUI,7), Bd=(1,GR))
                    else:
                        opt = dict(bg="#fff0f0", fg="red", font=(MUI,7), Bd=(1,GR))
                else:
                    v = oth_by[self.subj_c][self.subj_r][c][rk]

                if v: text = f"{v}" if self.disp == 1 else f"{int(v / total *100)}"
                else:
                    if self.subj_r == 0:
                        text = 0
                    else:
                        text = ""
                cell._config(text=text, **opt)

        if self.subj_r:
            win_move = self.rows["subj_wm"][self.subj_c][self.subj_r] or None
        else:
            win_move = mv_all.get(self.subj_c, None)

        if win_move is None: win_move = {c:{} for c in range(1, 7)}

        for row in range(1, 7):
            wmvs = win_move.get(row, {})
            for col, (label, key) in enumerate(MOVE_COLS):
                cnt   = wmvs.get(key, 0)
                lb_wm = self.dist_refs["move_cells"][(row, label)]
                opt = {}
                if col == 0:
                    opt = dict( bg=HL_YEL   if row == self.subj_c else BLANK_C ,
                                Bd=(1,GR)   if row == self.subj_c else (1,SD), 
                                HLbg=HL_YEL if row == self.subj_c and row != 1 else "#888888",
                                HLth=0      if row == self.subj_c and row != 1 else 1       )
                elif row != 1:
                    opt = dict( font=(MUI,8,BD) if row == self.subj_c else (MUI,8),
                                bg=HL_YEL       if row == self.subj_c else "white",
                                Bd=(1,GR)       if row == self.subj_c else (1,RD),  
                                HLth=0,         HLbg=None                           )
                else:
                    opt = dict(bg=BLANK_C, Bd=(1,RD))

                lb_wm._config(text=cnt if cnt else "", **opt)

    #-------------------------------------------------------
    def _change_disp(self):

        self.disp = 1 - self.disp
        self.totl.config(relief=RD if self.disp else GR)
        self._render_distribute_table(self.rows)

    #-----------------------------------
    def _toggle_subject_course(self, c:int):

        self.subj_c = c
        self._toggle_buttons()
        self._render_distribute_table(self.rows)

    #-----------------------------------
    def _toggle_subject_rank(self, rk:int):

        self.subj_r = 0 if self.subj_r == rk else rk
        self._toggle_buttons()
        self._render_distribute_table(self.rows)

    #-----------------------------------
    def _toggle_buttons(self):

        for c, b in self.dist_refs["course_btn"].items():
            b._config(**BLUE2_ON if self.subj_c == c  else HDR_OFF)
        for rk, b in self.dist_refs["rank_btn"].items():
            b._config(**BLUE2_ON if self.subj_r == rk else HDR_OFF)

    #-----------------------------------
    def reset_state(self, lane):

        self.subj_r = 0
        self.subj_c = lane
        self.disp   = 1

    #-----------------------------------
    def _select_disp(self, select):
        self.disp = select
        self.totl.config(relief=RD if self.disp else GR)
        self._render_distribute_table(self.rows)

#===============================================================================
def framing_center_widgets(self, wdgt_no:int, fr:tk.Frame, lane:int, rows:dict, oa:dict):

    self.display = 1

    if wdgt_no == 1:
        if lane not in self.lane_managers:
            manager = LaneCenterManager(lane, oa)
            manager._build_distribute_ui(fr)
        else:
            manager = self.lane_managers[lane]
        manager._render_distribute_table(rows)
        self.lane_managers[lane] = manager
        if lane == 1:
            self.bt_disp = cBtn(self.bt_ctw, W=8, text="COUNT", Bd=(1,RA), font=(MUI,8,BD), **BTN_BF)
            self.bt_disp._config(Com=lambda:change_all_disp(self))
            self.bt_disp._grid(R=0, C=0)
#---------------------------------------
def change_all_disp(self):

    self.display = 1 - self.display
    self.bt_disp._config(text="COUNT" if self.display == 1 else "RATE")
    for lane in range(1,7):
        self.lane_managers[lane]._select_disp(self.display)
