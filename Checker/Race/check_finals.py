# -*- coding: utf-8 -*-
# C:\boatrace\Checker\Race\check_finals.py

# 指定年の全ｼﾘｰｽﾞを精査し優勝戦(Races.is_final)が適正数であるかを検査

from __future__  import annotations
from datetime    import datetime as dt, date
from collections import defaultdict
from typing      import List, Tuple, Dict
from wcwidth     import wcswidth
import argparse, sqlite3, re

DB            = r"C:\boatrace\boatrace.db"
MAX_SPAN_DAYS = 9

RE_W_FINAL = re.compile(
    r"男女Ｗ|男女ダブル|男女ハーフ|Ｗ優勝戦|ダブル優勝戦|ダブル優勝|Ｗ決定戦"
    r"|オオムラグランプリ"
    r"|グランプリ／グランプリ"
    r"|チャレンジカップ／Ｇ２レディースＣＣ"
    r"|グランプリ（賞金王決定戦）／グランプリＳ"
    r"|賞金王決定戦競走"
    r"|クイーンズクライマックス", re.M                                                )

#-------------------
def conn() -> sqlite3.Connection:

    c             = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row

    return c

#--------------------
def pad(text:str, width:int) -> str:

    disp_len = wcswidth(text)

    return text + " " * max(0, width - disp_len)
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

#-------------------------------------------------------------------------------
def verify_year(year:int):

    disorder = []
    date_f   = f"{year}-01-01"
    date_t   = f"{year}-12-31"
    next_cut = f"{year+1}-01-{MAX_SPAN_DAYS:02d}"

    with conn() as c:
        total_races = c.execute("""
                          SELECT COUNT(*) AS cnt
                            FROM Races 
                           WHERE strftime('%Y', date)=?
                          """,
                          (str(year),) ).fetchall()[0]["cnt"]

        rows = c.execute("""
                   SELECT r.series_title as title,
                          r.is_final, r.status, 
                          r.venue_id, r.date, r.day_no,
                          v.venue_name as v_name
                     FROM Races r
                     JOIN venues v ON v.venue_id = r.venue_id
                    WHERE r.date BETWEEN ? AND ?
                      AND r.race_no IN (10,11,12)
                 ORDER BY r.venue_id, r.date, title, r.day_no, r.race_no
                   """,
                   (date_f, next_cut))

        buckets:Dict[Tuple[int, str, int], List[List[sqlite3.Row]]] = defaultdict(list)

        idx = 1
        prev_day_no = 0
        for row in rows:
            key    = (row["venue_id"], row["title"], idx)
            day_no = row["day_no"]
            if not buckets[key]:
                buckets[key].append([row])
                prev_day_no = day_no
                continue

            group    = buckets[key][-1]
            start_dt = dt.strptime(group[0]["date"], "%Y-%m-%d")
            curr_dt  = dt.strptime(row["date"], "%Y-%m-%d")

            if day_no < prev_day_no:
                idx += 1
                key = (row["venue_id"], row["title"], idx)
                buckets[key].append([row])
            elif (curr_dt -start_dt).days <= MAX_SPAN_DAYS:
                group.append(row)
            else:
                disorder.append(row["date"], row["v_name"], row["title"], row["day_no"])
            prev_day_no = day_no

        series_total = 0 
        ok_cnt       = 0
        ng_list:List[Tuple[str,str,str,str]] = []

        for (vid, title, _), groups in buckets.items():
            is_w_final = RE_W_FINAL.search(title)

            for g in groups:
                ok         = False
                reason     = ""
                start_date = g[0]["date"]
                end_date   = g[-1]["date"]
                v_name     = g[0]["v_name"]
                if not (date_f <= start_date <= date_t): continue

                series_total += 1
                finals = sum(1 for r in g if ( r["status"]   == "held" and
                                               r["is_final"] == 1           ) )

                if (is_w_final and finals == 2) or (not is_w_final and finals == 1):
                    ok = True
                elif is_w_final and finals == 1:
                    reason = "優勝戦不足(1)"
                elif (is_w_final and finals > 2) or (not is_w_final and finals > 1):
                    reason = f"優勝戦過多({finals})"
                elif finals == 0:
                    fin_race = [r for r in g if r["is_final"] == 1 and r["date"] == end_date]
                    if not is_w_final and fin_race and fin_race[0]["status"] == "cancelled":
                        ok = True
                    elif is_w_final and (fin_race[0] and fin_race[0]["status"] == "cancelled" and
                                         fin_race[1] and fin_race[1]["status"] == "cancelled"):
                        ok = True
                    else:
                        reason = "優勝戦不足(0)"
                if ok:
                    ok_cnt += 1
                else:
                    ng_list.append((title, v_name, f"{start_date}～{end_date}", reason))

        print(f"\n=== 優勝戦検査（開始{year}年～期間最大{MAX_SPAN_DAYS}日） ===")
        print(f"   \n対象全ﾚｰｽ数 : {total_races}")
        print(f"  対象シリーズ数 : {series_total}")
        print(f"検査OKシリーズ数 : {ok_cnt}")
        print(f"  検査NGシリーズ : {len(ng_list)} 件")
        print(f"  シリーズ不適合 : {len(disorder)} 件")
        if disorder:
            print(f"                   {disorder[0]} {disorder[1]} {disorder[2]} {disorder[3]}日目")
        if ng_list:
            print("---- NG一覧 ----")
            for title, venue, period, reason in ng_list:
                print(f"[{pad(title,50)}] [{pad(venue,6)}] [{period}] [{reason}]")

#===============================================================================
def main():

    ap = argparse.ArgumentParser(description="Racesis_finalの精査")
    ap.add_argument("--year", type=int, required=True, help="対象年(yyyy)")
    args = ap.parse_args()

    verify_year(args.year)

#-------------------------------------------------------------------------------
if __name__ == "__main__":
    main()
