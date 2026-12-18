# -*- coding: utf-8 -*-
# C:\boatrace\Import\ETL_k_results.py

from pathlib   import Path
from datetime  import datetime as dt, date, timedelta
from typing    import List, Optional, Dict, Set, Iterable
from lhafile   import lhafile
from curl_cffi import requests
import argparse, sys, re, sqlite3, shutil, random, time, os
# ----------------- 外部依存 ---------------------
from parse_and_upsert    import upsert_Races, upsert_Race_entries, upsert_Payouts_from_K
from upsert_Grade        import upsert_Grade
import Dal as dal

# ------------------- パス -----------------------
BASE           = Path(r"C:\boatrace")
DIR_DL         = BASE / r"INBOX\DL\K"
DIR_INBOX      = BASE / r"INBOX\K"
DIR_ARC        = BASE / r"Archive\K"
DIR_ESCAPE_TXT = BASE / r"Archive\Escape\TXT"
DIR_ESCAPE_DL  = BASE / r"Archive\Escape\DL"
DB_PATH        = BASE / "boatrace.db"

HEADERS = { "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:142.0) Gecko/20100101 Firefox/142.0",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "ja,en-US;q=0.7,en;q=0.3",
            "Upgrade-Insecure-Requests": "1",
            "Sec-Fetch-Dest": "document",
            "Sec-Fetch-Mode": "navigate",
            "Sec-Fetch-Site": "none",
            "Sec-Fetch-User": "?1",
            "Connection": "keep-alive",
          }

VENUES = [ "桐  生", "戸  田", "江戸川", "平和島", "多摩川", "浜名湖", "蒲  郡", "常  滑",
           "  津  ", "三  国", "びわこ", "住之江", "尼  崎", "鳴  門", "丸  亀", "児  島",
           "宮  島", "徳  山", "下  関", "若  松", "芦  屋", "福  岡", "唐  津", "大  村"  ]

#---------------- ユーティリティ -----------------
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
def to_range(d_f, d_t) -> str:

    return f"{to_date(d_f).strftime("%m/%d")} ～ {to_date(d_t).strftime("%m/%d")}"

# ------------------
def daterange(d0:dt, d1:dt):

    cur = d0
    while cur <= d1:
        yield cur
        cur = cur +timedelta(days=1)

#-----------------------------
def date_from_filename(name:str):

    m = re.search(r"K(\d{2})(\d{2})(\d{2})\.TXT", name, re.I)
    y2, mo, da = map(int, m.groups())

    return f"20{y2:02d}-{mo:02d}-{da:02d}"

#-----------------------------
def ask_yes_no(prompt:str) -> bool:

    try:
        ans = input(prompt).strip().lower()
        if ans in ("y", "yes"): return True
        if ans in ("n", "no"):  return False
    except: return False

#-----------------------------------------------------------
def ensure_empty_delete(path:Path, label:str, external:bool) -> bool:

    items = list(path.glob("*"))
    if not items: return True

    if external:
        [p.unlink(missing_ok=True) for p in items if p.is_file()]
        return True

    print(f"[注意] {label} に {len(items)} 件ファイルが残っています")
    ans = ask_yes_no("全削除して処理を開始しますか？ [Y/N]: ")
    if not ans:
        print("選択により実行中止しました")
        return False

    [p.unlink(missing_ok=True) for p in items if p.is_file()]

    return True

#-----------------------------------------------------------
def ensure_empty_escape(path:Path, label:str, external:bool, ) -> bool:
 
    items = list(path.glob("*"))
    if not items: return True
    #---------------
    def move_to_escape(p:Path):

        if p is DIR_INBOX: dir_esc = DIR_ESCAPE_TXT / p.name
        if p is DIR_DL:    dir_esc = DIR_ESCAPE_DL / p.name

        dst = dir_esc / p.name

        if dst.exists():
            stem, suf = dst.stem, dst.suffix
            i = 1
            while True:
                cand = dir_esc / f"{stem}_{i}{suf}"
                if not cand.exists():
                    dst = cand
                    break
                i += 1

        shutil.move(str(p), str(dst))
    # --------------
    if external:
        for p in items:
            try: move_to_escape(p)
            except Exception: pass
        return True

    print(f"[注意] {label} に {len(items)} 件ファイルが残っています")
    ans = ask_yes_no("退避フォルダへ移動して処理を開始しますか？ [Y/N]: ")

    if not ans:
        print("選択により実行中止しました")
        return False

    for p in items:
        try: move_to_escape(p)
        except Exception: pass

    return True

