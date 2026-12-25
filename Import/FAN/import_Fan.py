# -*- coding: utf-8 -*-
# C:\boatrace\Inport\import_Fan.py

import argparse, glob, re, sqlite3, shutil, subprocess
from dataclasses import dataclass
from datetime    import datetime as dt, date
from pathlib     import Path
from typing      import Dict, List, Tuple, Optional

import Dal as dal

DB_PATH     = Path(r"C:\boatrace\boatrace.db")
INBOX_DIR   = Path(r"C:\boatrace\INBOX\Fan")
ARC_DIR     = Path(r"C:\boatrace\Archive\FAN\FAN_TXT")
LAYOUT_TXT  = Path(r"C:\boatrace\tmp\FAN\fan_data_layout.txt")
DL_IMG_PATH = Path(r"C:\boatrace\Import\FAN\DL_player_img.py")

# ========================= SQL ============================

# 変動5項目のみ差分更新: 通常モード(最新ファイル時)
PLAYER_UPDATE_DIFF_SQL = """
    UPDATE Players
       SET  age = CASE WHEN age    IS NOT :age     THEN :age       ELSE age       END,
        regions = CASE WHEN regions    <> :regions THEN :regions   ELSE regions   END,
         height = CASE WHEN height IS NOT :height  THEN :height    ELSE height    END,
         weight = CASE WHEN weight IS NOT :weight  THEN :weight    ELSE weight    END,
      class_now = CASE WHEN class_now IS NOT NULL AND class_now <> :class_now
                                                   THEN :class_now ELSE class_now END

     WHERE player_id = :player_id
       AND ( age    IS NOT :age     OR
             height IS NOT :height  OR
             weight IS NOT :weight  OR
             regions    <> :regions OR
            (class_now IS NOT NULL AND class_now <> :class_now) )
    """

# Players UPDATE: 上書きモード
PLAYER_UPDATE_ALL_SQL = """
    UPDATE Players
       SET name           = :name,
           name_kana      = :name_kana,
           sex            = :sex,
           age            = :age,
           regist_period  = :regist_period,
           regions        = COALESCE(:regions, regions),
           height         = :height,
           weight         = :weight,
           blood_type     = :blood_type,
           birthday       = :birthday,
           birthplace     = COALESCE(:birthplace, birthplace),
           class_now      = COALESCE(:class_now, class_now)

     WHERE player_id     = :player_id
    """

# Players INSERT: 新規ID
PLAYER_INSERT_SQL = """
    INSERT INTO Players( player_id,     name,       name_kana, sex,    age,
                         regist_period, regions,    height,    weight, blood_type,
                         birthday,      birthplace, flying_st, late_st, class_now, comment             
                         schedule_today, schedule_1, schedule_2, schedule_3, schedule_4 )

         VALUES( :player_id,     :name,       :name_kana, :sex,    :age, 
                 :regist_period, :regions,    :height,    :weight, :blood_type, 
                 :birthday,      :birthplace, 0, 0,       :class_now,
                  NULL, NULL, NULL, NULL, NULL                                  )
    """

# Season_result UPSERTモード
SEASON_UPSERT_SQL = """
    INSERT INTO Season_result( player_id, year,     season, class_in, starts,
                               score_ave, top2_ave, ST_ave, overall_rating    )
         VALUES( :player_id, :year,     :season, :class_in, :starts,
                 :score_ave, :top2_ave, :ST_ave, :overall_rating     )
    ON CONFLICT(player_id, year, season)
  DO UPDATE SET class_in       = excluded.class_in,
                starts         = excluded.starts,
                score_ave      = excluded.score_ave,
                top2_ave       = excluded.top2_ave,
                ST_ave         = excluded.ST_ave,
                overall_rating = excluded.overall_rating
    """

RETIRE_PLAYERS_SQL = """
    UPDATE Players
       SET retirement = 1
     WHERE COALESCE(retirement, 0) <> 1
       AND player_id NOT IN ({placeholders})
    """

REACTIVATE_PLAYERS_SQL = """
    UPDATE Players
       SET retirement = 0
     WHERE retirement = 1
       AND player_id IN ({placeholders})
    """
#-----------------------------------------------------------
@dataclass
class Summary:
    before_players:int     = 0
    after_players:int      = 0
    inserted_players:int   = 0
    updated_players:int    = 0
    inserted_season:int    = 0
    updated_season:int     = 0
    skipped_players_pk:int = 0
    warnings:List[str]     = None
    #-----------------------------------
    def __post_init__(self):
        if self.warnings is None: self.warnings = []

