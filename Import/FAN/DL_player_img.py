# -*- coding: utf-8 -*-
# C:\boatrace\Inport\FAN\DL_player_img.py

import hashlib, time, sqlite3, argparse, sys, random, shutil
from datetime  import datetime
from pathlib   import Path
from typing    import List, Optional
from curl_cffi import requests

import Dal as dal

DB_PATH  = Path(r"C:\boatrace\boatrace.db")
SAVE_DIR = Path(r"C:\boatrace\tmp\Assets\players")
OLD_DIR  = Path(r"C:\boatrace\tmp\Assets\players_old")
PROFILE  = "https://www.boatrace.jp/owpc/pc/data/racersearch/profile?toban={pid}"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:142.0) Gecko/20100101 Firefox/142.0",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "ja,en-US;q=0.7,en;q=0.3",
    "Upgrade-Insecure-Requests": "1",
    "Sec-Fetch-Dest": "document",
    "Sec-Fetch-Mode": "navigate",
    "Sec-Fetch-Site": "none",
    "Sec-Fetch-User": "?1",
    "Connection": "keep-alive",}

#-----------------------------------------------------------
def is_jpeg(b: bytes) -> bool:
    return len(b) >= 3 and b[0] == 0xFF and b[1] == 0xD8 and b[2] == 0xFF

#-----------------------------------------------------------
def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()

#-----------------------------------------------------------
def archive_old_file(old_path:Path, player_id:int) -> Path:

    OLD_DIR.mkdir(parents=True, exist_ok=True)

    ts = datetime.fromtimestamp(old_path.stat().st_mtime).strftime("%Y%m%d_%H%M%S")
    dest = OLD_DIR / f"{player_id}_{ts}.jpg"

    counter = 1
    while dest.exists():
        dest = OLD_DIR / f"{player_id}_{ts}_{counter}.jpg"
        counter += 1

    shutil.move(str(old_path), str(dest))
    return dest

#-----------------------------------------------------------
def download_one(player_id:int, check:bool=False, sleep_sec:float=0.6) -> str:

    outpath  = SAVE_DIR / f"{player_id}.jpg"
    img_url  = f"https://www.boatrace.jp/racerphoto/{player_id}.jpg"
    prof_url = PROFILE.format(pid=player_id)

    with requests.Session(impersonate="firefox") as s:
        s.headers.update(HEADERS)
        try:
            time.sleep(random.uniform(1.6, 2.1))
            res = s.get(img_url, headers={"Referer":prof_url}, timeout=10)
            res.raise_for_status()
 
            if res.status_code != 200:
                debug = SAVE_DIR / f"{player_id}.profile.html"
                debug.write_text(res.text, encoding="utf-8", errors="ignore")
                return "failed"

            ctype = res.headers.get("Content-Type", "").lower()
            data  = res.content
 
            if "image" in ctype and is_jpeg(data):
                if outpath.exists() and check:
                    old_data = outpath.read_bytes()
                    if sha256_bytes(old_data) == sha256_bytes(data):
                        print(f"[SAME] {player_id} -> 変更なし")
                        time.sleep(sleep_sec)
                        return "unchanged"

                    archived = archive_old_file(outpath, player_id)
                    print(f"[ARCH] {player_id} -> {archived.name}")

                SAVE_DIR.mkdir(parents=True, exist_ok=True)
                tmp = outpath.with_suffix(".jpg.part")
                tmp.write_bytes(data)
                tmp.replace(outpath)
                print(f"[OK] {player_id} -> {outpath.name} ({img_url})")
                time.sleep(sleep_sec)
                return "updated"
    
            return "failed"

        except Exception:
            print(f"[NG] 画像取得失敗: {player_id}")
            return "failed"

#-----------------------------------------------------------
def fetch_retirement_map(ids:Optional[List[int]]=None):

    if ids:
        ph   = ",".join("?" for _ in ids)
        rows = dal.fetch_all(
            f"""
            SELECT player_id,
                   COALESCE(retirement, 0)
              FROM Players
             WHERE player_id IN ({ph})
            """,
            tuple(ids), )
    else:
        rows = dal.fetch_all(
            """
            SELECT player_id,
                   COALESCE(retirement, 0)
              FROM Players
          ORDER BY player_id
            """ )

    return {int(r[0]): int(r[1]) for r in rows}

#-----------------------------------------------------------
def should_fetch(player_id:int, is_retired:bool, overwrite:bool, del_id:str):

    jpg_path = SAVE_DIR / f"{player_id}.jpg"
    del_path = SAVE_DIR / f"{player_id}.{del_id}"
    exists   = jpg_path.exists() or del_path.exists()

    if not overwrite:
        return (not exists, False)

    if is_retired:
        return (not exists, False)

    return (True, jpg_path.exists())

#===========================================================
def parse_args():

    ap = argparse.ArgumentParser(description="選手画像取得(対象:指定選手/DB内全選手)")
    ap.add_argument("--player_id", type=int, help="対象=登録番号(単発実行)")
    ap.add_argument("--overwrite", action="store_true", help="既存ファイルも再取得・更新チェック")
    ap.add_argument("--sleep", type=float, default=0.6, help="待機秒")
    args = ap.parse_args()

    main(args.player_id, args.overwrite, args.sleep)

#===========================================================
def main(player_id:int=None, overwrite:bool=False, sleep:float=0.6):

    del_id = "profile.html"  # 仮(引退情報取得ﾌﾟﾛｾｽ追加後に適正化)

    if player_id:
        ret_map    = fetch_retirement_map([player_id])
        is_retired = (ret_map.get(player_id, 0) == 1)
        do_fetch, check_id = should_fetch(player_id, is_retired, overwrite, del_id)
        targets    = [(player_id, check_id)] if do_fetch else []

    else:
        ret_map = fetch_retirement_map()
        targets = []
        for pid, ret_flag in ret_map.items():
            do_fetch, check_id = should_fetch(pid, ret_flag == 1, overwrite, del_id)
            if do_fetch:
                targets.append((pid, check_id))

    if not targets:
        print("[OK] 対象なし（取得済）")
        if player_id is not None:
            return 0
        sys.exit(0)

    done, updated, unchanged, failed = 0, 0, 0, 0

    for pid, check_id in targets:
        try:
            status = download_one(pid, check=check_id, sleep_sec=sleep)
            if status == "updated":
                updated += 1
            elif status == "unchanged":
                unchanged += 1
            else:
                failed += 1
            done += 1

        except Exception as e:
            print(f"[ERR] {pid}: {e}")
            failed += 1

    print(f"targets={len(targets)}, updated={updated}, unchanged={unchanged}, failed={failed}")

    if player_id:
        return 1 if done > 0 and failed == 0 else 0
    else:
        sys.exit(0)

#===========================================================
if __name__ == "__main__":
    parse_args()
