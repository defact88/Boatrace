# -*- coding: utf-8 -*-
#"C:\boatrace\Import\Updata\ETL_payouts_data.py"

import sqlite3, re, argparse, sys, time
from curl_cffi import requests
import Dal as dal

URL = "https://hima2679.xsrv.jp/kyotei/ajs/tensu"

PENALTY_POINTS = { **dict.fromkeys(list("FLUWX"),   20), "x":15,
                   **dict.fromkeys(list("skubcde"), 10),
                   **dict.fromkeys(list("tr"),       2),         }

HEADERS = { "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:142.0) Gecko/20100101 Firefox/142.0",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "ja,en-US;q=0.7,en;q=0.3",
            "Upgrade-Insecure-Requests": "1",
            "Sec-Fetch-Dest": "document",
            "Sec-Fetch-Mode": "navigate",
            "Sec-Fetch-Site": "none",
            "Sec-Fetch-User": "?1",
            "Connection": "keep-alive", }

#-------------------------------------------------
def calc_penalty(code:str):

    jco   = code[37:] if len(code) > 37 else ""
    point = sum(PENALTY_POINTS.get(ch, 0) for ch in jco)
    hex   = code[21:23].strip() if len(code) >= 23 else ""

    try:
        kai = int(hex, 16) if hex else 0
    except ValueError:
        kai = 0
    if kai == 0:
        return point, None
    rate = round(point / kai, 2)

    return point, rate

#-------------------------------------------------
def fetch_penalty(url:str):

    with requests.Session(impersonate="firefox") as sess:
        sess.headers.update(HEADERS)
        res = sess.get(url, timeout=10)
        res.raise_for_status()
        text = res.content.decode("cp932")
        pattern = re.compile(r"yp\[(\d+)\]\s*=\s*'([^']*)';")
        records = []
        for p_id, code in pattern.findall(text):
            point, rate = calc_penalty(code)
            records.append((point, rate, int(p_id)))

    return records

#-------------------------------------------------
def update_penalty(records:list):

    cur = dal.executemany(
        """
        UPDATE Players
           SET penalty_point = ?,
               penalty_rate  = ?
         WHERE player_id = ?
        """,
        records,)

    return cur

#-------------------------------------------------
def update_season_data(records:list, y:int, s:int):

    rows = [(pt, rt, pid, y, s) for pt, rt, pid in records]

    cur = dal.executemany(
        """
        UPDATE Season_result
           SET penalty_point = ?,
               penalty_rate  = ?
         WHERE player_id = ?
           AND year      = ?
           AND season    = ?
        """,
        rows,)

    return cur

#-------------------------------------------------
def parse_args(argv=None):

    p = argparse.ArgumentParser()
    p.add_argument("--most_recent", action="store_true"          )
    p.add_argument("--season",      type=str, help="対象期(yyyy-1:前期 or 2:後期)")
    p.add_argument("--season_from", type=str, help="開始期(YYYY-1:前期 or 2:後期)")
    p.add_argument("--season_to",   type=str, help="終了期(YYYY-1:前期 or 2:後期)")
    args  = p.parse_args(argv)

    main(args.season, args.season_from, args.season_to, args.most_recent)

#-------------------------------------------------
def main(season:str=None, s_from:str=None, s_to:str=None, most_recent:bool=None):

    has_range = bool(s_from or s_to)
    if season and has_range:
        p.error("season と season_from/season_to は併用できません")
    if has_range and not (s_from and s_to):
        p.error("season_from と season_to は両方指定してください")
    if not most_recent and not season and not has_range:
        p.error("対象期を指定してください")

    if most_recent:
        records = fetch_penalty(URL+"2000.js")
        if not records:
            raise RuntimeError("ypエントリを取得できませんでした。")
        update_penalty(records)
        print(f"完了: {len(records)} 件処理")
        return

    elif s_from:
        year      = int(s_from.split("-")[0])
        season    = int(s_from.split("-")[1])
        year_to   = int(s_to.split("-")[0])
        season_to = int(s_to.split("-")[1])
    elif season:
        year      = int(season.split("-")[0])
        season    = int(season.split("-")[1])
        year_to   = int(season.split("-")[0])
        season_to = int(season.split("-")[1])

    while year <= year_to:
        records = fetch_penalty(f"{URL}{year}{season}.js")
        if not records:
            raise RuntimeError("ypエントリを取得できませんでした。")

        update_season_data(records, year, season)
        s = "前期" if season == 1 else "後期"
        print(f"{year}年{s}期 : {len(records)} 件処理")

        if season == 2:
            year += 1
            season = 1
        else:
            season += 1
        if year == year_to and season > season_to:
            break
        time.sleep(5)

#-------------------------------------------------
if __name__ == "__main__":
    sys.exit(parse_args())
