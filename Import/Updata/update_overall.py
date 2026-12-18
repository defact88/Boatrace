# -*- coding: utf-8 -*-
# C:\boatrace\Import\update_overall.py

from __future__ import annotations
from pathlib    import Path
from datetime   import datetime as dt, date, timedelta, timezone
import argparse, sys, json

from queries import Query
import Dal as dal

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

#===========================================================
def update_daily_overall(date_iso:str, overwrite:bool=False):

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

#---------------------------------------------------------------------
def main(date_f:str, date_t:str, overwrite:bool=False):

    curr_date = date_f
    while curr_date <= date_t:

        update_daily_overall(curr_date, overwrite)

        curr_date = days_pass(curr_date, 1)
#---------------------------------------
def parse_args(argv=None):

    ap = argparse.ArgumentParser()
    ap.add_argument("--date",         help="対象日(YYYY-MM-DD)")
    ap.add_argument("--date_from",    help="期間開始(YYYY-MM-DD)")
    ap.add_argument("--date_to",      help="期間終了(YYYY-MM-DD)")
    ap.add_argument("--overwrite", action="store_true")
    ap.add_argument("--check",     action="store_true")
    args = ap.parse_args(argv)

    if args.date and (args.date_from or args.date_to):
        print("select [date] or [date_from, date_to]")
        raise SystemExit(2)

    if (args.date_from and not args.date_to) or (args.date_to and not args.date_from):
        print("select both [date_from] and [date_to]")
        raise SystemExit(2)

    if args.date:
        date_f, date_t = args.date, args.date
    elif args.date_from and args.date_to:
        date_f, date_t = args.date_from, args.date_to
    else:
        date_f, date_t = today_iso(), today_iso()

    main(date_f, date_t, args.overwrite)

#---------------------------------------
if __name__ == "__main__":
    sys.exit(parse_args())