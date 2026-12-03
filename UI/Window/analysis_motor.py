# -*- coding: utf-8 -*-
# C:\boatrace\UI\Window\analysis_motor.py

from tkinter                import ttk
from datetime               import datetime as dt, date, time, timedelta
from Helpers.Custum_func    import cFr, cLbl, cBtn
from dateutil.relativedelta import relativedelta
from collections            import Counter
import Dal as dal, tkinter as tk

P_GEN_PRE  = [0, 10,  8, 6, 4, 2, 1]
P_GEN_FIN  = [0, 11,  9, 7, 6, 4, 3]
P_G12_PRE  = [0, 11,  9, 7, 5, 3, 2]
P_G12_FIN  = [0, 12, 10, 8, 7, 5, 4]
P_SG_PRE   = [0, 12, 10, 8, 6, 4, 3]
P_SG_FIN   = [0, 13, 11, 9, 8, 6, 5]

BT_KEY = "ファン感謝３Ｄａｙｓボートレースバトルトーナメント"

HEADERS = [ "モーター", "使用 節数", "使用レース", " 1着 率 ", "2連対率",   "3連対率",
            "優出 回数", "優勝 回数", "部品交換 回数", "セット交換"    ]

PARTS = [ ("ピストンリング","リング"),("キャブレター","キャブ"),("電気一式","電気"), 
          ("ギヤケース","ギヤ"),("プロペラ","プロペラ"), ("ピストン×１","ピストン×１"),
          ("ピストン×２","ピストン×２"),("シリンダ","シリンダ"),
          ("クランクシャフト","シャフト"), ("キャリアボデー","キャリボ")                  ]

IMPACT = ["プロペラ","ピストン×１","ピストン×２","シリンダ","シャフト","キャリボ"]

SET_PARTS = {'ピストン×２', 'シリンダ'}

GUI, MUI       = "Yu Gothic UI", "Meiryo UI"
BD             = "bold"
GR, SD, RA, RD = "groove", "solid", "raised", "ridge"
ALL, CT        = "nsew", "center"

HL_COL  = "#cce8ff"
PREFIN  = "#e2ffe1"
PLAYER  = "#fffcec"
INFO    = "#f2fdff"

HDR_BG  = "#2B4A7A"
HDR_FG  = "#FFFFFF"
BTN_BG  = "#4A6A9A"

BTN_B   = dict(bg=BTN_BG)
HDR_B   = dict(bg=HDR_BG)
HDR_BF  = dict(bg=HDR_BG, fg=HDR_FG)
BTN_BF  = dict(bg=BTN_BG, fg=HDR_FG)

FRM  = { 0: dict(bg="SystemButtonFace", fg=  "black", font=(MUI,8,BD), Anc=CT),
         1: dict(bg="#FFFFFF",          fg="#000000", font=(MUI,8,BD), Anc=CT),
         2: dict(bg="#000000",          fg="#FFFFFF", font=(MUI,8,BD), Anc=CT),
         3: dict(bg="#D40000",          fg="#FFFFFF", font=(MUI,8,BD), Anc=CT),
         4: dict(bg="#0066CC",          fg="#FFFFFF", font=(MUI,8,BD), Anc=CT),
         5: dict(bg="#FFD400",          fg="#000000", font=(MUI,8,BD), Anc=CT),
         6: dict(bg="#008A2E",          fg="#FFFFFF", font=(MUI,8,BD), Anc=CT), }

GOPT = { 0: dict(text="一般",            font=(MUI,8    )),
         1: dict(text="G3",              font=(MUI,8    )),
         2: dict(text="G2",  fg="green", font=(MUI,9,BD)),
         3: dict(text="G1",  fg="blue",  font=(MUI,9,BD)),
         4: dict(text="PG1", fg="blue",  font=(MUI,9,BD)),
         5: dict(text="SG",  fg="red",   font=(MUI,9,BD))  }

