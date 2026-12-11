# -*- coding: utf-8 -*-
# C:\boatrace\UI\Helpers\sub_window.py

import tkinter as tk, json
from datetime     import datetime as dt, date, timedelta, timezone
from tkinter      import ttk, messagebox
from Custum_func  import cFr, cLbl, cBtn, cEnt
import Dal as dal

GUI, MUI, HNH, CBR = "Yu Gothic UI", "Meiryo UI", "Helvetica Neue Heavy", "Cambria"
GR, SD, RD, RA, SK = "groove", "solid", "ridge", "raised", "sunken"
ALL, CT ,BD        = "nsew", "center", "bold"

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
BLUE    = "#ff7474"
LIT_RED = "#ff5b5b"

HDR_B   = dict(bg=HDR_BG)
HDR_BF  = dict(bg=HDR_BG, fg=WHITE)
BTN_BF  = dict(bg=BTN_BG, fg=WHITE)
BTN_OPT = dict(bg=BTN_BG, fg=WHITE,  Bd=(1,RA), font=(MUI,9,BD))
BTN_OFF = dict(bg=BTN_BG, fg=WHITE,  Bd=(1,RA))
GRY_OFF = dict(bg=GRAY1,  fg=BLACK1, Bd=(1,RA))
YEL1_ON = dict(bg=YELL1,  fg=BLACK2, Bd=(1,GR))
YEL2_ON = dict(bg=YELL2,  fg=BLACK2, Bd=(1,SK))

REGIONS = [ "",     "群馬", "埼玉", "東京", "静岡", "愛知", "三国", "三重", "滋賀", "大阪",
            "兵庫", "広島", "徳島", "香川", "岡山", "山口", "福岡", "佐賀", "長崎"          ]

#=======================================
def today_iso() -> str:

    JST = timezone(timedelta(hours=9))
    return dt.now(JST).date().strftime("%Y-%m-%d")

#=======================================
def fetch_overall():
    #---------------
    def convert_keys_to_int(d:dict):
        return {int(k) if k.isdigit() else k:v for k, v in d.items()}
    #---------------

    row = dal.fetch_one(f"""
                  SELECT all_venue
                    FROM Daily_Overall
                   WHERE date = ?
                  """,
                  (today_iso(),) )

    if row:
        json_txt = row[0]
        try:
            return json.loads(json_txt, object_hook=convert_keys_to_int)
        except json.JSONDecodeError as e:
            print(f"JSON復元エラー: {e}")
            return {}
    else:
        return {}
