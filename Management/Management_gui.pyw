# -*- coding: utf-8 -*-
# C:\boatrace\Management\Mmanagement_gui.pyw

from tkinter     import messagebox
from pathlib     import Path
from PIL         import Image, ImageTk
from datetime    import datetime as dt, date, timedelta, timezone
import subprocess, shutil, os, csv, time, ctypes, win32com.client, sys

from Custum_func import cFr, cLbl, cBtn, cCvs, cSrb, cEnt, cSpbx
import tkinter as tk
#-------------------------------------------------
BASE         = Path(r"C:\boatrace\Management")
CSV_FILEMAP  = BASE / r"CSV\file_map.csv"
CSV_ARGSTBL  = BASE / r"CSV\args_table.csv"
ICON_GUI     = BASE / r"Icon\GUI.ico"
ICON_SERCH   = BASE / r"Icon\HP-Projector.ico"
TERAPAD_PATH = r"C:\Program Files (x86)\TeraPad\TeraPad.exe"
BACKUP_ROOT  = Path(r"C:\boatrace\BACKUP")
UPLOAD_DIR   = Path(r"C:\boatrace\Management\UPLOAD")

SELCOL       = "#b1dbcc"

GUI, MUI, HNH      = "Yu Gothic UI", "Meiryo UI", "Helvetica Neue Heavy"
GR, SD, RD, RA, BD = "groove", "solid", "ridge", "raised", "bold"
ALL, CT            = "nsew", "center"


# ===========  共通ヘルパー  ===========
def today_iso() -> str:

    JST = timezone(timedelta(hours=9))

    return dt.now(JST).date().strftime("%Y-%m-%d")

