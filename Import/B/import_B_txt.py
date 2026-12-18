# -*- coding: utf-8 -*-
# C:\boatrace\Import\import_B_txt.py

from __future__ import annotations
from datetime   import datetime as dt, timedelta, timezone, date
from pathlib    import Path
from curl_cffi  import requests
from bs4        import BeautifulSoup, FeatureNotFound, XMLParsedAsHTMLWarning
import argparse, re, sqlite3, shutil, lhafile, warnings, time, sys, random, io
import Dal as dal

warnings.filterwarnings("ignore", category=XMLParsedAsHTMLWarning)

# ----------------------------------------------------------
BASE         = Path(r"C:\boatrace")
DB_PATH      = BASE / "boatrace.db"
DIR_DL       = BASE / r"INBOX\DL\B"
DIR_B_TXT    = BASE / r"Archive\B\B_TXT"
DIR_HTML     = BASE / r"Archive\B\HTML"
DIR_TEXT     = BASE / r"Archive\B\TEXT"

HEADERS = { "User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:142.0) Gecko/20100101 Firefox/142.0",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "ja,en-US;q=0.7,en;q=0.3",
            "Upgrade-Insecure-Requests": "1",
            "Sec-Fetch-Dest": "document",
            "Sec-Fetch-Mode": "navigate",
            "Sec-Fetch-Site": "none",
            "Sec-Fetch-User": "?1",
            "Connection": "keep-alive",  }

RE_TEL_CLOSE = re.compile(r"電話投票締切予定(?P<hhmm>[０-９]{2}：[０-９]{2})")
RE_DAY_NO    = re.compile(r"第\s*([0-9０-９]{1,2})日")
RE__HEADER   = re.compile(r"^\s*([0-9０-９]{1,2})Ｒ\s+(.+?)\s+Ｈ")
RE_DETAIL    = re.compile( r"^\s*(?P<frame>\d)"
                           r"\s(?P<pid>\d{4})"
                           r"\D{1,2}\s*\D{1,2}"
                           r"(?P<age>\d{2})"
                           r"(?P<branch>\D{2})"
                           r"(?P<wt>\d{2})"
                           r"\D\d"
                           r"\s*\d{1,3}\.\d{2}"
                           r"\s*\d{1,3}\.\d{2}"
                           r"\s*\d{1,3}\.\d{2}"
                           r"\s*\d{1,3}\.\d{2}"
                           r"\s*(?P<motor_no>\d{1,3})"
                           r"\s*(?P<motor_ave>\d{1,3}\.\d{2})"
                           r"\s*(?P<boat_no>\d{1,3})"
                           r"\s*(?P<boat_ave>\d{1,3}\.\d{2})"  )

RE_JCD       = re.compile(r"jcd=(\d{2})\b")
RE_HD        = re.compile(r"hd=(\d{8})\b")

GRADE_MAP = { "is-SGa"  :5, "is-SGb" :5,
              "is-PG1a" :4, "is-PG1b":4,
              "is-G1a"  :3, "is-G1b" :3,
              "is-G2a"  :2, "is-G2b" :2,
              "is-G3a"  :1, "is-G3b" :1,
              "is-ippan":0               }

# ------ ユーティリティ ------
def zen_to_hhmm(s:str):

    zen_time = str.maketrans("０１２３４５６７８９：","0123456789:")

    return s.translate(zen_time)
# ----------------------------
def to_halfwidth_digits(s:str):

    zen_digits = str.maketrans("０１２３４５６７８９", "0123456789")

    return s.translate(zen_digits)
# ----------------------------
def make_entry_id(d:date, venue_id:int, race_no:int, frame_no:int):

    yymmdd = d.strftime("%y%m%d")

    return int(f"{yymmdd}{venue_id:02d}{race_no:02d}{frame_no:d}")
# ----------------------------
def jst_today():

    JST = timezone(timedelta(hours=9))

    return dt.now(JST).date()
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
# ----------------------------
def url_candidate(d:date):

    yyyymm = d.strftime("%Y%m")
    yymmdd = d.strftime("%y%m%d")

    return f"http://www1.mbrace.or.jp/od2/B/{yyyymm}/b{yymmdd}.lzh"

# ---------------------- download --------------------------
def download_lzh(url:str):

    with requests.Session(impersonate="firefox") as session:
        session.headers.update(HEADERS)
        try:
            time.sleep(random.uniform(1.1,1.5))
            r = session.get(url, timeout=30)
            if r.status_code != 200 or not r.content:
                print(f" not found : {url} (status={r.status_code})")
                return None

            print(f"     download : OK")
            return r.content

        except Exception as e:
            print(f"     download : NG ({e})")

        return None