#-----------------------------------------------------------
def mark_retirement(ids:set[int]) -> int:

    if not ids: return 0

    sorted_ids = sorted(ids)
    size       = 900

    for i in range(0, len(sorted_ids), size):
        chunk = sorted_ids[i:i +size]
        ph    = ",".join("?" for _ in chunk)
        dal.execute(REACTIVATE_PLAYERS_SQL.format(placeholders=ph), chunk,)

    rows = dal.fetch_all("""
               SELECT player_id
                 FROM Players
                WHERE COALESCE(retirement, 0) <> 1
               """)

    targets = [int(r[0]) for r in rows if int(r[0]) not in ids]

    cnt = 0
    for i in range(0, len(targets), size):
        chunk = targets[i:i +size]
        ph    = ",".join("?" for _ in chunk)
        cur = dal.execute(RETIRE_PLAYERS_SQL.format(placeholders=ph), chunk,)

        cnt += cur

    return cnt
#-----------------------------------------------------------
def load_layout():

    names, offs = [], []
    pos         = 0

    with open(LAYOUT_TXT, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or "\t" not in line: continue

            name, wtxt = line.split("\t", 1)

            try: w = int(wtxt.strip())
            except ValueError: continue

            names.append(name.strip())
            offs.append((pos, w))

            pos += w

    if not names: raise RuntimeError("layout 読み込み失敗（空）")

    return names, offs

#-----------------------------------------------------------
def decode_line(line_bytes:bytes, names:List[str], offs:List[Tuple[int,int]]):

    out:Dict[str,str] = {}

    for name, (pos, w) in zip(names, offs):
        raw       = line_bytes[pos:pos+w]
        out[name] = raw.decode("cp932")

    return out

#-----------------------------------------------------------
def parse_birthday(era:str, yymmdd:str):

    e = era.upper()

    if re.fullmatch(r"[SHR]", e) and  re.fullmatch(r"\d{6}", yymmdd or ""):

        yy = int(yymmdd[0:2])
        mm = int(yymmdd[2:4])
        dd = int(yymmdd[4:6])

        if   e == "S": yyyy = 1925 +yy
        elif e == "H": yyyy = 1988 +yy
        else         : yyyy = 2018 +yy

        return f"{yyyy:04d}-{mm:02d}-{dd:02d}"

    return 0

#-----------------------------------------------------------
def compute_age(birthday_iso:str, asof:Optional[date]=None):

    y, m, d = map(int, birthday_iso.split("-"))
    bd      = date(y, m, d)
    today   = asof or date.today()
    a       = today.year -bd.year -((today.month, today.day) < (bd.month, bd.day))

    return max(a, 0)

#-----------------------------------------------------------
def count_players():

    row = dal.fetch_one("""
              SELECT COUNT(*)
                FROM Players
              """)[0]

    return row

#-----------------------------------------------------------
def select_player(player_id:int):

    row = dal.fetch_one("""
              SELECT *
                FROM Players
               WHERE player_id=?
              """,
              (player_id,) )

    return row

#-----------------------------------------------------------
def archive_files(paths:List[Path]):

    ARC_DIR.mkdir(parents=True, exist_ok=True)
    for src in paths:
        if not src.exists(): continue
        dst = ARC_DIR / src.name
        if dst.exists(): continue

        shutil.move(str(src), str(dst))

#-----------------------------------------------------------
def parse_player_row(obj:Dict[str,str], is_old:bool, applicable):

    sex = {1:"男", 2:"女"}

    player_id     = int(obj.get("登番").strip())
    name          = obj.get("氏名漢字").strip()
    name_kana     = obj.get("氏名カナ").strip()
    sex           = sex[int(obj.get("性別").strip())]
    regist_period = int(obj.get("登録期").strip())
    height        = int(obj.get("身長").strip())
    weight        = int(obj.get("体重").strip())
    blood_type    = obj.get("血液型").strip()
    birthday      = parse_birthday( obj.get("年号").strip(), obj.get("生年月日").strip() )
    age_val       = compute_age(birthday)
    class_now     = (obj.get("級").strip() or "B2") if applicable else None

    if is_old:
        regions    = None
        birthplace = None
    else:
        regions    = obj.get("支部").strip()
        birthplace = obj.get("出身地").strip() or ""

    return {      "player_id":player_id,
                       "name":name,
                  "name_kana":name_kana,
                        "sex":sex,
                        "age":age_val,
              "regist_period":regist_period,
                    "regions":regions,
                     "height":height,
                     "weight":weight,
                 "blood_type":blood_type,
                   "birthday":birthday,
                 "birthplace":birthplace,
                  "class_now":class_now,     }

#-----------------------------------------------------------
def parse_season_row(obj:Dict[str,str]):

    player_id = int(obj.get("登番").strip())
    year      = int(obj.get("年").strip())
    season    = int(obj.get("期").strip())
    class_in  = (obj.get("級") or "").strip() or None
    starts    = int(obj.get("出走回数").strip())
    score     = int(obj.get("勝率").strip())
    top2      = int(obj.get("複勝率").strip())
    st        = (obj.get("平均ST") or "").strip() or None
    overall   = int(obj.get("今期能力指数").strip())

    return {      "player_id":player_id,
                       "year":year,
                     "season":season,
                   "class_in":class_in,
                     "starts":starts,
                  "score_ave":score,
                   "top2_ave":top2,
                     "ST_ave":st,
             "overall_rating":overall    }

#-----------------------------------------------------------
def passed_applicable(season:int):

    ym     = f"{dt.now().year+1}-01" if season == 2 else f"{dt.now().year}-07"
    _today = dt.now().strftime("%Y-%m-%d")
    d      = f"{ym}-01"

    return bool(_today >= d)

# ----------------------------------------------------------
def get_latest_season():

    row = dal.fetch_all("""
        SELECT DISTINCT year,
               season
          FROM Season_result
      ORDER BY year DESC, season DESC
         LIMIT 2
        """)

    return (int(row[1][0]), int(row[1][1])) if row else (None, None)

#-----------------------------------------------------------
def parse_year_season(path:Path):

    m = re.search(r"fan(\d{2})(\d{2})", path.name, re.I)
    if not m: return None, None

    yy, tt = m.groups()
    year   = 2000 +int(yy)
    season = 1 if tt == "04" else 2

    return year, season

#-----------------------------------------------------------
def upsert_players_and_terms(paths:List[Path], overwrite:bool=False):

    names, offs         = load_layout()
    summ                = Summary()
    summ.before_players = count_players()
    latest_ys           = get_latest_season()
    valid_periods       = [ parse_year_season(p) for p in paths
                             if parse_year_season(p) != (None,None) ]
    target_latest_ys    = max(valid_periods) if valid_periods else (None,None)

    for p in paths:
        yyyy, season = parse_year_season(p)
        is_old       = bool(yyyy %100 <= 13)
        is_latest    = bool( (yyyy, season) == latest_ys )
        applicable   = bool(is_latest and passed_applicable(season))
        seen_ids     = set()

        with open(p, "rb") as f:
            p_cnt = 0
            for line in f:
                line = line.rstrip(b"\r\n")
                if not line: continue

                p_cnt += 1
                obj    = decode_line(line, names, offs)
                pd     = parse_player_row(obj, is_old, applicable)
                exists = select_player(pd["player_id"])
                seen_ids.add(pd["player_id"])

                if not exists:
                    dal.execute(PLAYER_INSERT_SQL, pd)
                    summ.inserted_players += 1
                else:
                    if overwrite:
                        dal.execute(PLAYER_UPDATE_ALL_SQL, pd)
                        summ.updated_players += 1
                    else:
                        if is_latest:
                            rc = dal.execute(PLAYER_UPDATE_DIFF_SQL, pd)
                            if rc > 0: summ.updated_players += rc

                sd  = parse_season_row(obj)
                cur = dal.execute(SEASON_UPSERT_SQL, sd)
                if cur == 1: summ.updated_season += 1

        if p_cnt > 0 and (yyyy, season) == target_latest_ys:
            mark_retirement(seen_ids)

    summ.after_players = count_players()


    return summ

#-----------------------------------------------------------
def resolve_targets_by_tag(tag:Optional[str]):

    if tag:
        if not re.fullmatch(r"\d{4}", tag):
            raise SystemExit(f"tag は 4桁数値を指定してください: {tag!r}")

        cand_arc =   ARC_DIR / f"fan{tag}.txt"
        cand_inb = INBOX_DIR / f"fan{tag}.txt"

        if cand_arc.exists(): return [cand_arc]
        if cand_inb.exists(): return [cand_inb]

        raise SystemExit(f"対象ファイルが見つかりません: {cand_arc} / {cand_inb}")

    return [Path(p) for p in glob.glob(str(INBOX_DIR / "fan*.txt"))]

#-----------------------------------------------------------
def main():

    ap = argparse.ArgumentParser(description="FAN(選手/期別ﾃﾞｰﾀ)取込")
    ap.add_argument("tag",          nargs="?",          help="対象ﾌｧｲﾙ(yy04 or yy10)")
    ap.add_argument("--overwrite", action="store_true", help="上書きﾓｰﾄﾞ")
    ap.add_argument("--not_image", action="store_true", help="画像DL無し")
    args = ap.parse_args()

    paths = resolve_targets_by_tag(args.tag)

    print(f"mode: overwrite={args.overwrite}")
    print("targets:")

    for p in paths: print(f" - {p}")

    summ = upsert_players_and_terms(paths, args.overwrite)

    print("---- summary ----")
    print(f"Players(before)     : {summ.before_players}")
    print(f"Players(after)      : {summ.after_players}")
    print(f"Players(insert)     : {summ.inserted_players}")
    print(f"Players(update)     : {summ.updated_players}")
    print(f"Season_rslt(insert) : {summ.inserted_season}")
    print(f"Season_rslt(update) : {summ.updated_season}")

    if summ.warnings:
        print("-- WARNINGS --")
        for w in summ.warnings: print(w)

    if not summ.warnings: archive_files(paths)

    if not args.not_image:
        try:
            subprocess.run( ["python", DL_IMG_PATH, "--overwrite"], check=True )
        except Exception as e:
            print(f"[WARN] download_player_images.py 呼び出し失敗: {e}")

#-----------------------------------------------------------
if __name__ == "__main__":
    main()