#-------------------
def yesterday(x) -> str:

    if isinstance(x, date): return to_str(x -timedelta(days=1))
    if isinstance(x,  str): return to_str(to_date(x) -timedelta(days=1))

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
#===============================================================================
class FileManagementGUI(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Management GUI [ver.4.6]")
        self.geometry(f"800x380+1750+5")
        self.configure(bg= "#222222")
        self.resizable(False, False)
        try: self.iconbitmap(ICON_PATH)
        except Exception: pass

        self.option_add("*Font", (MUI,12))
        self.option_add("*Foreground", "#FFFFFF")
        self.option_add("*Background", "#222222")

        self.file_map             = self.load_file_map()
        self.args_table           = self.load_args_table()
        self.active_category      = None
        self.active_subcat        = None
        self.active_file          = None
        self.arg_widgets          = []
        self.current_file_records = []
        self.active_record        = None
        self.create_widgets()
        self.populate_first_layer()

    #-------------------------
    def populate_first_layer(self):
        self.on_select_cat("UI")

    #-------------------------------------------------------
    def load_file_map(self):

        rows = []
        if not CSV_FILEMAP.exists():
            self.show_msg("Error", f"{CSV_FILEMAP} が見つかりません")
            return rows

        try:
            with open(CSV_FILEMAP, "r", encoding= "utf-8-sig", newline="") as f:
                reader = csv.DictReader(f)
                for r in reader:
                    norm = {(k or "").strip():(v or "").strip() for k, v in r.items()}
                    rows.append(norm)
        except Exception as e:
            self.show_msg("Error", f"file_map.csv の読み込みに失敗:\n{e}")

        return rows

    #-------------------------------------------------------
    def load_args_table(self):

        args = {}
        if not CSV_ARGSTBL.exists(): return args

        with open(CSV_ARGSTBL, "r", encoding= "utf-8") as f:
            reader = csv.reader(f)
            for row in reader:
                if len(row) < 3: row += [""] * (3 - len(row))
                fn, arg, req = row
                req_bool     = "True" in (req or "")
                args.setdefault(fn.strip(), []).append(((arg or "").strip(), req_bool))

        return args

    #-------------------------------------------------------
    def create_widgets(self):

        fr_left   = cFr(self, bg="#222222", W=120, H=374)
        fr_center = cFr(self, bg="#222222", W=280, H=374)
        fr_right  = cFr(self, bg="#252525", W=378, H=374, HLbg="#555555", HLth=2)

        fr_left._grid(   R=0, C=0, px=3, py=3)
        fr_center._grid( R=0, C=1, px=3, py=3)
        fr_right._grid(  R=0, C=2, px=5, py=3)

        fr_center.Rconf(0, Min= 30) ;fr_center.Cconf(0, Min=280)
        fr_center.Rconf(1, Min=210)
        fr_center.Rconf(2, Min=120)

        fr_right.Rconf(0, Min=290)  ;fr_right.Cconf(0, Min=374)
        fr_right.Rconf(1, Min= 40)
        fr_right.Rconf(2, Min= 40)

        #====== 左カラム =====
        MNG_PATH     = Path(r"C:\boatrace\Management\Management_gui.pyw")
        R_WINDW_PATH = Path(r"C:\boatrace\UI\Window\race_window.py")
        SCHEMA_PATH  = Path(r"C:\boatrace\Schema\schema_all.sql")
        FILEMAP_PATH = Path(r"C:\boatrace\Management\CSV\file_map.csv")
        ARGLIST_PATH = Path(r"C:\boatrace\Management\CSV\args_table.csv")
        SERCH_PATH   = Path(r"C:\boatrace\Checker\Tools\word_replacer.py")
        MNG_DIR      = r"C:\boatrace\Management"
        BR_GUI_DIR   = r"C:\boatrace\UI"
        SCHEMA_DIR   = r"C:\boatrace\Schema"
        MAIN_DIR     = r"C:\boatrace"
        BACKUP_DIR   = r"C:\boatrace\Backup"
        BAT_COMMIT   = Path(r"C:\boatrace\Management\bat_files\Gitcommit.bat")
        DAILY_PATH   = Path(r"C:\boatrace\Import\Updata\daily_update.py")

        size = (1760, 950, 800, 500)

        # ----------
        def open_file(f_path:Path):
            subprocess.Popen([TERAPAD_PATH, str(f_path)], shell=True)
        # ----------
        fr_icons = cFr(fr_left, bg= "#222222")
        fr_icons.place(x=5, y=5, width=110, height=355)

        self.icnF = ImageTk.PhotoImage(Image.open(BASE / r"Icon\X_fol.ico" ).resize((40,40)))
        self.icnT = ImageTk.PhotoImage(Image.open(BASE / r"Icon\Memo.ico"  ).resize((40,40)))
        self.icnA = ImageTk.PhotoImage(Image.open(BASE / r"Icon\Finder.ico").resize((40,40)))
        self.icnB = ImageTk.PhotoImage(Image.open(BASE / r"Icon\GUI.ico"   ).resize((40,40)))
        self.icnC = ImageTk.PhotoImage(Image.open(BASE / r"Icon\Matrix.ico").resize((40,40)))

        bt_A_F = cBtn(fr_icons, Img=self.icnA, bd=0, Com=lambda:open_file(MNG_PATH))
        bt_A_D = cBtn(fr_icons, Img=self.icnF, bd=0, Com=lambda:open_explr(MNG_DIR, *size))
        bt_B_F = cBtn(fr_icons, Img=self.icnB, bd=0, Com=lambda:open_file(R_WINDW_PATH))
        bt_B_D = cBtn(fr_icons, Img=self.icnF, bd=0, Com=lambda:open_explr(BR_GUI_DIR, *size) )
        bt_C_F = cBtn(fr_icons, Img=self.icnC, bd=0, Com=lambda:open_file(SCHEMA_PATH))
        bt_C_D = cBtn(fr_icons, Img=self.icnF, bd=0, Com=lambda:open_explr(SCHEMA_DIR, *size))
        bt_Fmp = cBtn(fr_icons, Img=self.icnT, bd=0, Com=lambda:open_file(FILEMAP_PATH))
        bt_Arg = cBtn(fr_icons, Img=self.icnT, bd=0, Com=lambda:open_file(ARGLIST_PATH))
        bt_Main= cBtn(fr_icons, Img=self.icnF, bd=0, Com=lambda:open_explr(MAIN_DIR, *size))
        bt_Sub = cBtn(fr_icons, Img=self.icnF, bd=0, Com=lambda:open_explr(BACKUP_DIR, *size))

        lb_r1  = cLbl(fr_icons,text="Management", font=(MUI,9))
        lb_r2  = cLbl(fr_icons,text="RaceWindow", font=(MUI,9))
        lb_r3  = cLbl(fr_icons,text="DB_Schema",  font=(MUI,9))
        lb_r4a = cLbl(fr_icons,text="Filemap",    font=(MUI,9))
        lb_r4b = cLbl(fr_icons,text="Arglist",    font=(MUI,9))
        lb_r5a = cLbl(fr_icons,text="Maiin",      font=(MUI,9))
        lb_r5b = cLbl(fr_icons,text="Backup",     font=(MUI,9))

        bt_A_F._grid( R=0, C=0, px=( 3,10), py=(5,0), Stk= "w")
        bt_A_D._grid( R=0, C=1, px=(10, 3), py=(5,0), Stk= "w")
        lb_r1._grid(  R=1, C=0, Cspan=2,              Stk="ns")
        bt_B_F._grid( R=2, C=0, px=( 3,10), py=(8,0), Stk= "w")
        bt_B_D._grid( R=2, C=1, px=(10, 3), py=(8,0), Stk= "w")
        lb_r2._grid(  R=3, C=0, Cspan=2,              Stk="ns")
        bt_C_F._grid( R=4, C=0, px=( 3,10), py=(8,0), Stk= "w")
        bt_C_D._grid( R=4, C=1, px=(10, 3), py=(8,0), Stk= "w")
        lb_r3._grid(  R=5, C=0, Cspan=2,              Stk="ns")
        bt_Fmp._grid( R=6, C=0, px=( 3,10), py=(8,0), Stk= "w")
        bt_Arg._grid( R=6, C=1, px=(10, 3), py=(8,0), Stk= "w")
        lb_r4a._grid( R=7, C=0,                       Stk="ns")
        lb_r4b._grid( R=7, C=1,                       Stk="ns")
        bt_Main._grid(R=8, C=0, px=( 3,10), py=(8,0), Stk= "w")
        bt_Sub._grid( R=8, C=1, px=(10, 3), py=(8,0), Stk= "w")
        lb_r5a._grid( R=9, C=0,                       Stk="ns")
        lb_r5b._grid( R=9, C=1,                       Stk="ns")

        #====== 中カラム =====
        self.lb_active = cLbl( fr_center, text="", Bd=(1,GR), font=(MUI,11),
                                bg="#333333", fg="#66CCFF", Anc="w", px=15 )
        fr_files  = cFr(fr_center, W=280, H=210, bg="#222222")
        fr_subcat = cFr(fr_center, W=280, H=120, bg="#222222")

        self.lb_active._grid(R=0, C=0, py=(2,1))
        fr_files._grid(      R=1, C=0, py=(4,0))
        fr_subcat._grid(     R=2, C=0, py=(5,0))

        sb_files = cSrb(fr_files, orient="vertical", bg="#444444", troughcolor="#222222")
        self.list_files = tk.Listbox( fr_files, height=9, relief="flat", font=(MUI,11),
                                      bg="#333333", fg="#FFFFFF", activestyle="none",
                                      selectbackground=SELCOL, exportselection=False,
                                      yscrollcommand=sb_files.set )
        sb_files.config(command=self.list_files.yview)

        self.list_files.pack(side="left", fill="both", expand=True)
        sb_files.pack(side="right", fill="y")
        self.list_files.bind("<<ListboxSelect>>", self.on_select_file)
        self._bind_hover_wheel( fr_files, self.list_files,
                                lambda steps:self.list_files.yview_scroll(steps,"units") )

        sb_subcat = cSrb(fr_subcat, orient="vertical", bg="#444444", troughcolor="#222222")
        self.list_subcat = tk.Listbox( fr_subcat, height=6, relief="flat", font=(MUI, 11),
                                       bg="#333333", fg="#FFFFFF", activestyle="none",
                                       selectbackground=SELCOL, exportselection=False,
                                       yscrollcommand=sb_subcat.set )
        sb_subcat.config(command=self.list_subcat.yview)

        self.list_subcat.pack(side="left", fill="x", expand=True)
        sb_subcat.pack(side="right", fill="y")
        self.list_subcat.bind("<<ListboxSelect>>", self.on_select_subcat)
        self._bind_hover_wheel( fr_subcat, self.list_subcat,
                                lambda steps: self.list_subcat.yview_scroll(steps,"units") )

        #====== 右カラム =====
        fr_args = cFr(fr_right, W=373, H=290, bg="#333333", Bd=(1,RD))
        fr_cats = cFr(fr_right, W=373, H= 40, bg="#222222")
        fr_acts = cFr(fr_right, W=373, H= 40, bg="#222222")
        fr_args._grid(R=0, C=0)
        fr_cats._grid(R=1, C=0)
        fr_acts._grid(R=2, C=0)

        fr_args.Rconf(0, Min=35) ;fr_args.Cconf(0, Min=373)
        fr_args.Rconf(1, Min=245)

        fr_argbtns = cFr(fr_args, W=373, H=35,  bg="#333333")
        fr_arglist = cFr(fr_args, W=373, H=245, bg="#333333")

        fr_argbtns._grid(R=0, C=0, px=5, py=(5,0))
        fr_arglist._grid(R=1, C=0, px=5, py=(0,5))

        bt_tdy = cBtn( fr_argbtns, text="本日", W=8, bg="#444444", fg="white", font=(MUI,8),
                        Com=lambda:self.input_today() )
        bt_tdy._grid(R=0, C=0)

        sb_args      = cSrb(fr_arglist, orient="vertical", bg="black", troughcolor="black")
        self.cv_args = cCvs(fr_arglist, W=373, H=245, bg="#333333", HLth=0, YscrCom=sb_args.set)
        sb_args.config(command=self.cv_args.yview)

        self.cv_args.pack(side="left", fill="both", expand=True)
        sb_args.pack(side="right", fill="y")

        self.fr_arglist = cFr(self.cv_args, bg="#333333")
        cvs_win_id = self.cv_args.create_window((0,0), window=self.fr_arglist, anchor="nw")
        #-----------
        def _on_arglist_configure(event):
            self.cv_args.configure(scrollregion=self.cv_args.bbox("all"))
            inner_w = max(1, self.cv_args.winfo_width())
            self.cv_args.itemconfigure(cvs_win_id, width=inner_w)
        #-----------
        self.fr_arglist.bind("<Configure>", _on_arglist_configure)
        self.cv_args.bind("<Configure>", _on_arglist_configure)

        self._bind_hover_wheel( fr_arglist, self.fr_arglist,
                                lambda steps:self.cv_args.yview_scroll(steps,"units") )

        # 第1階層ボタン
        opt          = dict(bg="#444444", fg="#FFFFFF", font=(MUI,10), W=8)
        self.icn_gui = ImageTk.PhotoImage(Image.open(ICON_GUI  ).resize((40,40)))
        self.icn_srh = ImageTk.PhotoImage(Image.open(ICON_SERCH).resize((40,40)))

        bt_ui  = cBtn(fr_cats, text="ＵＩ",    **opt, Com=lambda:self.on_select_cat("UI")     )
        bt_imp = cBtn(fr_cats, text="Import",  **opt, Com=lambda:self.on_select_cat("Import") )
        bt_chk = cBtn(fr_cats, text="Checker", **opt, Com=lambda:self.on_select_cat("Checker"))
        bt_gui = cBtn(fr_cats, image=self.icn_gui, bd=0, Com=lambda:self.on_launch(BR_GUI_PATH))
        bt_srh = cBtn(fr_cats, image=self.icn_srh, bd=0, Com=lambda:self.on_launch(SERCH_PATH))

        bt_ui._grid( R=0, C=0, px=(6, 6), Stk="we")
        bt_imp._grid(R=0, C=1, px=(0, 6), Stk="we")
        bt_chk._grid(R=0, C=2, px=(0,10), Stk="we")
        bt_gui._grid(R=0, C=3, px=(0,18), Stk="we")
        bt_srh._grid(R=0, C=4, px=(0, 5), Stk="we")

        # アクションボタン
        opt1 = dict(font=(MUI,10), bg="#555555", fg="#FFFFFF")
        opt2 = dict(font=(MUI,10),               fg="#000000")
        opt3 = dict(font=(MUI, 8),               fg="#000000")

        bt_edit = cBtn(fr_acts, W=7, text="編 集",  **opt1, Com=self.on_edit)
        bt_bkup = cBtn(fr_acts, W=8, text="BackUp", **opt1, Com=self.on_backup)
        bt_exec = cBtn(fr_acts, W=8, text="実 行",  **opt2, bg="#AACCFF", Com=self.on_execute)
        bt_upd  = cBtn( fr_acts, W=8, text="日時 更新", **opt3, bg="#66CC99",
                         Com=lambda:self.on_launch(DAILY_PATH, aug=" --days 3", cmd=True) )
        bt_cmt  = cBtn( fr_acts, W=7, text="Commit", **opt2, bg="#66CC99",
                         Com=lambda:self.on_launch(BAT_COMMIT, cmd=True) )

        bt_edit._grid(R=0, C=0, px=3,     py=(4,0))
        bt_bkup._grid(R=0, C=1, px=2,     py=(4,0))
        bt_exec._grid(R=0, C=2, px=2,     py=(4,0))
        bt_upd._grid( R=0, C=3, px=(5.0), py=(3,0))
        bt_cmt._grid( R=0, C=4, px=0,     py=(3,0))

        self.cat_buttons = {"Checker":bt_chk, "Import":bt_imp, "UI":bt_ui}
        self.cat_normal_color = "#444444"
        self.cat_active_color = SELCOL

    #-------------------------------------------------------
    def input_today(self):

        for w in self.arg_widgets:
            if w["type"] == "option":
                if w["var"] and w["var"].get():
                    i = len(w["entry"].get())
                    w["entry"].delete(0, i+1)
                    w["entry"].insert(0, today_iso())

    #-------------------------------------------------------
    def on_select_cat(self, cat):

        self.active_category = cat
        for key, btn in self.cat_buttons.items():
            if key == cat:
                btn.config(bg= self.cat_active_color, fg="#000000")
            else:
                btn.config(bg= self.cat_normal_color, fg="#FFFFFF")

        subcats = sorted( [r for r in self.file_map if r["category"] == cat],
                                                  key=lambda r:int(r["order1"]) )
        subcats = list(dict.fromkeys(r["subcat"] for r in subcats))
        self.list_subcat.delete(0, "end")

        for s in subcats:
            self.list_subcat.insert("end", f"  {s}")

        self.list_files.delete(0, "end")
        self.lb_active.config(text= "")
        self.active_subcat        = None
        self.active_file          = None
        self.current_file_records = []
        self.active_record        = None
        self.clear_args()

    #-------------------------------------------------------
    def on_select_subcat(self, event=None):

        if not self.active_category: return

        sel = self.list_subcat.curselection()

        if not sel: return

        subcat_text        = self.list_subcat.get(sel[0]).strip()
        self.active_subcat = subcat_text
        files = [ r for r in self.file_map if r["category"] == self.active_category and
                                              r["subcat"  ] == subcat_text               ]

        self.current_file_records = files
        self.list_files.delete(0, "end")

        for rec in files:
            self.list_files.insert("end",f"  {rec['file_name']}")

        self.lb_active.config(text= "")
        self.active_file   = None
        self.active_record = None 
        self.clear_args()

    #-------------------------------------------------------
    def on_select_file(self, event=None):

        sel = self.list_files.curselection()
        if not sel: return

        idx = sel[0]
        if not (0 <= idx < len(self.current_file_records)): return

        record             = self.current_file_records[idx]
        fname              = record["file_name"].strip()
        self.active_record = record
        self.active_file   = fname

        self.lb_active.config(text= fname)
        self.display_args(fname)

    #-------------------------------------------------------
    def clear_args(self):

        for w in self.fr_arglist.winfo_children(): w.destroy()
        self.arg_widgets.clear()

    #-------------------------------------------------------
    def display_args(self, filename):

        self.clear_args()
        args = self.args_table.get(filename, [])
        if not args:
            lbl = cLbl(self.fr_arglist, text="(no arguments)", bg="#333333", fg="#888888")
            lbl.pack(anchor="w", padx=4, pady=2)
            return

        for arg, required in args:
            rowf = cFr(self.fr_arglist, bg="#333333")
            rowf.pack(fill="x", pady=2)
            rowf.grid_columnconfigure(0, minsize= 40)
            rowf.grid_columnconfigure(1, minsize=150)
            rowf.grid_columnconfigure(2, minsize=150)

            var_chk = None
            if arg.startswith("--"):
                var_chk = tk.BooleanVar(value= bool(required))
                chk     = tk.Checkbutton( rowf,   variable=var_chk,
                                                        bg="#333333",
                                          activebackground="#333333",
                                               selectcolor="#333333"  )
                chk.grid(row=0, column=0, sticky="w")
            else:
                cLbl(rowf, text="", bg="#333333", W=2)._grid(R=0, C=0)

            lbl = cLbl( rowf, text=arg or "(positional)", Anc="w",
                            font=(MUI,11), bg="#333333", fg="#FFFFFF"     )
            ent = cEnt(rowf, Insbg="#FFFFFF", W=14, bg="#222222", fg="#FFFFFF")

            if required: lbl.config(fg="#FF6666")

            lbl._grid(R=0, C=1, Stk="w", px=(4,6))
            ent._grid(R=0, C=2, Stk="w", px=(4,0))

            self.arg_widgets.append({
                "type":"option" if arg.startswith("--") else "positional",
                "name":arg, "required":required, "var":var_chk, "entry":ent } )

    #-------------------------------------------------------
    def on_launch(self, path:str, aug:str="", cmd:bool=False):

        if not path.exists():
            self.show_msg("Error", f"{path} が存在しません。")
            return

        if cmd:
            if str(path)[-3:] == ".py":
                subprocess.Popen(["cmd.exe", "/c", "python " + str(path) + aug])
            else:
                subprocess.Popen(["cmd.exe", "/c", str(path) + aug])
        else:
            subprocess.Popen([sys.executable, str(path) + aug], shell=True)

    #-------------------------------------------------------
    def on_execute(self):

        if not self.active_record:
            self.show_msg("Info", "ファイルが選択されていません。"); return

        _path = Path(self.active_record["path"]) 
        if not _path.exists():
            self.show_msg("Error", f"{_path} が存在しません。"); return

        args = []
        for w in self.arg_widgets:
            val = w["entry"].get().strip()
            if w["type"] == "option":
                if w["var"] and w["var"].get():
                    args.append(w["name"])
                    if val: args.append(val)
            else: 
                if val: args.append(val)

        cmdline = ["start", f'"{self.active_file}"', "cmd", "/K", "python", f'"{_path}"'] + args

        try: subprocess.Popen(" ".join(cmdline), shell=True)
        except Exception as e:
            self.show_msg("Error", f"実行に失敗しました:\n{e}")

    #-------------------------------------------------------
    def on_edit(self):

        if not self.active_record:
            self.show_msg("Info", "ファイルが選択されていません。"); return

        path = Path(self.active_record["path"])
        if not path.exists():
            self.show_msg("Error", f"{path} が存在しません。"); return
        if not Path(TERAPAD_PATH).exists():
            self.show_msg("Error", "TeraPad が見つかりません。"); return

        subprocess.Popen([TERAPAD_PATH, str(path)], shell= True)

    #-------------------------------------------------------
    def on_backup(self):

        if not self.active_record:
            self.show_msg("Info", "バックアップ対象が選択されていません。"); return
        src = Path(self.active_record["path"])
        if not src.exists():
            self.show_msg("Error", f"ソースが存在しません:\n{src}"); return

        category = self.active_category or record.get("category") or "Unknown"
        subcat   = self.active_subcat   or record.get("subcat")   or "Unknown" 
        today    = dt.now().strftime("%Y%m%d")
        dst_dir  = BACKUP_ROOT / category / subcat / src.stem
        dst_dir.mkdir(parents= True, exist_ok= True)

        base_name = f"{today}{src.name}"
        dst_file  = dst_dir / base_name
        counter   = 2

        while dst_file.exists():
            stem, ext = os.path.splitext(base_name)
            dst_file  = dst_dir / f"{stem}({counter}){ext}"
            counter  += 1

        try:
            shutil.copy2(src, dst_file)
            self.show_msg("完了", f"バックアップ完了:\n{dst_file}")
        except Exception as e:
            self.show_msg("Error", f"バックアップ失敗:\n{e}")

    #-------------------------------------------------------
    def _is_true(self, v:str) -> bool:

        s = (v or "").strip().lower()
        return s in {"1","true","t","yes","y","on","?","?"}

    #-------------------------------------------------------
    def on_uploads(self):

        try: UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            self.show_msg("Error", f"UPLOAD_DIR作成に失敗:\n{UPLOAD_DIR}\n{e}")
            return

        copied  = 0
        skipped = []
        errors  = []

        for r in self.file_map:
            flag = r.get("upload")
            if not self._is_true(flag): continue

            src = Path((r.get("path") or "").strip())
            if not src or not src.exists() or src.is_dir():
                skipped.append(r.get("file_name") or str(src))
                continue

            dst = UPLOAD_DIR / src.name
            try:
                if dst.exists():
                    try             : dst.unlink()
                    except Exception: pass

                shutil.copy2(src, dst)
                copied += 1
            except Exception as e: errors.append(f"{src.name}: {e}")

        msg = f"集約完了：{copied} 件コピー"
        if skipped:
            msg += f"\nスキップ：{len(skipped)} 件（存在しない/ディレクトリ）"
        if errors:
            msg += f"\nエラー：{len(errors)} 件"
        self.show_msg("Info", msg)

        if errors:
            self.show_msg("warn", "エラー詳細：\n" + "\n".join(errors[:10]),
                          title="一部失敗", width=520)

        try:
            UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            self.show_msg("Error", f"UPLOAD_DIR作成に失敗:\n{UPLOAD_DIR}\n{e}")
            return

        open_explr(str(UPLOAD_DIR), 1760, 647, 800, 700)

    # ---------------- 固定位置ユーザーダイアログ --------------------
    def show_msg( self, kind:str, text:str, title:str= "",
                     x_ofs:int=60, y_ofs:int=60, width:int=420 ):

        self.update_idletasks()
        x = self.winfo_rootx() +int(x_ofs)
        y = self.winfo_rooty() +int(y_ofs)

        if kind == "error":
            ttl = title or "Error"
            fg  = "#FF6666"
        elif kind == "warn":
            ttl = title or "Warning"
            fg  = "#FFCC66"
        else:
            ttl = title or "Info"
            fg  = "#AACCFF"

        dlg = tk.Toplevel(self)
        dlg.title(ttl)
        dlg.configure(bg="#333333")
        dlg.geometry(f"+{x}+{y}")
        dlg.resizable(False, False)
        dlg.transient(self)
        dlg.attributes("-topmost", True)
        dlg.grab_set()

        wrap = max(200, int(width))
        frm  = cFr(dlg, bg="#333333")
        frm.pack(padx=16, pady=14)

        lbl_t = cLbl(frm, text=ttl,  bg="#333333", fg=fg, Anc="w", font=(MUI,13,BD) )
        lbl_m = cLbl(frm, text=text, bg="#333333", fg="#FFFFFF", Anc="w",
                                    font=(MUI,12), Jst="left", Wrap=wrap )
        btn   = cBtn(frm, text="OK", W=9, bg="#555555", fg="#FFFFFF", Com=dlg.destroy )

        lbl_t.pack(fill="x", pady=(0, 6))
        lbl_m.pack(fill="x", pady=(0,10))
        btn.pack(anchor="e")
        btn.focus_set()

        dlg.bind("<Return>", lambda e:dlg.destroy())
        dlg.bind("<Escape>", lambda e:dlg.destroy())

        dlg.wait_window(dlg)

    #-------------------------------------------------------
    def _bind_hover_wheel(self, hover_widget, target_widget, scroll_cmd):
        #-----------
        def on_wheel(event):
            steps = int(-1 * (event.delta / 120))
            if steps == 0:
                steps = -1 if event.delta > 0 else 1
            scroll_cmd(steps)
            return "break"
        #-----------
        def bind_tree(w):
            w.bind("<MouseWheel>", on_wheel, add="+")
            for child in w.winfo_children():
                bind_tree(child)
        #-----------
        def on_enter(event):
            bind_tree(hover_widget)
            if target_widget is not hover_widget:
                bind_tree(target_widget)
        #-----------
        def on_leave(event):
            #------------
            def unbind_tree(w):
                try:
                    w.unbind("<MouseWheel>")
                except tk.TclError:
                    pass
                for child in w.winfo_children():
                    unbind_tree(child)
            #------------
            x, y = hover_widget.winfo_pointerxy()
            px = x - hover_widget.winfo_rootx()
            py = y - hover_widget.winfo_rooty()
            if not (0 <= px < hover_widget.winfo_width() and 0 <= py < hover_widget.winfo_height()):
                unbind_tree(hover_widget)
                if target_widget is not hover_widget:
                    unbind_tree(target_widget)
        #-----------
        hover_widget.bind("<Enter>", on_enter, add="+")
        hover_widget.bind("<Leave>", on_leave, add="+")

# ==============================================================================
def open_explr(path:str, left=50, top=50, width=1000, height=700):

    target_path = os.path.abspath(path).lower()
    shell       = win32com.client.Dispatch("Shell.Application")
    
    os.startfile(target_path)

    hwnd = 0

    for _ in range(40):
        time.sleep(0.01)
        for window in shell.Windows():
            try:
                folder_path = window.Document.Folder.Self.Path.lower()
                if folder_path == target_path:
                    hwnd = window.HWND
                    break
            except Exception:
                continue
        if hwnd:
            break

    if hwnd:
        user32 = ctypes.windll.user32
        user32.SetWindowPos(hwnd, 0, left, top, width, height, 0x0014)
        user32.ShowWindow(hwnd, 1)

# ==============================================================================
if __name__ == "__main__":
    app = FileManagementGUI()
    app.mainloop()
