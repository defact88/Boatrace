# -*- coding: utf-8 -*-
# C:\boatrace\UI\Updata\ETL_get_payouts_data.py

import argparse, time, os, sys
import Dal as dal
from datetime    import datetime as dt, date, timedelta, timezone

from get_payouts import upsert_payouts
import ETL_K_results

VENUES = [ "", "桐  生", "戸  田", "江戸川", "平和島", "多摩川", "浜名湖", "蒲  郡", "常  滑",
               "  津  ", "三  国", "びわこ", "住之江", "尼  崎", "鳴  門", "丸  亀", "児  島",
               "宮  島", "徳  山", "下  関", "若  松", "芦  屋", "福  岡", "唐  津", "大  村"  ]

# ===========  共通ヘルパー  ===========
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
def days_ago(d:str, range:int)-> str:

    d = to_date(d)

    return to_str(d -timedelta(days=range))

#-----------------------------
def days_pass(d:str, range:int)-> str:

    d = to_date(d)

    return to_str(d +timedelta(days=range))

#=====================================================================
def get_target_races(d_iso:str, venue_id:int|None, race_no:int|None) -> list:

    params = [v for v in (d_iso, venue_id, race_no) if v != None]

    sql = """
        SELECT venue_id, race_no
          FROM Races
         WHERE date    = ?
           AND status != 'cancelled'
        """

    sql += " AND venue_id = ?" if venue_id else ""
    sql += " AND race_no  = ?" if race_no  else ""
    sql += " ORDER BY venue_id, race_no"

    return dal.fetch_all(sql, tuple(params))

#-------------------------------------------------
def exists_payouts(d_iso:str, venue_id:int, race_no:int) -> bool:

    rows = dal.fetch_all("""
        SELECT COUNT(*) AS cnt
          FROM Payouts
         WHERE date     =?
           AND venue_id =?
           AND race_no  =?
      GROUP BY date
    """,
    (d_iso, venue_id, race_no))

    for r in rows:
        if r["cnt"] >= 1:
            return True

    return False

#-------------------------------------------------
def delete_existing_payouts(d_iso:str, venue_id:int, race_no:int):

    dal.execute("""
        DELETE
          FROM Payouts
         WHERE date     =?
           AND venue_id =?
           AND race_no  =?
    """,
    (d_iso, venue_id, race_no))

#-------------------------------------------------
def check_data(date_from, date_to, venue_id, race_no):

    current_d = date_from
    while current_d <= date_to:
        target_races = get_target_races(current_d, venue_id, race_no)
        if not target_races:
            print( f"  [{current_d}] : No Race data")
            current_d = days_pass(current_d, 1)
            continue
        shortage = []
        for row in target_races:
            v_id = row["venue_id"]
            r_no = row["race_no"]
            cnt  = 0

            rows = dal.fetch_all("""
                SELECT COUNT(*) AS cnt
                  FROM Payouts
                 WHERE date     =?
                   AND venue_id =?
                   AND race_no  =?
              GROUP BY date
            """,
            (current_d, v_id, r_no) )

            for r in rows: cnt += r["cnt"]
            if cnt == 0: shortage.append((current_d, v_id, r_no))
        if shortage:
            for row in shortage:
                print(f"  {row[0]} : [{row[1]}] {VENUES[int(row[1])]} {row[2]:2}R - No data")
        else:
            print( f"  {current_d} : Data completed")
        current_d = days_pass(current_d, 1)

    sys.exit()

#=====================================================================
def main( date_from:str, date_to:str, venue:int=None, race:int=None,
          html:bool=False, check:bool=False, overwrite:bool=False, quiet_mode:bool=False ):

    if check:
        check_data(date_from, date_to, venue, race)

    if html:
        ETL_K_results.run_ETL( date_from, date_to, overwrite=overwrite, payouts_only=True,
                               venue_id=venue, race_no=race )
        return

    current_d = date_from
    while current_d <= date_to:

        print(f"\n{'='*50}\n [payouts_data] {current_d}\n{'='*50}")

        if not quiet_mode:
            print(f"\n[{current_d}] 対象レースの確認中...")
        target_races = get_target_races(current_d, venue, race)

        if not target_races:
            print(f"  -> 対象レースが見つかりません。")
            days_pass(current_date, 1)
            continue

        for row in target_races:
            venue_id = row["venue_id"]
            race_no  = row["race_no"]

            exists = exists_payouts(current_d, venue_id, race_no)

            if exists:
                if not overwrite:
                    if not quiet_mode:
                        print( f"  [{current_d} {VENUES[int(venue_id)]} {race_no:2d}R] "
                               f"既存データあり スキップ。"                             )
                    continue
                else:
                    if not quiet_mode:
                        print( f"  [{current_d} {VENUES[int(venue_id)]} {race_no:2d}R] "
                               f"既存データ削除 上書き更新します。"                     )

                    delete_existing_payouts(current_d, venue_id, race_no)

            else:
                if not quiet_mode:
                    print( f"  [{current_d} {VENUES[int(venue_id)]} {race_no:2d}R] "
                           f"既存データ無し 取得開始..."                             )

            try:
                data = upsert_payouts(current_d, venue_id, race_no)

                if not quiet_mode:
                    if data < 1:
                        print(f"    [WARN] データ取得失敗")
                    else:
                        print(f"    -> 取得完了") 

                time.sleep(1.0)

            except Exception as e:
                print(f"    [Error] 処理中に例外発生: {e}")

        current_d = days_pass(current_d, 1)

#=====================================================================
def parse_args(argv=None):

    p = argparse.ArgumentParser()
    p.add_argument("--date",      required=False, help="指定日 (YYYY-MM-DD)")
    p.add_argument("--date_from", required=False, help="開始日 (YYYY-MM-DD)")
    p.add_argument("--date_to",   required=False, help="終了日 (YYYY-MM-DD)")
    p.add_argument("--venue",     required=False, help="場(venue_id)指定")
    p.add_argument("--race",      required=False, help="レース(race_no)指定")
    p.add_argument("--from_html", action="store_true", help="公式ページHTMLから取得")
    p.add_argument("--check",     action="store_true", help="既存データ状況を検査")
    p.add_argument("--overwrite", action="store_true", help="既存データを上書き")
    args = p.parse_args(argv)

    if args.date and (args.date_from or args.date_to):
        print("date / (date_from , date_to) 両方の指定はできません")
        raise SystemExit()
    if (args.date_from and not args.date_to) or (args.date_to and not args.date_from):
        print("(date_from , date_to) を併せて指定してください")
        raise SystemExit()

    elif args.date:
        date_f = args.date
        date_t = args.date
    elif args.date_from and args.date_to:
        date_f = args.date_from
        date_t = args.date_to
    else:
        date_f = today_iso()
        date_t = today_iso()

    main(date_f, date_t, args.venue, args.race, args.from_html, args.check, args.overwrite)

#=====================================================================
if __name__ == "__main__":
    sys.exit(parse_args())