# ------------------ ｱｰｶｲﾌﾞ確認/DL/解凍 --------------------
def ensure_txt_for_date(d:date):

    yymmdd   = d.strftime("%y%m%d")
    arch_txt = DIR_B_TXT / f"B{yymmdd}.TXT"

    if arch_txt.exists():
        print(f" use Archived : B{yymmdd}.TXT")
        return arch_txt

    url       = url_candidate(d)
    lzh_bytes = download_lzh(url)
    if not lzh_bytes: raise FileNotFoundError("Bファイル DL 失敗")
    lhaf      = lhafile.Lhafile(io.BytesIO(lzh_bytes))
    data      = lhaf.read(lhaf.namelist()[0])
    txt_path  = DIR_DL / f"B{yymmdd}.TXT"
    txt_path.write_bytes(data)

    print(f"    extracted : b{yymmdd}.lzh -> B{yymmdd}.TXT")

    return txt_path

# ----------------------------------------------------------
def split_venue_blocks(text:str):

    lines = text.splitlines()
    i     = 0

    while i < len(lines):
        m = re.match(r"^(\d{2})BBGN$", lines[i].strip())
        if not m:
            i += 1
            continue

        venue_id = int(m.group(1))
        start    = i + 1
        j        = start

        while j < len(lines):
            if lines[j].strip() == f"{venue_id:02d}BEND": break
            j += 1

        block  = lines[start:j]

        yield venue_id, block

        i = j + 1

# ----------------------------------------------------------
def parse_block(venue_id:int, block_lines:List[str], file_date:date):

    series_title = ""
    day_no       = 0

    for idx, line in enumerate(block_lines[:10]):
        if idx == 4:
            series_title = line.strip()
        if idx == 6:
            m = RE_DAY_NO.search(line)
            if m: day_no = int(to_halfwidth_digits(m.group(1)))

    i = 11
    while i + 10 < len(block_lines):
        head    = block_lines[i  :i+ 5]
        details = block_lines[i+5:i+11]
        i      += 12
        m       = RE__HEADER.search(head[0])
        if not m: continue

        race_no       = int(to_halfwidth_digits(m.group(1)))
        race_title    = m.group(2).strip()
        deadline_hhmm = None

        for h in head:
            mt = RE_TEL_CLOSE.search(h)
            if mt:
                deadline_hhmm = zen_to_hhmm(mt.group("hhmm"))
                break

        for dl in details:
            m2 = RE_DETAIL.search(dl)
            if not m2: continue

            frame_no   = int(m2.group("frame"))
            player_id  = int(m2.group("pid"))
            weight_tdy = float(to_halfwidth_digits(m2.group("wt")))
            motor_no   = int(m2.group("motor_no"))
            motor_ave  = float(m2.group("motor_ave"))
            boat_no    = int(m2.group("boat_no"))
            boat_ave   = float(m2.group("boat_ave"))
            entry_id   = make_entry_id(file_date, venue_id, race_no, frame_no)
            date_iso   = file_date.strftime("%Y-%m-%d")
            deadline   = f"{date_iso} {deadline_hhmm}"

            yield ( entry_id, date_iso,   venue_id, series_title, day_no,
                    race_no,  race_title, frame_no, player_id,    weight_tdy,
                    motor_no, motor_ave,  boat_no,  boat_ave,     deadline    )

# ------------------- series_id 解決 -------------------
def resolve_series_id(venue_id:int, date_iso:str, series_title:str):

    prev_date  = yesterday(date_iso)
    exist_prev = dal.fetch_one("""
                     SELECT 1
                       FROM Race_programs
                      WHERE date = ?
                      LIMIT 1
                     """,
                     (prev_date,) )

    if not exist_prev:
        print(f"[WARN] 前日({prev_date})の Race_programs レコードなし"
              f" -> series_id=NULL で挿入します")
        return None

    row = dal.fetch_one("""
              SELECT date, series_id
                FROM Race_programs
               WHERE venue_id = ?
                 AND date < ?
                 AND series_id IS NOT NULL
            ORDER BY date DESC
               LIMIT 1
              """,
              (venue_id, date_iso) )

    if row:
        prev_date, prev_sid = row[0], row[1]

    if (to_date(date_iso) -to_date(prev_date)).days <= 1:
        return prev_sid

    start  = to_date(date_iso)
    yy     = start.year %100
    prefix = int(f"{yy:02d}{venue_id:02d}00")

    row = dal.fetch_one(
        """
        SELECT COALESCE(MAX(series_id %100), 0)
          FROM ( SELECT series_id
                   FROM Race_programs
                  WHERE venue_id = ?
                    AND series_id BETWEEN ? AND ?
                  UNION ALL
                 SELECT series_id
                   FROM Series_index
                  WHERE venue_id = ?
                    AND series_id BETWEEN ? AND ? )
        """,
        (venue_id, prefix +1, prefix +99, venue_id, prefix +1, prefix +99), )

    next_seq = (row[0] or 0) +1
    new_sid  = int(f"{yy:02d}{venue_id:02d}{next_seq:02d}")

    dal.execute("""
            INSERT OR IGNORE INTO Series_index( series_id, venue_id, series_title,
                                                due_date, final_date               )
                           VALUES (?, ?, ?, ?, ?)
            """,
            (new_sid, venue_id, series_title, date_iso, date_iso), )

    return new_sid