CLS  = { "A1": dict(text="A1", fg="blue",    bg="white", font=(GUI,10,BD), Anc=CT),
         "A2": dict(text="A2", fg="#006625", bg="white", font=(GUI,10,BD), Anc=CT),
         "B1": dict(text="B1", fg="black",   bg="white", font=(GUI,10,BD), Anc=CT),
         "B2": dict(text="B2", fg="red",     bg="white", font=(GUI,10,BD), Anc=CT)  }

FINAL = { 1:"①", 2:"②", 3:"③", 4:"④", 5:"⑤", 6:"⑥",
          "F":"(F)", "L":"(L)", "S":"(S)", "K":"(K)"       }

PREFINAL = { 1:"[1]", 2:"[2]", 3:"[3]", 4:"[4]", 5:"[5]", 6:"[6]",
             "F":"[F]", "L":"[L]", "S":"[S]", "K":"[K]"       }

NAME =  dict(font=(MUI, 9,BD), bg="white", Anc=CT)

FIN  = [ dict(font=(MUI, 8,BD), bg="white", Anc=CT),
         dict(font=(MUI, 8,BD), bg=PREFIN,  Anc=CT),
         dict(font=(MUI,11,BD), bg=HL_COL,  Anc=CT),
         dict(font=(MUI, 8,BD), bg=HL_COL,  Anc=CT),]

SLIT =  dict(font=(MUI, 7   ), bg="white", Anc=CT)

#-----------------------------
def to_date(x) -> date:

    if isinstance(x, date): return x
    if isinstance(x,  str): return dt.fromisoformat(x)

    raise ValueError("date conv error")
#-----------------------------
def _date(d:str, md:bool=False) -> str:

    d = to_date(d)
    if md: return f"{d.month}月 {d.day}日"
    else:  return f"{d.year}年    {d.month}月 {d.day}日"
#-----------------------------
def w_txt(s:str) -> str:

    hair = "\u200A" 

    return (hair.join(list(s))) if s != 0 else "-"