#-----------------------------------------------------------
def download_lzh(d:dt):

    yyyymm = d.strftime("%Y%m")
    yymmdd = d.strftime("%y%m%d")
    url    = f"http://www1.mbrace.or.jp/od2/K/{yyyymm}/k{yymmdd}.lzh"
    out    = DIR_DL / f"K{d.strftime('%y%m%d')}.lzh"

    with requests.Session(impersonate="firefox") as session:
        session.headers.update(HEADERS)
        try:
            time.sleep(random.uniform(1.1,1.5))
            res = session.get(url, timeout=15)
            if res.status_code != 200 or not res.content:
                return None

            out.write_bytes(res.content)
            print(f"     download : {url}")
            return out

        except Exception as e:
            print(f" download失敗 : {url} ({e})")

    return None

#-----------------------------------------------------------
def stage_DL_to_INBOX(files:List[Path]):

    staged:List[Path] = []

    for f in files:
        lhaf = lhafile.Lhafile(str(f))
        name = lhaf.namelist()[0]
        data = lhaf.read(name)
        out  = DIR_INBOX / Path(name).name.upper() 
        out.write_bytes(data)

        print(f"    extracted : {f.name} -> {Path(name).name.upper()}")
        staged.append(out)

    return staged

#-----------------------------------------------------------
def archive_and_cleanup(txts:List[Path]):

    for t in txts:
        dest = DIR_ARC / t.name
        try:
            if dest.exists(): dest.unlink()
            shutil.move(str(t), str(dest))
        except Exception as e: print(f"archive失敗: {t} ({e})")

    for d in (DIR_DL, DIR_INBOX):
        for p in d.glob("*"):
            try:
                if p.is_dir(): shutil.rmtree(p, ignore_errors=True)
                else: p.unlink(missing_ok=True)
            except Exception: pass

# --------------------- SQL Summary ------------------------
def current_counts(dates:Optional[Set[str]]=None) -> Dict[str,int]:

    q_dates = f"({",".join("?" for _ in dates)})" if dates else ""
    params  = tuple(sorted(dates))                if dates else ()

    races   = dal.fetch_one(f"""
                  SELECT COUNT(*)
                    FROM races
                   WHERE 1=1
                     AND date IN {q_dates}
                  """, params)[0]

    cancel  = dal.fetch_one(f"""
                  SELECT COUNT(*)
                    FROM races
                   WHERE status='cancelled'
                     AND date IN {q_dates}
                  """, params)[0]

    entries = dal.fetch_one(f"""
                  SELECT COUNT(*)
                    FROM race_entries
                   WHERE race_id IN ( SELECT race_id
                                        FROM races
                                       WHERE 1=1
                                         AND date IN {q_dates} )
                  """, params)[0]

    return {"races":races, "cancelled":cancel, "entries":entries}

#-----------------------------------------------------------
def import_K_txt( paths:Iterable[Path], overwrite:bool, payouts_only:bool=False,
                                                           v_id=None, r_no=None ) -> dict:

    RE_BLOCK = re.compile(r"(?P<vid>\d{2})KBGN(?P<body>.*?)(?:KEND)",re.S)
    total    = {"ins_r":0, "upd_r":0, "cnt_canc":0}
    cnt_f    = 0

    for path in paths:
        cnts  = {"ins_r":0, "upd_r":0, "cnt_canc":0}
        try:
            text = path.read_text(encoding="cp932")
        except UnicodeDecodeError:
            text = path.read_text(encoding="utf-8")

        _date = date_from_filename(path.name)

        if payouts_only: print(f"\n[{_date}]")

        for m in RE_BLOCK.finditer(text):
            vid   = int(m.group("vid"))
            body  =     m.group("body")
            if not payouts_only:
                meta  = upsert_Races(_date, vid, body, path.name, overwrite)
                cnt_r = meta[1]
                for key in cnts: cnts[key] += cnt_r[key]

                upsert_Race_entries(vid, body, meta[0])
                p_cnt = upsert_Payouts_from_K(vid, body, _date)
            elif (v_id and int(v_id) == vid) or not v_id:
                p_cnt = upsert_Payouts_from_K(vid, body, _date, r_no=r_no)
                print(f"[Payouts] {VENUES[vid-1]}: {p_cnt} 件 UPSERT")

        for key in total:
            total[key] += cnts[key]

        cnt_f += 1

    sums = (cnt_f, total)

    return sums