# ----------------------- DB: INSERT -----------------------
def insert_programs(rows, overwrite:bool=False):

    try:
        verb = "INSERT OR REPLACE" if overwrite else "INSERT OR IGNORE"
        sql  = f"""
                  {verb} INTO Race_programs(
                           entry_id, date,       venue_id, series_title, day_no,
                           race_no,  race_title, frame_no, player_id,    weight_tdy,
                           motor_no, motor_ave,  boat_no,  boat_ave,     deadline_vote,
                           series_id )
                  VALUES(?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """
        sids = {}
        cnt  = 0

        for row in rows:
            date_iso     = row[1]
            venue_id     = row[2]
            series_title = row[3]
            key          = (venue_id, date_iso)

            if key not in sids:
                sids[key] = resolve_series_id(venue_id, date_iso, series_title)

            cur  = dal.execute(sql, (*row, sids[key]))
            cnt += cur

        return cnt

    except Exception as e:
        print(str(e))

# ----------------------------------------------------------
def get_schedule_html(d:date, overwrite:bool) -> str:

    yyyymmdd = d.strftime("%Y%m%d")
    if d != jst_today() and not overwrite:
        arch = DIR_HTML / f"{yyyymmdd}html.txt"
        if arch.exists():
            return arch.read_text(encoding="utf-8")

    return fetch_schedule(yyyymmdd)

# ----------------------------------------------------------
def fetch_schedule(date_str:str):

    with requests.Session(impersonate="firefox") as session:
        session.headers.update(HEADERS)

        url = f"https://www.boatrace.jp/owpc/pc/race/index?hd={date_str}"
        r   = session.get(url, timeout=20)
        r.raise_for_status()

    return r.text

# ----------------------------------------------------------
def held_type_from_classes(classes:List[str]):

    if "is-midnight" in classes: return 4
    if "is-nighter"  in classes: return 3
    if "is-summer"   in classes: return 2
    if "is-morning"  in classes: return 1

    return 0

# ----------------------------------------------------------
def grade_from_classes(classes:List[str]):

    for cls in classes or []:
        if not cls.startswith("is-"): continue

        for key, val in GRADE_MAP.items():
            if cls.startswith(key): return val

    return None
# ----------------------------------------------------------
def parse_schedule(html:str):

    soup = BeautifulSoup(html, "lxml")
    rows = []

    for tbody in soup.find_all("tbody"):

        a_title = tbody.select_one("a[href*='/owpc/pc/race/raceindex?jcd=']")
        if not a_title: continue
        href    = a_title.get("href", "")
        m1      = RE_JCD.search(href)
        vid     = int(m1.group(1)) if m1 else None
        if not vid: continue

        grade = None
        for td in tbody.find_all("td"):
            classes = td.get("class", [])
            grade   = grade_from_classes(classes)
            if grade is not None: break

        held_type = None
        for td in tbody.find_all("td"):
            classes   = td.get("class", [])
            held_type = held_type_from_classes(classes)
            if held_type != 0: break

        row = {"venue_id":vid, "grade":grade, "held_type":held_type}
        rows.append(row)

    return rows

# ----------------------------------------------------------
def parse_ladies(html:str):

    soup = BeautifulSoup(html, "lxml")
    rows = []

    for tr in soup.select("tr"):

        if tr.find("td", class_="is-lady"):
            a_tag = tr.select_one("a[href*='jcd=']")

            if a_tag:
                href        = a_tag.get("href", "")
                series_name = a_tag.get_text(strip=True)
                jcd_match   = re.search(r"jcd=(\d{2})", href)
                hd_match    = re.search(r"hd=(\d{8})", href)
                jcd         = jcd_match.group(1) if jcd_match else ""
                hd          =  hd_match.group(1) if  hd_match else ""

                rows.append((jcd, hd, series_name))

    return rows

