# -*- coding: utf-8 -*-
# C:\boatrace\UI\Helpers\ev_scanner.py

import Dal as dal
from datetime import datetime as dt, date
import sqlite3

BET_TYPES_PERSISTED        = ("3T", "3F", "2T", "2F", "KK", "TT", "FF")
FULL_SNAPSHOT_INTERVAL_SEC = 300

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

#=====================================================================
class ProbabilityProvider:
    """
    ①(予測エンジン)の出力を提供するインターフェース。
      現時点では未実装のため、常に空dictを返す
    ①が完成したら、このクラスを継承した実装に差し替えるだけで
      evaluate_ev 側のコードは変更不要。
    """
    def get_probabilities(self, d:date, venue_id:int, race_no:int, bet_type:str) -> dict:
        """
        戻り値: {(boat1,boat2,boat3 or boat1,boat2):predicted_probability, ...}
        該当データが無ければ空dict
        """
        return {}

#-----------------------------------------------------------
def evaluate_ev( data:dict, d:date, venue_id:int, race_no:int,
                 prob_provider:ProbabilityProvider, ev_threshold=0.0 ):

    """
    data          : scraper_odds.fetch_all_odds()の戻り値(生データ)
    prob_provider : ①の確率供給元
    ev_threshold  : スカラー、または {bet_type:閾値} の辞書
    戻り値        : [(bet_type, key, predicted_prob, odds, ev), ...]
    """

    get_th = ( (lambda bt:ev_threshold.get(bt, 0.0)) if isinstance(ev_threshold, dict)
                                                     else (lambda bt:ev_threshold)     )
    hits   = []

    for bet_type in BET_TYPES_PERSISTED:
        probs = prob_provider.get_probabilities(d, venue_id, race_no, bet_type)
        if not probs: continue   # ①未実装の為常に空

        threshold = get_th(bet_type)

        for key, raw in data.get(bet_type, {}).items():
            odds, raw_odds = _parse_odds_value(raw)
            if not odds or odds == "K": continue

            p = probs.get(key)
            if p is None: continue

            ev = p *odds -1.0
            if ev >= threshold:
                hits.append((bet_type, key, p, odds, ev))

    return hits

#-----------------------------------------------------------
def _build_race_id(d:str, venue_id:int, race_no:int) -> int:

    ymd = to_date(d).strftime("%y%m%d")

    return int(f"{ymd}{venue_id:02d}{race_no:02d}")

#-----------------------------------------------------------
def _parse_odds_value(raw:str):

    if not raw:       return None, None
    if "欠場" in raw: return "K", "K"

    s = raw.replace(" ", "").split("-")

    try:              return float(s[0]), raw
    except Exception: return None, None

#-----------------------------------------------------------
def insert_odds_snapshot(data:dict, d:str, venue_id:int, race_no:int, hits:list):

    race_id  = _build_race_id(d, venue_id, race_no)
    date_iso = to_date(d)
    hit_keys = {(bt, key) for bt, key, *_ in hits} if hits else set()
    cnt      = 0

    with dal.transaction() as c:

        for bet_type in BET_TYPES_PERSISTED:
            bet_data = data.get(bet_type, {})
            if not bet_data:
                continue
            record = { "race_id": race_id,
                          "date": date_iso,
                      "venue_id": venue_id,
                       "race_no": race_no   }

            for key, raw in bet_data.items():
                hit              = 1 if (bet_type, key) in hit_keys else 0 # ①未実装の為 常に0
                key_list         = [key] if isinstance(key, int) else list(key)
                combo_num        = "".join(str(x) for x in key_list)
                col_name         = f"combo_{combo_num}"
                odds, raw_odds   = _parse_odds_value(raw)
                record[col_name] = raw_odds if bet_type in ("FF", "KK") else odds

            try:
                table_name     = f"Odds_{bet_type}"
                columns        = list(record.keys())
                placeholders   = ", ".join(["?"] * len(columns))
                update_columns = columns[4:]
                update_stmt    = ", ".join([f"{col} = excluded.{col}" for col in update_columns])

                sql = f"""
                    INSERT INTO {table_name} ({', '.join(columns)}) 
                         VALUES ({placeholders})
                    ON CONFLICT(race_id) 
                     DO UPDATE SET {update_stmt};
                """

                cnt += c.execute(sql, list(record.values())).rowcount
            except Exception as e:
                return 2, str(e)

    if cnt == 7: return 0, cnt
    else:        return 1, cnt