#============================== Main =================================
def parse_args(argv=None):

    ap = argparse.ArgumentParser()
    ap.add_argument("--date_from",                         help="開始日(YYYY-MM-DD)")
    ap.add_argument("--date_to",                           help="終了日(YYYY-MM-DD)")
    ap.add_argument("--overwrite",    action="store_true", help="上書きﾓｰﾄﾞ")
    ap.add_argument("--no_grade",     action="store_true", help="Skip grade upsert")
    ap.add_argument("--external",     action="store_true", help="外部実行ﾓｰﾄﾞ")
    ap.add_argument("--DL_only",      action="store_true", help="DL→展開→archiveのみ")
    ap.add_argument("--payouts_only", action="store_true", help="payouts only mode")
    args = ap.parse_args(argv)

    main( args.date_from, args.date_to,
          overwrite=args.overwrite, no_grade=args.no_grade, external=args.external,
          payouts_only=args.payouts_only, DL_only=args.DL_only                      )

#=====================================================================
def main( date_f:str, date_t:str, venue_id:int=None, race_no:int=None,
          overwrite:bool=False, no_grade:bool=False, external:bool=False,
          payouts_only:bool=False, DL_only:bool=False                     ):

    range_mode = bool(date_f and date_t)

    if range_mode:
        if not ensure_empty_escape(DIR_DL,  "Downloads", external): return 1
        if not ensure_empty_escape(DIR_INBOX, "INBOX/K", external): return 1

    total_f                = 0
    staged_txts:List[Path] = []

    if range_mode:
        try:
            d0 = to_date(date_f)
            d1 = to_date(date_t)
        except ValueError:
            print("日付は YYYY-MM-DD で指定してください"); return 2
        if d1 < d0:
            print("終了日以前に開始日は指定できません");   return 2

        downloaded:List[Path] = []

        for d in daterange(d0, d1):
            ymd      = d.strftime("%y%m%d")
            arc_path = DIR_ARC / f"K{ymd}.TXT"
            dest     = DIR_INBOX / f"K{ymd}.TXT"
            total_f += 1

            if arc_path.exists():
                if not DL_only:
                    shutil.move(str(arc_path), str(dest))
                    print(f"use Archived : {arc_path.name}")
                    staged_txts.append(dest)
                continue

            saved = download_lzh(d)
            if saved:
                downloaded.append(saved)

        if downloaded:
            staged_txts.extend(stage_DL_to_INBOX(downloaded))

    else: staged_txts = sorted(DIR_INBOX.glob("K*.TXT"))

    if DL_only:
        if staged_txts:
            archive_and_cleanup(staged_txts)
            print( f"[INFO] --DL_only-- : DL/解凍後 Archive")
        else:
            print("[INFO] --DL_only-- : 処理対象なし")
        return 0

    target_dates:set[str] = set()

    for p in staged_txts:
        _date = date_from_filename(p.name)
        if _date: target_dates.add(_date)

    before = current_counts(target_dates if target_dates else None)

    if staged_txts:
        try:
            sums = import_K_txt(staged_txts, overwrite, payouts_only, v_id=venue_id, r_no=race_no)
        except Exception as e:
            print("[error] import_K_txt failed:", e)
            if staged_txts:
                archive_and_cleanup(staged_txts)
            raise
    else:
        sums = (0, {"ins_r":0,"upd_r":0,"cnt_canc":0})
        print("INBOX に K*.TXT がありません")

    after = current_counts(target_dates if target_dates else None)

    if staged_txts:
        archive_and_cleanup(staged_txts)

    if not payouts_only or not external:
        # ------------ サマリ --------------
        missing = total_f - sums[0]
        cnts    = sums[1]
        cancell = cnts["cnt_canc"]
        ins_r   = cnts["ins_r"]
        upd_r   = cnts["upd_r"]
        mode    = "Overwrite" if overwrite else "Normal"

        print( f"      [Inport K file] total= {total_f} (miss: {missing}) \n"
               f" [Races/Race_entries] INSERT={ins_r} / UPDATE={upd_r} (cancelled: {cancell})")
 
        # -------- グレード補填 ------------
        if not range_mode:
            dates = []
            for p in staged_txts:
                d = date_f_filename(p.name)
                if d: dates.append(d)

            date_f = min(dates) if dates else None
            date_t = max(dates) if dates else None

        years = []
        if date_f and date_t:
            y_s   = int(date_f[:4])
            y_e   = int(date_t[:4])
            years = list(range(y_s, y_e +1))
        elif date_f:
            years = [int(date_f[:4])]
        elif date_t:
            years = [int(date_t[:4])]

        if not no_grade:
            print( f"")
            for y in years:
                print( f" [upsert_Grade] {y}/ {to_range(date_f, date_t)}" )
                upsert_Grade( y, date_from=date_f, date_to=date_t,
                               overwrite=overwrite, quiet_mode=external)
        else:
            print("[INFO] -- no_grade -- :skipping grade upsert. \n")

    return 0

# ==============================================================================
if __name__ == "__main__":
    sys.exit(parse_args())
