# -*- coding: utf-8 -*-
#C:\boatrace\Checker\data\check_lost_Bfiles.py

from __future__ import annotations
import argparse
from datetime import date, datetime, timedelta
from pathlib  import Path
import re
import sys

VENUES = [ " 桐生 ", " 戸田 ", "江戸川", "平和島", "多摩川", "浜名湖",
           " 蒲郡 ", " 常滑 ", "  津  ", " 三国 ", "びわこ", "住之江",
           " 尼崎 ", " 鳴門 ", " 丸亀 ", " 児島 ", " 宮島 ", " 徳山 ",
           " 下関 ", " 若松 ", " 芦屋 ", " 福岡 ", " 唐津 ", " 大村 ", ]

BASE_DIR  = Path(r"C:\boatrace\Archive\B\B_TXT")
BLOCK     = re.compile(r"(\d{2})BBGN(.*?)\1BEND", re.DOTALL)
UNUPDATED = re.compile(r"この場のデータ更新は、いましばらくお待ちください。")

#-----------------------------------------------------------
def parse_date(value:str) -> date:

    s = value.strip()
    for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%Y%m%d", "%y%m%d"):
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            continue
    raise argparse.ArgumentTypeError(f"日付の形式が不正です: {value!r}")

#-----------------------------------------------------------
def read_text_auto(path:Path) -> str:

    raw = path.read_bytes()
    for encoding in ("cp932", "utf-8-sig", "utf-8"):
        try:
            return raw.decode(encoding)
        except UnicodeDecodeError:
            continue
    return raw.decode("cp932", errors="replace")

#-----------------------------------------------------------
def check_file(path:Path) -> tuple[list[tuple[str, str]], int]:

    text = read_text_auto(path)
    unupdated:list[tuple[str,str]] = []
    block_count = 0

    for match in BLOCK.finditer(text):
        block_count += 1
        nn   = match.group(1)
        body = match.group(2)
        if UNUPDATED.search(body):
            unupdated.append((nn,VENUES[int(nn)-1]))

    return unupdated, block_count

#-----------------------------------------------------------
def iter_dates(date_from:date, date_to:date):

    cur = date_from
    while cur <= date_to:
        yield cur
        cur += timedelta(days=1)

#-----------------------------------------------------------
def main() -> int:

    parser = argparse.ArgumentParser(description="指定期間(B{yymmdd}.TXT)の未更新を検査")
    parser.add_argument("--date_from", required=True,   type=parse_date)
    parser.add_argument("--date_to",   required=True,   type=parse_date)
    parser.add_argument("--base_dir", default=BASE_DIR, type=Path)
    parser.add_argument("--show_ok",  action="store_true", help="OKファイルも一覧表示")
    args = parser.parse_args()

    if args.date_from > args.date_to:
        parser.error("--date_from は --date_to 以前の日付を指定してください")

    total_files = 0
    missing:list[Path] = []
    unupdated:list[tuple[date, Path, list[tuple[str, str]]]] = []

    for _date in iter_dates(args.date_from, args.date_to):
        yymmdd = _date.strftime("%y%m%d")
        _path = args.base_dir / f"B{yymmdd}.TXT"

        if not _path.is_file():
            missing.append(_path)
            print(f"[ 不足 ] {_date} : {_path.name} -> アーカイブされていません")
            continue

        total_files += 1
        unupdated, block_cnt = check_file(_path)

        if unupdated:
            unupdated.append((_date, _path, unupdated))
            venue_str = ",".join(f"{nn}:{name}" for nn, name in unupdated)
            print(f"[未更新] {_date} : {_path.name} -> {venue_str}")
        elif block_cnt == 0:
            print(f"[ 警告 ] {_date} : {_path.name} -> (nnBBGN/nnBEND)検出されず")
        elif args.show_ok:
            print(f"[  OK  ] {_date} : {_path.name} -> 全{block_cnt}場 更新確認")

    print("\n=== 検査結果サマリー ===")
    print(f"  対象期間      : {args.date_from} ～ {args.date_to}")
    print(f"  検査ファイル数: {total_files}")
    print(f"  不足ファイル数: {len(missing)}")
    print(f"未更新ファイル数: {len(unupdated)}")

    if unupdated:
        total_venues = sum(len(v) for _, _, v in unupdated)
        print(f"未更新 場数: {total_venues}")
        return 1

    return 0

#-----------------------------------------------------------
if __name__ == "__main__":
    sys.exit(main())