# ---------------------------------------------------------
def update_grade_held(date_iso:str, rows:list, overwrite:bool=False):

    for row in rows:
        venue_id  = row["venue_id"]
        grade     = row["grade"]
        held_type = row["held_type"]

        ph1 = "?, grade"     if overwrite else     "grade, ?"
        ph2 = "?, held_type" if overwrite else "held_type, ?"

        sql = f"""
            UPDATE Race_programs
               SET grade     = COALESCE({ph1}),
                   held_type = COALESCE({ph2})
             WHERE date      = ?
               AND venue_id  = ?
              """
        params = (grade, held_type, date_iso, venue_id)
        dal.execute(sql, params)

    return

# ---------------------------------------------------------
def update_all_ladies(date_iso:str, rows:list):

    total = 0
    for row in rows:
        venue_id = row[0]

        cur = dal.execute("""
                  UPDATE Race_programs
                     SET all_ladies = 1
                   WHERE date       = ?
                     AND venue_id   = ?
                  """,
                  (date_iso, venue_id) )

        total += cur

    return total

# ----------------- HTML/抽出結果 ﾃｷｽﾄ出力 -----------------
def dump_schedule_files(d:date, html:str, rows:list):

    yyyymmdd = d.strftime("%Y%m%d")
    date_iso = d.strftime("%Y-%m-%d")

    (DIR_HTML / f"{yyyymmdd}html.txt").write_text(html, encoding="utf-8", errors="ignore")

    lines = []
    for row in rows:
        vid    = row["venue_id"]
        grade  = row["grade"]
        h_type = row["held_type"]

        lines.append( ",".join([date_iso, str(vid), str(grade), str(h_type)]) )

    (DIR_TEXT / f"{yyyymmdd}.txt").write_text("\n".join(lines), encoding="utf-8")

# ---------------------------------------------------------
def iter_target_dates(args:argparse.Namespace):

    if args.date and (args.date_from or args.date_to):
        print("date / (date_from , date_to) 両方の指定はできません")
        raise SystemExit(2)

    if (args.date_from and not args.date_to) or (args.date_to and not args.date_from):
        print("期間指定は --date_from と --date_to を併せて指定してください")
        raise SystemExit(2)

    if args.date: return [dt.strptime(args.date, "%Y-%m-%d").date()]

    if args.date_from and args.date_to:
        d0 = dt.strptime(args.date_from, "%Y-%m-%d").date()
        d1 = dt.strptime(args.date_to,   "%Y-%m-%d").date()

        if d1 < d0:
            d0, d1 = d1, d0

        days = (d1 -d0).days

        return [d0 + timedelta(days=i) for i in range(days + 1)]

    return [jst_today()]

# ============================= メイン ===============================
def main(argv=None) -> int:

    p = argparse.ArgumentParser(description="Bﾌｧｲﾙ取得Insert")
    p.add_argument("--date",                           help="対象日(YYYY-MM-DD)")
    p.add_argument("--date_from",                      help="期間開始(YYYY-MM-DD)")
    p.add_argument("--date_to",                        help="期間終了(YYYY-MM-DD)")
    p.add_argument("--overwrite", action="store_true", help="上書きﾓｰﾄﾞ")
    p.add_argument("--html",                           help="HTML(PATH)指定")
    args   = p.parse_args(argv)

    dates  = iter_target_dates(args)
    today  = jst_today()

    for d in dates:

        date_iso = d.strftime("%Y-%m-%d")
        txt_path = ensure_txt_for_date(d)
        raw      = txt_path.read_text(encoding="cp932")
        start    = raw.find("STARTB")
        end      = raw.rfind("FINALB")
        text     = raw[start:end] if (start != -1 and end != -1 and end > start) else raw
        rows     = []

        for venue_id, block in split_venue_blocks(text):
            for row in parse_block(venue_id, block, d):
                rows.append(row)

        inserted = insert_programs(rows, overwrite=args.overwrite)
        print(f"       INSERT : rows = {inserted} / parsed = {len(rows)}")

        if txt_path.parent != DIR_B_TXT:
            dest = DIR_B_TXT / txt_path.name
            shutil.move(str(txt_path), str(dest))

        html        = get_schedule_html(d, args.overwrite)
        rows        = parse_schedule(html)
        ladies_rows = parse_ladies(html)
        dump_schedule_files(d, html, rows)

        update_grade_held(date_iso, rows, overwrite=args.overwrite)
        updated = update_all_ladies(date_iso, ladies_rows)

        if d == today: time.sleep(1)

    return 0

#-------------------------------------------------------------------------------
if __name__ == "__main__":
    sys.exit(main())