#=====================================================================
def open_player_picker(self):

    win = tk.Toplevel(self, bg=MAIN_BG)
    win.title("選手選択")
    win.geometry("650x600+550+200")
    win.transient(self)
    win.grab_set()
    self.overall = fetch_overall()

    latest_rgp = dt.today().year -2026 +130
    groups = [""] + [f"{i:04d}" for i in range(1000, 7000, 1000)]
    regip  = [""] + [f"{i:03d}" for i in range(11,latest_rgp)]
    pannel = cFr(win, W=270, H=580, bg=MAIN_BG) ;pannel._grid(R=0, C=2, px=15)

    row1 = cFr(pannel, W=260, H= 50) ;row1._grid(R=0, C=0, px=5, py=(50,0))
    row2 = cFr(pannel, W=260, H= 50) ;row2._grid(R=1, C=0, px=5)
    row3 = cFr(pannel, W=260, H= 50) ;row3._grid(R=2, C=0, px=5)
    row4 = cFr(pannel, W=260, H= 50) ;row4._grid(R=3, C=0, px=5)
    btns = cFr(pannel, W=260, H=250) ;btns._grid(R=4, C=0, px=5)
    cLbl(row1, text="検 索", font=(MUI,10))._grid(R=0, C=0)
    cLbl(row2, text="登録番号", font=(MUI,10))._grid(R=0, C=0)
    cLbl(row3, text="　登録 期", font=(MUI,10))._grid(R=0, C=0)
    cLbl(row4, text="所属支部", font=(MUI,10))._grid(R=0, C=0)
    cLbl(row2, text="番台", font=(MUI,10))._grid(R=0, C=2)
    cLbl(row3, text="期  ", font=(MUI,10))._grid(R=0, C=2)
    cLbl(row4, text="支部", font=(MUI,10))._grid(R=0, C=2)

    ent_kw    = cEnt(row1, W=16, font=(MUI,10))
    cbo_grp   = ttk.Combobox(row2, values=groups,  state="readonly", width=8, font=(MUI,10))
    cbo_rgp   = ttk.Combobox(row3, values=regip,   state="readonly", width=8, font=(MUI,10))
    cbo_reg   = ttk.Combobox(row4, values=REGIONS, state="readonly", width=8, font=(MUI,10))

    ent_kw._grid(row=0, column=1, sticky="we", padx=4)
    cbo_grp.grid(row=0, column=1, sticky="we", padx=4)
    cbo_rgp.grid(row=0, column=1, sticky="we", padx=4)
    cbo_reg.grid(row=0, column=1, sticky="we", padx=4)

    cols = ("登番", "選手名", "所属支部")
    tree = ttk.Treeview(win, height=26, columns=cols, show="headings")
    ysb  = ttk.Scrollbar(win, orient=tk.VERTICAL, command=tree.yview)
    tree.configure(yscroll=ysb.set)

    for c, w in zip(cols, (82, 170, 92)):
        tree.heading(c, text=c)
        tree.column(c, width=w, anchor=CT)

    tree.grid(row=0, column=0, padx=(8,0),  pady=10)
    ysb.grid( row=0, column=1, sticky="ns", pady=15)
    #-----┐
    def load(keyword:str, group_text:str, regip:int, region_text:str):

        sql = ("""
                  SELECT player_id,
                         name,
                         COALESCE(regions,'') AS regions
                    FROM Players
                    WHERE 1=1
               """)

        params = []
        if keyword:
            kw = "　".join(keyword)
            sql += "AND (player_id = ? OR name LIKE ?) "
            params += [kw, f"%{kw}%"]
        if group_text:
            sql += "AND CAST(player_id AS INTEGER) BETWEEN ? AND ? "
            params += [int(group_text), int(group_text) + 999]
        if regip:
            sql += "AND regist_period = ? "
            params += [regip]
        if region_text:
            sql += "AND regions = ? "
            params += [region_text]

        sql += "ORDER BY CAST(player_id AS INTEGER) LIMIT 1000;"

        rows = dal.fetch_all(sql, tuple(params))

        tree.delete(*tree.get_children())

        for r in rows:
            tree.insert("", tk.END, values=[r["player_id"], r["name"], r["regions"]])
    #-----┘
    #-----┐
    def do_search(*_):
        load( ent_kw.get().strip(),  cbo_grp.get().strip(),
              cbo_rgp.get().strip(), cbo_reg.get().strip() )
    #-----┘
    #-----┐
    def apply_selection():
        sel = tree.selection()
        if not sel:
            win.destroy(); return
        pid = tree.item(sel[0], "values")[0]
        self.open_p_analys(int(pid), d=today_iso(), c=0)
        win.destroy()
    #-----┘
    cBtn(btns, W=15, text="検索",  Com=do_search,       **BTN_OPT)._grid(R=0, C=0, py=35)
    cBtn(btns, W=5, text="決 定",  Com=apply_selection, **BTN_OPT)._grid(R=1, C=0, px=5, py=5)
    cBtn(btns, W=5, text="閉じる", Com=win.destroy,     **BTN_OPT)._grid(R=2, C=0, px=5, py=5)

    tree.bind("<Double-1>", lambda e:apply_selection())
    ent_kw.bind("<Return>", do_search)

    #load("", "", "", "")

#=====================================================================
