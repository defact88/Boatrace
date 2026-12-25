# -*- coding: utf-8 -*-
# C:\boatrace\UI\Subprocess\ETL_odds_data.py

import argparse, time, os, sys
import Dal as dal
from datetime import datetime as dt, date, timedelta, timezone

from scraper_odds import fetch_all_odds
from ev_scanner   import insert_odds_snapshot

VENUES = [ "桐  生", "戸  田", "江戸川", "平和島", "多摩川", "浜名湖", "蒲  郡", "常  滑",
           "  津  ", "三  国", "びわこ", "住之江", "尼  崎", "鳴  門", "丸  亀", "児  島",
           "宮  島", "徳  山", "下  関", "若  松", "芦  屋", "福  岡", "唐  津", "大  村"  ]

# ===========  共通ヘルパー  ===========
def today_iso() -> str:

    JST = timezone(timedelta(hours=9))
    return dt.now(JST).date().strftime("%Y-%m-%d")

#-------------------
def yesterday(x) -> date:

    if isinstance(x, date): return x -timedelta(days=1)
    if isinstance(x,  str): return to_date(x) -timedelta(days=1)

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
def days_pass(d:str, range:int) -> str:

    d = to_date(d)

    return to_str(d +timedelta(days=range))

#-----------------------------
def days_ago(d:str, range:int)-> str:

    d = to_date(d)

    return to_str(d -timedelta(days=range))

#=====================================================================
def get_target_races(d_iso:str, venue:int=None, race:int=None):

    params = [v for v in (d_iso, venue, race) if v != None]

    sql = """
        SELECT venue_id, race_no
          FROM Races
         WHERE date    = ?
           AND status != 'cancelled'
        """

    sql += " AND venue_id = ?" if venue else ""
    sql += " AND race_no  = ?" if race  else ""
    sql += " ORDER BY venue_id, race_no"

    return dal.fetch_all(sql, tuple(params))

#-------------------------------------------------
def check_odds_exists(d_iso:str, venue_id:int, race_no:int) -> bool:

    cnt = 0
    for bt in ("3T", "3F", "2T", "2F", "KK", "TT", "FF"):
        
        row = dal.fetch_one(f"""
            SELECT COUNT(*)
              FROM Odds_{bt}
             WHERE date     =?
               AND venue_id =?
               AND race_no  =?
        """,
        (d_iso, venue_id, race_no) )

        cnt += row[0] if row else 0

    if cnt == 7:
        return True

    return False
#-------------------------------------------------
def delete_existing_odds(d_iso:str, venue_id:int, race_no:int):

    for bt in ("3T", "3F", "2T", "2F", "KK", "TT", "FF"):

        dal.execute(f"""
            DELETE
              FROM Odds_{bt}
             WHERE date     =?
               AND venue_id =?
               AND race_no  =?
        """,
        (d_iso, venue_id, race_no))

#-------------------------------------------------
def main( date_f:str, date_t:str, venue:int=None, race:int=None,
                    overwrite:bool=False, quiet_mode:bool=False ):

    curr_date = date_f
    while curr_date <= date_t:

        d_str = to_date(curr_date).strftime("%Y%m%d")

        print(f"\n{'='*50}\n [ odds data  ] {curr_date}\n{'='*50}")

        target_races = get_target_races(curr_date, venue, race)
        if not target_races:
            if not quiet_mode:
                print(f"  -> 対象レースが見つかりません。")
            curr_date = days_pass(curr_date, 1)
            continue
        if quiet_mode:
            print(" 更新中...")
        for row in target_races:
            venue_id = row["venue_id"]
            race_no  = row["race_no"]

            exists = check_odds_exists(curr_date, venue_id, race_no)

            if exists:
                if not overwrite:
                    if not quiet_mode:
                        print( f" [{VENUES[int(venue_id)-1]} {race_no:02} R] "
                               f"既存データ有り -> skip"                     )
                    continue
                else:
                    if not quiet_mode:
                        print( f" [{VENUES[int(venue_id)-1]} {race_no:02} R] "
                               f"既存データ削除 上書更新...", end=""               )
                    delete_existing_odds(curr_date, venue_id, race_no)
            else:
                if not quiet_mode:
                    print( f" [{VENUES[int(venue_id)-1]} {race_no:02} R] "
                           f"既存データ無し 取得開始...", end=""                   )

            try:
                data = fetch_all_odds(d_str, venue_id, race_no)
                if data.get("error"):
                    if not quiet_mode:
                        print(f"   -> ページ取得エラー: {data['error']}")
                    continue
                res, _ = insert_odds_snapshot(data, curr_date, venue_id, race_no, hits=[])
                if not quiet_mode:
                    if res == 0:
                        print(f"   -> 取得成功 (7 bet_types)")
                    elif res == 1:
                        print(f"   -> 取得完了 [WARN](7 bet_tyoes 未満)")
                    else:
                        print(f"   -> 取得失敗 (保存対象データなし)")

                time.sleep(1.0)

            except Exception as e:
                print(f"   ->[Error] 処理中に例外発生: {e}")

        curr_date = days_pass(curr_date, 1)

#=====================================================================
def parse_args(argv=None):

    p = argparse.ArgumentParser()
    p.add_argument("--date",       type=str, help="対象日(yyyy)")
    p.add_argument("--date_from",  type=str, help="開始日(YYYY-MM-DD)")
    p.add_argument("--date_to",    type=str, help="終了日(YYYY-MM-DD)")
    p.add_argument("--days",       type=int, help="直近n日間不足日補填")
    p.add_argument("--venue",      type=int, help="場指定")
    p.add_argument("--race",       type=int, help="レース指定")
    p.add_argument("--overwrite", action="store_true", help="既存データを上書き")
    args = p.parse_args(argv)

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

    main(date_f, date_t, args.venue, args.race, args.overwrite)

#=====================================================================
if __name__ == "__main__":
    sys.exit(parse_args())