#=====================================================================
class MotorAnalysisWindow(tk.Toplevel):
    def __init__(self, parent, motor_no:int, date_iso:str, venue_id:int, upd_m:str):
        super().__init__(parent)

        self.title("")
        self.geometry("632x700+600+150")

        self.motor_no = motor_no
        self.venue_id = venue_id

        c = to_date(date_iso)
        y = c.year-1 if date_iso < f"{c.year}-{upd_m}" else c.year
        self.date_from = f"{y}-{upd_m}"
        self.date_to   = date_iso
        self._build_ui()
        self._refresh_data()

    #---------------------------------------------
    def _build_ui(self):

        self.stat_labels  = {}
        self.parts_labels = {}

        self.main = cFr(self, W=632, H=700, px=10, py=10)
        self.main._grid(R=0, C=0) ;self.main.Pgate()

        # 左: 詳細
        fr_left = cFr(self.main, W=200, H=680)
        fr_left._grid(R=0, C=0, padx=(0,20)) ;fr_left.Pgate()

        fr_stats = cFr(fr_left, W=200, H=302, Bd=(1,SD))
        fr_parts = cFr(fr_left, W=200, H=332, Bd=(1,SD))
        fr_stats._grid(R=0, C=0,            Stk=ALL) ;fr_stats.Pgate()
        fr_parts._grid(R=1, C=0, py=(46,0)) ;fr_parts.Pgate()

        fr_stats.Cconf(0, Min= 99) ;fr_stats.Cconf(1, Min=99)
        fr_parts.Cconf(0, Min=110) ;fr_parts.Cconf(1, Min=88) ;fr_parts.Rconf(0, Min=30)

        for r, txt in zip(range(10), HEADERS):
            fr_stats.Rconf(r, Min=30)
            bg = "#fffdbb" if r == 8 else "white"
            cLbl(fr_stats, text=txt, **HDR_BF, font=(MUI,9), Bd=(1,RD))._grid(R=r, C=0)
            lb = cLbl(fr_stats, text="-", bg=bg, font=(MUI,10), Bd=(1,GR))
            lb._grid(R=r, C=1)
            if r == 8:
                lb.bind("<Button-1>", lambda e:self._all_parts())
                lb._config(cursor="hand2")
            self.stat_labels[r] = lb

        lbl = cLbl(fr_parts, Anc="e", text="期間内 全", **HDR_BF, font=(MUI,9)) ;lbl._grid(R=0, C=0)
        cLbl(fr_parts, Anc="w", text="交換部品", **HDR_BF, font=(MUI,9))._grid(R=0, C=1)
        self.parts_labels[0] = lbl

        for r, txt in zip(range(1,12), PARTS):
            fr_parts.Rconf(r, Min=30)
            cLbl(fr_parts, text=txt[0], **BTN_BF, font=(MUI,9), Bd=(1,RD))._grid(R=r, C=0)
            lb = cLbl(fr_parts, text="-", bg="white", font=(MUI,10), Bd=(1,GR))
            lb._grid(R=r, C=1)
            self.parts_labels[r] = lb

        # 右: テーブル
        fr_cvs = cFr(self.main, W=392, H=680, Bd=(1,SD)) ;fr_cvs._grid(R=0, C=1) ;fr_cvs.Pgate()

        fr_hdr = cFr(fr_cvs, W=390, H=30, Bd=(1,RD), **HDR_B)
        fr_hdr._grid(R=0, C=0, Cspan=2); fr_hdr.Pgate()
        fr_hdr.Rconf(0, W=1) ;fr_hdr.Cconf(0, W=1)

        cLbl(fr_hdr, text="使用 履歴", font=(MUI,10), Anc=CT, **HDR_BF)._grid(R=0, C=0)

        self.canvas  = tk.Canvas(fr_cvs, width=363, height=648)
        self.scr_bar = ttk.Scrollbar(fr_cvs, orient="vertical", command=self.canvas.yview)
        self.fr_body = cFr(self.canvas, width=363, height=648, bg="black")

        self.canvas.configure(yscrollcommand=self.scr_bar.set)

        self.canvas.grid( row=1, column=0, sticky=ALL)  ;self.canvas.grid_propagate(False)
        self.scr_bar.grid(row=1, column=1, sticky="ns") ;self.scr_bar.grid_propagate(False)

        self.window  = self.canvas.create_window((0, 0), window=self.fr_body, anchor="nw")
        #-----------
        def _mw(e):
            self.canvas.yview_scroll(int(-1 *(e.delta / 120)), "units")
        #-----------
        def _on_close():
           self.unbind_all("<MouseWheel>")
           self._mw_handler = None
           self.destroy()
        #-----------
        def _on_conf(event=None):
            self.canvas.configure(scrollregion=self.canvas.bbox("all"))
            self.canvas.itemconfigure(self.window, width=self.canvas.winfo_width())
        #-----------
        self.fr_body.bind( "<Configure>", _on_conf)
        self.canvas.bind(  "<Configure>", _on_conf)
        self.canvas.bind_all("<MouseWheel>", _mw)
        self.protocol("WM_DELETE_WINDOW", _on_close)

    #-------------------------------------------------------
    def _refresh_data(self):

        for widget in self.fr_body.winfo_children(): widget.destroy()

        rows1 = dal.fetch_one(
            """
            SELECT COUNT(DISTINCT r.series_title) as series_cnt,
                   COUNT(          e.race_id    ) as race_cnt,
                     SUM(CASE WHEN e.finish_rank  = 1 THEN 1 ELSE 0 END) as win1,
                     SUM(CASE WHEN e.finish_rank <= 2 THEN 1 ELSE 0 END) as win2,
                     SUM(CASE WHEN e.finish_rank <= 3 THEN 1 ELSE 0 END) as win3,
                     SUM(CASE WHEN r.is_final     = 1 THEN 1 ELSE 0 END) as fin,
                     SUM(CASE WHEN r.is_final     = 1
                               AND e.finish_rank  = 1 THEN 1 ELSE 0 END) as victry

              FROM Race_entries e
              JOIN Races r ON e.race_id = r.race_id
             WHERE e.motor_no = ?
               AND r.venue_id = ?
               AND r.date    >= ?
               AND e.finish_rank in (1,2,3,4,5,6)
            """,
            (self.motor_no, self.venue_id, self.date_from))

        if rows1 and rows1['race_cnt'] > 0:
            rc = rows1['race_cnt']
            opt = dict( text=f"{rows1['victry']}" if rows1['victry'] else "-",
                           fg="blue" if rows1['victry'] else "black",
                         font=(MUI,9,BD) if rows1['victry'] else (MUI,9) )

            self.stat_labels[0].config(text=f"{str(self.motor_no)} 号機")
            self.stat_labels[1].config(text=f"{rows1['series_cnt']} 節")
            self.stat_labels[2].config(text=f"{rc} 回")
            self.stat_labels[3].config(text=f"{(rows1['win1']/rc*100):.1f} %")
            self.stat_labels[4].config(text=f"{(rows1['win2']/rc*100):.1f} %")
            self.stat_labels[5].config(text=f"{(rows1['win3']/rc*100):.1f} %")
            self.stat_labels[6].config(text=f"{rows1['fin']}")
            self.stat_labels[7].config(**opt)

        rows2 = dal.fetch_all(
            """
            SELECT r.date         as date,
                   r.series_title as title,
                   r.grade        as grade,
                   r.day_no       as day_no,
                   r.is_final     as final,
                   r.is_prefinal  as prefinal,
                   p.player_id    as p_id,
                   p.name         as name,
                   p.class_now    as _class,
                   e.frame_no     as fr_no,
                   e.course       as cour,
                   e.slit_ADJ     as slit,
                   e.finish_rank  as rank,
                   e.fault_code   as fault,
                   e.fault_level  as f_lvl,
                   b.rep_parts    as parts
              FROM Race_entries e
              JOIN Races r       ON   e.race_id  = r.race_id
              JOIN Players p     ON e.player_id  = p.player_id
              JOIN Before_info b ON  b.entry_id  = e.entry_id
             WHERE e.motor_no = ?
               AND e.venue_id = ?
               AND e.date    >= ?
          ORDER BY e.date DESC, e.race_no DESC
            """,
            (self.motor_no, self.venue_id, self.date_from))

        series_groups = []
        if rows2:
            current_group = []
            last_date  = dt.strptime(rows2[0]['date'], '%Y-%m-%d')
            last_title = rows2[0]['title']

            for r in rows2:
                this_date = dt.strptime(r['date'], '%Y-%m-%d')

                if r['title'] == last_title and abs((last_date - this_date).days) <= 9:
                    current_group.append(r)
                else:
                    series_groups.append(current_group)
                    current_group = [r]

                last_date  = this_date
                last_title = r['title']

            if current_group:
                series_groups.append(current_group)

        set_parts    = 0
        rep_total    = 0
        self.parts   = {}
        self.counter = Counter()

        for r, rows in enumerate(series_groups):
            self.parts[r] = {}
            fr_block = cFr(self.fr_body, W=363, H=178, Bd=(1,SD))
            fr_block._grid(R=r, C=0, py=(0,20))

            fr_head  = cFr(fr_block, W=361, H=60)             ;fr_head._grid(R=0, C=0)
            fr_data  = cFr(fr_block, W=361, H=116, Bd=(1,GR)) ;fr_data._grid(R=1, C=0)

            fr_head1  = cFr(fr_head, W=361, H=30) ;fr_head1._grid(R=0, C=0)
            fr_head2  = cFr(fr_head, W=361, H=30) ;fr_head2._grid(R=1, C=0)

            fr_term  = cFr(fr_head1, W=311, H=30, **BTN_B,    Bd=(1,GR))
            fr_grad  = cFr(fr_head1, W= 50, H=30,             Bd=(1,GR))
            fr_name  = cFr(fr_head2, W=161, H=30, bg="white", Bd=(1,GR))
            fr_clas  = cFr(fr_head2, W= 40, H=30, bg="white", Bd=(1,GR))
            fr_sc_p  = cFr(fr_head2, W= 80, H=30, bg=PLAYER,  Bd=(1,GR))
            fr_sc_m  = cFr(fr_head2, W= 80, H=30, bg="white", Bd=(1,GR))

            fr_term._grid(R=0, C=0) ;fr_term.Rconf(0, W=1) ;fr_term.Cconf(0, W=1)
            fr_grad._grid(R=0, C=1) ;fr_grad.Rconf(0, W=1) ;fr_grad.Cconf(0, W=1)
            fr_name._grid(R=1, C=0) ;fr_name.Rconf(0, W=1) ;fr_name.Cconf(0, W=1)
            fr_clas._grid(R=1, C=1) ;fr_clas.Rconf(0, W=1) ;fr_clas.Cconf(0, W=1)
            fr_sc_p._grid(R=1, C=2) ;fr_sc_p.Rconf(0, W=1) ;fr_sc_p.Cconf(0, W=1)
            fr_sc_m._grid(R=1, C=3) ;fr_sc_m.Rconf(0, W=1) ;fr_sc_m.Cconf(0, W=1)

            head = rows[0]

            txt1 = f"{head['name']}"
            txt2 = f"{_date(rows[-1]['date'])}  ～  {_date(rows[0]['date'], md=True)}"

            cLbl(fr_term, text=txt2, font=(MUI,9,BD), **BTN_BF, px=0, py=0)._grid(R=0, C=0)
            cLbl(fr_name, text=txt1, **NAME,     px=0, py=0)._grid(R=0, C=0)
            cLbl(fr_clas, **CLS[head['_class']], px=0, py=0)._grid(R=0, C=0)
            cLbl(fr_grad, **GOPT[head['grade']], px=0, py=0)._grid(R=0, C=0)

            sc_sum = 0
            sc_cnt = 0
            fr_data.Rconf(0, Min=28) ;fr_data.Rconf(1, Min=28)
            fr_data.Rconf(2, Min=30) ;fr_data.Rconf(3, Min=30)
            col = 0
            for row in reversed(rows):
                rep_parts = []
                fr_data.Cconf(col, Min=26)
                opt  = FRM[row["fr_no"]]
                fin  = row["rank"] if row["rank"] else row["fault"]
                fg   = "red" if fin in ("F","L","S","K") else "black"
                slit = f"{row['slit']:.2f}"[2:] if row["fault"] == "F" else (
                       f"{row['slit']:.2f}"[1:] if row['slit'] else "" )
                txt  = PREFINAL[fin] if row["prefinal"] else FINAL[fin] if row["final"] else fin
                i    = row["prefinal"]
                if row["final"]: i = 3 if fin in ("F","L","S","K") else 2
                if row["parts"]:
                    rep_parts = [s for s in row["parts"].split(",")]
                    rep_parts = [(s.strip("×１２３４") if "リング" in s else s) for s in rep_parts ]
                    self.counter.update(rep_parts)
                    set_parts += 1 if SET_PARTS.issubset(rep_parts) else 0
                    self.parts[r][col] = Counter(rep_parts)

                while col < row["day_no"]*2-2:
                    cLbl(fr_data, text="")._grid(R=0, C=col, Rspan=4)
                    col += 1
                    fr_data.Cconf(col, Min=26)
                cLbl(fr_data, text=row["cour"], **opt               )._grid(R=0, C=col)
                cLbl(fr_data, text=slit, **SLIT ,        Bd=(1,GR)  )._grid(R=1, C=col)
                cLbl(fr_data, text=txt, **FIN[i], fg=fg, Bd=(1,GR)  )._grid(R=2, C=col)

                opt = dict(   bg="#fffdbb"  if len(rep_parts)      else "white",
                              fg="red"      if any(p in rep_parts for p in IMPACT) else "black",
                            font=(MUI,8,BD) if any(p in rep_parts for p in IMPACT) else (MUI,8)  )
                lbl = cLbl( fr_data, text=f"{len(rep_parts)}" if rep_parts else "",
                            Bd=(1,GR), **opt )
                lbl._grid(R=3, C=col)
                if rep_parts:
                    lbl.bind("<Button-1>", lambda e, r=r, c=col, d=row["date"]:self._show_parts(r,c,d)) 
                    lbl._config(cursor="hand2")

                if row["f_lvl"] != 0 or row["rank"] != 0:
                    p = self._point_for(row["grade"], row["final"], row["rank"], row["title"])
                    sc_cnt += 1 ;sc_sum += p

                rep_total += len([x for x in rep_parts if x not in ("リング",)])
                col += 1

            sc_m = f"{(sc_sum / sc_cnt):.2f}"
            sc_p = self._query_sc(row["p_id"])

            if (float(sc_p) >= 5.00 and float(sc_m)+1.00 < float(sc_p)) or float(sc_m)+2.00 < float(sc_p):
                opt = dict(fg ="red", bg ="#fffdbb")
            elif (float(sc_p) >= 5.00 and float(sc_m)-1.00 > float(sc_p)) or float(sc_m)-2.00 > float(sc_p):
                opt = dict(fg ="blue", bg ="#fffdbb")
            else:
                opt = dict(fg ="black", bg ="#fffdbb")
            cLbl(fr_sc_p, text=w_txt(sc_p), font=(MUI,8,BD), bg=PLAYER)._grid(R=0, C=0)
            cLbl(fr_sc_m, text=w_txt(sc_m), font=(MUI,8,BD), **opt)._grid(R=0, C=0)

        self.stat_labels[8].config(text=rep_total)
        self.stat_labels[9].config(text=set_parts if set_parts else "-")

        self._all_parts()
    #-----------------------------------
    def _show_parts(self, series, c,  d):

        self.parts_labels[0]._config(text=_date(d, md=True))

        for r, key in enumerate(PARTS, 1):
            cnt = self.parts[series][c][key[1]]
            opt = dict(fg="red", font=(MUI,9,BD)) if key[1] in IMPACT and cnt else (
                  dict(fg="black", font=(MUI,9)))
            bg = "#fffdbb" if cnt else "white"
            self.parts_labels[r]._config(text=cnt if cnt else "", bg=bg, **opt)

    #-----------------------------------
    def _all_parts(self):

        self.parts_labels[0]._config(text="期間内 全")

        for r, key in enumerate(PARTS, 1):
            cnt = self.counter[key[1]]
            opt = dict(fg="red", font=(MUI,9,BD)) if key[1] in IMPACT and cnt else (
                  dict(fg="black", font=(MUI,9)))
            bg = "white"
            self.parts_labels[r]._config(text=cnt if cnt else "-", bg=bg, **opt)
    # --------------------------------------------
    def _point_for(self, grade:int|None, final:int|None, rank:int|None, s_name:str):

        if s_name.strip() in BT_KEY: tbl = P_G12_FIN if final else P_G12_PRE
        elif grade in (2, 3, 4):     tbl = P_G12_FIN if final else P_G12_PRE
        elif grade ==  5:            tbl = P_SG_FIN  if final else  P_SG_PRE
        else:                        tbl = P_GEN_FIN if final else P_GEN_PRE

        return tbl[rank or 0]
    # --------------------------------------------
    def _query_sc(self, pid):

        _date = (dt.now() - relativedelta(months=6)).isoformat()
        rows = dal.fetch_all(
            """
            SELECT r.series_title as title,
                   r.grade        as grade,
                   r.is_final     as final,
                   e.finish_rank  as rank,
                   e.fault_code   as fault,
                   e.fault_level  as f_lvl
              FROM Race_entries e
              JOIN Races r ON e.race_id = r.race_id
               AND e.player_id = ?
               AND r.date     >= ?
          GROUP BY e.entry_id
            """,
            (pid, _date))

        sc_sum = 0
        sc_cnt = 0
        if rows:
            for  title, grade, final, rank, fault, f_lvl in rows:
               if f_lvl != 0 or rank != 0:
                    p = self._point_for(grade, final, rank, title)
                    sc_cnt += 1
                    sc_sum += p

        return  f"{(sc_sum / sc_cnt):.2f}" if rows else 0

    # --------------------------------------------

        