# -*- coding: utf-8 -*-
# C:\boatrace\Import\daily_update.py

from __future__ import annotations
from pathlib    import Path
from datetime   import datetime as dt, date, timedelta, timezone
import argparse, subprocess, sys, json

from update_FLstate import update_FLstate
import ETL_odds_data, ETL_Before_info, ETL_K_results, ETL_payouts_data, import_B_txt, get_player_schedule
from queries import Query
import Dal as dal

BASE      = Path(r"C:\boatrace")
LOG_PATH  = Path(r"C:\boatrace\Archive\logs\daily_update")
BFR_PATH  = Path(r"C:\boatrace\Import\Updata\ETL_Before_info.py")
ODDS_PATH = Path(r"C:\boatrace\Import\Updata\ETL_odds_data.py")
PAY_PATH  = Path(r"C:\boatrace\Import\Updata\ETL_payouts_data.py")
SCH_PATH  = Path(r"C:\boatrace\Import\Updata\get_player_schedule.py")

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

#-----------------------------
def days_ago(d:str, range:int)-> str:

    d = to_date(d)

    return to_str(d -timedelta(days=range))

#-----------------------------
def days_pass(d:str, range:int):

    d = to_date(d)

    return to_str(d +timedelta(days=range))

#-----------------------------------------------------------
def ensure_programs(d:date):

    row = dal.fetch_one("""
              SELECT COUNT(1)
                FROM Race_programs
               WHERE date=?
              """ ,
              (d,) )

    return True if row[0] else False

#-----------------------------------------------------------
def call_K(d_iso:str, background:bool=False):

    if background:
        file_name = f"K_txt_{d_iso}.log"
        log       = LOG_PATH / "K_txt" / file_name
        log.parent.mkdir(parents=True, exist_ok=True)
        log_file = open(log, "w", encoding="utf-8")

        sys.stdout = log_file
        sys.stderr = log_file

        argv = ["--date_from", d_iso, "--date_to", d_iso, "--external", "--overwrite"]

    ETL_K_results.main(d_iso, d_iso, external=True, overwrite=True)

#-----------------------------------------------------------
def call_B(d_iso:str, overwrite:bool=False, background:bool=False):

    if background:
        file_name = f"B_txt_{d_iso}.log"
        log       = LOG_PATH / "B_txt" / file_name
        log.parent.mkdir(parents=True, exist_ok=True)
        log_file  = open(log, "w", encoding="utf-8")

        sys.stdout = log_file
        sys.stderr = log_file

    argv = ["--date", d_iso]

    if overwrite:
        argv.append("--overwrite")

    import_B_txt.main(argv)

#-----------------------------------------------------------
def run_background(date_f:str, date_t:str):

    for prc, _path in ( ("Bfr_info", BFR_PATH),  (   "odds", ODDS_PATH),
                        ("payouts",  PAY_PATH),  ("schedule", SCH_PATH) ):

        d    = f"{date_f}" if date_f == date_t else f"{date_f} - {date_t}"
        file = f"{prc}_{d}.log"
        log  = LOG_PATH / prc / file

        log.parent.mkdir(parents=True, exist_ok=True)

        argv = ["--date_from", date_f, "--date_to", date_t,]

        startupinfo             = subprocess.STARTUPINFO()
        startupinfo.dwFlags    |= subprocess.STARTF_USESHOWWINDOW
        startupinfo.wShowWindow = 0 

        with open(log, "w", encoding="utf-8") as log_file:
            cmd = [sys.executable, str(_path),]
            cmd.append(argv)
            opt = dict( creationflags= subprocess.CREATE_NO_WINDOW,
                               stdout= log_file,
                               stderr= log_file,
                                stdin= subprocess.DEVNULL,
                                  cwd= str(BASE),                    )
            try:
                proc = subprocess.Popen(cmd, **opt)

            except subprocess.TimeoutExpired:
                proc.terminate()
                proc.wait(timeout=3)
                print("Terminated by stop request")
            except Exception as e:
                print(str(e))

#-----------------------------------------------------------
def update_overall(date_iso:str, overwrite:bool=False):

    date_f = days_ago(date_iso, 270)
    date_t = date_iso
    data1  = Query( date_f, date_t, q_results=True, exclude_rookie=[True,False]
                   )._pack(by_course=True)
    data2  = Query( date_f, date_t, q_results=True, exclude_rookie=[True,False], exclude_venue=3
                   )._pack(by_course=True)
    data3  = Query( date_f, date_t, q_results=True, exclude_rookie=[True,False],
                    exclude_venue=3, grade=(2,3,4,5)
                   )._pack(by_course=True)
    json1  = json.dumps(data1, ensure_ascii=False)
    json2  = json.dumps(data2, ensure_ascii=False)
    json3  = json.dumps(data3, ensure_ascii=False)

    sql = "REPLACE" if overwrite else "IGNORE"

    try:
        dal.execute(f"""
                INSERT OR {sql}
                          INTO Daily_Overall(date, all_venue, excld_edo, excld_gen)
                        VALUES (?, ?, ?, ?)
                    """,
                    (date_iso, json1, json2, json3) )

        print(f" [Daily_Overall] {date_iso} created.")

    except Exception as e:
        print(str(e))

#===============================================================================
def main():

    p = argparse.ArgumentParser()
    p.add_argument("--date",       type=str,            help="対象日(yyyy)")
    p.add_argument("--date_from",  type=str,            help="開始日(YYYY-MM-DD)")
    p.add_argument("--date_to",    type=str,            help="終了日(YYYY-MM-DD)")
    p.add_argument("--days",       type=int,            help="直近n日間不足日補填")
    p.add_argument("--overwrite",  action="store_true", help="上書きﾓｰﾄﾞ")
    p.add_argument("--background", action="store_true", help="BGモード")
    args  = p.parse_args()

    if args.date and (args.date_from or args.date_to):
        print("date / (date_from , date_to) 両方の指定はできません")
        raise SystemExit(2)
    if (args.date_from and not args.date_to) or (args.date_to and not args.date_from):
        print("(date_from , date_to) を併せて指定してください")
        raise SystemExit(2)

    if args.days:
        date_f = days_ago(today_iso(), args.days)
        date_t = today_iso()
    elif args.date:
        date_f = args.date
        date_t = args.date
    elif args.date_from and args.date_to:
        date_f = args.date_from
        date_t = args.date_to
    else:
        date_f = today_iso()
        date_t = today_iso()

    d = date_f
    while d <= date_t:
        print(f"【{d}】 daily update...")
        if not args.overwrite and ensure_programs(d):
            print(f" [B_file] already imported \n")
        else:
            call_B(d, args.overwrite, args.background)
        call_K(yesterday(d), args.background)

        update_overall(d, args.overwrite)
        d = days_pass(d, 1)

    if args.background:
        run_background(yesterday(date_f), yesterday(date_t))
    else:
        date_f, date_t = yesterday(date_f), yesterday(date_t)
        ETL_Before_info.main(date_f, date_t)
        ETL_odds_data.main(date_f, date_t, quiet_mode=args.background)
        #ETL_payouts_data.main(date_f, date_t, quiet_mode=True)

    update_FLstate()
    get_player_schedule.get_schedule(registed_players=True)

    sys.exit(0)

#-------------------------------------------------------------------------------
if __name__ == "__main__":
    sys.exit(main())
