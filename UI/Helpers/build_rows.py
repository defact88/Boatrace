# -*- coding: utf-8 -*-
# "C:\boatrace\UI\Helpers\build_row.py

from __future__      import annotations
from Helpers.queries import Query
from datetime        import datetime as dt, date, timedelta
import Dal as dal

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
def days_ago(d:str, range:int):

    d = to_date(d)

    return to_str(d -timedelta(days=range))

#================== entry:make_rows ============================
def make_rows(self):

    lineup     = query_players(self.date, self.venue_id, self.race_no)
    prg        = query_program(self)
    entry_rows = [None] *7
    data_rows  = [None] *7

    for row in lineup:
        fno  = row["frame_no"]
        pid  = row["player_id"]
        d_t  = self.date_to
        d_f  = self.date_from

        opt  = {}
        if self.flying and (row["flying"] or row["late_st"]):
            opt |= dict(flying=True)
            d_f  = days_ago(self.date, 730)
        if self.not_flying and not (row["flying"] or row["late_st"]):
            opt |= dict(not_flying=True)
        if self.exclude_edo:
            opt |= dict(exclude_venue=3)
        if self.exclude_gen:
            opt |= dict(grade=[5, 4, 3, 2])
            d_f  = days_ago(self.date, 365)

        query     = Query(d_f, d_t, player_id=pid, **opt, q_results=True, q_self_others=True)
        ave       = query._pack(by_course=True)
        rate      = query._pack(for_graph=True)
        dist      = query._pack(for_distribute=True)
        d_f       = days_ago(self.date, self.vrange_d)
        query_v   = Query(d_f, d_t, player_id=pid, venue_id=self.venue_id, q_results=True)
        v_ave     = query_v._pack(by_course=True)[0]
        own_rate  = rate["own"][0]["rate"]
        mo_ave    = query_motor_ave(d_t, self.venue_id, row['mo_no'], prg["upd_m"])

        entry_rows[fno] = { "frno":row["frame_no"],
                             "pid":row["player_id"],
                            "name":row["name"],
                            "rgns":row["regions"],
                             "age":f"{row['age']} 歳",
                            "clss":row["class_now"],
                            "regp":f"{row['r_period']} 期",
                            "flyg":row['flying'],
                            "late":row['late_st'],
                            "heig":row['height'],
                             "wkg":row['weight'],
                           "pnlty":row["pnlty"],
                          "p_rate":row["p_rate"],
                           "mo_no":row['mo_no'],
                           "mo_av":mo_ave,
                           "bo_av":f"{row['b_ave']:.1f}",
                            "scav":ave[0]["sc_ave"],
                            "stav":ave[0]["st_ave"],
                             "cnt":{c:ave[c]["cnt"] for c in range(1,7)},
                           "v_ave":v_ave["sc_ave"],
                           "v_cnt":v_ave["cnt"],
                            "absn":row["absn"], 
                           "rate1":own_rate[1],
                           "rate2":own_rate[1]+own_rate[2],
                           "rate3":own_rate[1]+own_rate[2]+own_rate[3],   }

        data_rows[fno] = {   "own":rate["own"],
                             "oth":rate["oth"],
                            "absn":row["absn"],
                         "own_cnt":dist["own_cnt"],
                         "oth_cnt":dist["oth_cnt"],
                        "oth_by_r":dist["oth_by_r"],
                        "win_move":dist["win_move"],
                         "subj_wm":dist["subj_wm"],
                          "starts":dist["starts"],   }

    return entry_rows, data_rows

# ====================================================================
def make_sub_rows(self):

    prg  = self.entry_prg
    rows = {"befr":{}, "rslt":{}, "ortn":{}, }

    for frn in range(1, 7):

        befr  = query_before_info(frn, self.date, self.venue_id, self.race_no)
        rslt  = query_result(     frn, self.date, self.venue_id, self.race_no)
        ortn  = query_oriten(     frn, self.date, self.venue_id, self.race_no)
        repr  = [s.strip() for s in (befr["repr"] or "").split(",") if s]
        d_cou = 6 if (befr["absn"] and not befr["cour"]) else befr["cour"] or frn
        r_cou = 6 if rslt["f_code"] == "K" else rslt["cour"]
        tilt  = "0" if befr["tilt"] == 0 else befr["tilt"] or ""
        fin   = rslt["f_code"] or "" if not rslt["f_rank"] else rslt["f_rank"]

        rows["befr"][frn] = {   "cour":d_cou,
                                "exhi":befr["exhi"],
                               "s_adj":befr["s_adj"],
                                "tilt":tilt,
                                "repr":repr,
                                "absn":befr["absn"],   }
        rows["rslt"][frn] = {   "cour":r_cou,
                              "finish":fin,
                              "f_code":rslt["f_code"],
                               "s_adj":rslt["s_adj"],
                              "w_move":rslt["w_move"],
                                "absn":befr["absn"],   }
        rows["ortn"][frn] = {   "turn":ortn["turn"],
                                 "lap":ortn["lap"],    }
 
        if frn == 1:
            rows["befr"][0] = { "wdir":befr["wdir"],
                                "wthr":befr["wthr"],
                                "wspd":befr["wspd"] or "",
                                "wave":befr["wave"] or "",
                                "stab":befr["stab"] or "",
                                "shlp":befr["shlp"] or "", }
            rows["rslt"][0] = { "wdir":rslt["wdir"],
                                "wthr":rslt["wthr"],
                                "wspd":rslt["wspd"] or "",
                                "wave":rslt["wave"] or "", }

    return rows

# ======================== Headerﾃﾞｰﾀ取得 ============================
def query_program(self):

    row = dal.fetch_one( 
        """
        SELECT rp.date,
               rp.venue_id,
               v.venue_name    AS vname,
               v.upd_motor     AS upd_m,
               v.upd_boat      AS upd_b,
               v.water_type    AS w_typ,
               v.home_region   AS h_reg,
               rp.series_title,
               rp.day_no,
               rp.race_no,
               rp.race_title,
               rp.grade,
               rp.deadline_vote AS deadline
          FROM Race_programs rp
          JOIN         Venues v ON v.venue_id = rp.venue_id

         WHERE rp.date     =? 
           AND rp.venue_id =? 
           AND rp.race_no  =?
         LIMIT 1
        """,
       (self.date, self.venue_id, self.race_no))

    row = { k:(dt.fromisoformat(row[k]) if k == 'deadline' and row[k] else row[k]) 
            for k in row.keys() } if row else {}

    return row

# ======================= 選手基本ﾃﾞｰﾀ取得 ===========================
def query_players(d_iso:str, venue_id:int, race_no:int):

    sql = """
        SELECT rp.frame_no,
               rp.player_id,
               p.name          AS name,
               p.regions       AS regions,
               p.age           AS age,
               p.height        AS height,
               p.class_now     AS class_now,
               p.regist_period AS r_period,
               p.flying_st     AS flying,
               p.late_st       AS late_st,
               p.penalty_point AS pnlty,
               p.penalty_rate  AS p_rate,
   
               rp.weight_tdy   AS weight,
               rp.motor_no     AS mo_no,
               rp.motor_ave    AS m_ave,
               rp.boat_ave     AS b_ave,
               rp.is_absent    AS absn

          FROM Race_programs rp
    INNER JOIN Players p ON p.player_id = rp.player_id
         WHERE rp.date     =?
           AND rp.venue_id =? 
           AND rp.race_no  =?
      ORDER BY rp.frame_no
         """
    return dal.fetch_all(sql, (d_iso, venue_id, race_no) )

# ======================== 展示ﾃﾞｰﾀ取得 ==============================
def query_before_info(frame_no:int, d_iso:str, venue_id:int, race_no:int):

    cur = dal._cursor()
    row = cur.execute("""
        SELECT weather     AS wthr,
               wind_dir    AS wdir,
               wind_spd    AS wspd,
               wave_hgt    AS wave,
               player_id   AS pid,
               is_absent   AS absn,
               course      AS cour,
               exhibition  AS exhi,
               slit_ADJ    AS s_adj,
               tilt        AS tilt,
               rep_parts   AS repr,
               lap_reduct  AS shlp,
               stabilizer  AS stab

          FROM Before_info
         WHERE date     =?
           AND venue_id =?
           AND frame_no =?
           AND race_no  =?
      ORDER BY frame_no
         LIMIT 1
        """,
        (d_iso, venue_id, frame_no, race_no) ).fetchone()

    row = dict(row) if row else dict.fromkeys([d[0] for d in cur.description]) 

    return row

# ====================================================================
def query_result(frame_no:int, d_iso:str, venue_id:int, race_no:int):

    cur = dal._cursor()
    row = cur.execute("""
        SELECT r.weather      AS wthr,
               r.wind_dir     AS wdir,
               r.wind_spd     AS wspd,
               r.wave_hgt     AS wave,

               e.frame_no    AS frame_no,
               e.course      AS cour,
               e.finish_rank AS f_rank,
               e.fault_code  AS f_code,
               e.slit_ADJ    AS s_adj,
               e.win_move    AS w_move

          FROM Race_entries e
          JOIN        Races r ON e.race_id = r.race_id
         WHERE     e.date = ?
           AND e.venue_id = ?
           AND  e.race_no = ?
           AND e.frame_no = ?
      ORDER BY frame_no
        """,
        (d_iso, venue_id, race_no, frame_no) ).fetchone()

    row = dict(row) if row else dict.fromkeys([d[0] for d in cur.description])

    return row

# ====================================================================
def query_oriten(frame_no:int, d_iso:str, venue_id:int, race_no:int):

    cur = dal._cursor()
    row = cur.execute("""
        SELECT COALESCE(time_turning,0) + COALESCE(time_acceleration,0) AS turn,
               time_lap                                                 AS lap
          FROM Oriten
         WHERE date     = ?
           AND venue_id = ?
           AND race_no  = ?
           AND frame_no = ?
      ORDER BY frame_no
        """,
        (d_iso, venue_id, race_no, frame_no) ).fetchone()

    row = dict(row) if row else dict.fromkeys([d[0] for d in cur.description])

    return row

# ====================================================================
def query_motor_ave(date_t:str, venue_id:int, motor_no:int, upd_m:str):

    c = to_date(date_t)
    date_f = f"{c.year-1}-{upd_m}" if date_t < f"{c.year}-{upd_m}" else f"{c.year}-{upd_m}"

    cur = dal._cursor()
    row = cur.execute("""
        SELECT ROUND(
                 (COUNT(*) FILTER (WHERE e.finish_rank  =  1  )    * 100.0) / COUNT(*),1) AS rate1,
               ROUND(
                 (COUNT(*) FILTER (WHERE e.finish_rank IN (1,2))   * 100.0) / COUNT(*),1) AS rate2,
               ROUND(
                 (COUNT(*) FILTER (WHERE e.finish_rank IN (1,2,3)) * 100.0) / COUNT(*),1) AS rate3

          FROM Race_entries e
          JOIN       Venues v ON v.venue_id = e.venue_id

         WHERE e.date BETWEEN ?
                          AND ?
           AND e.venue_id = ?
           AND e.motor_no = ?
           AND e.fault_code != 'K'
         """,
         (date_f, date_t, venue_id, motor_no)).fetchone()

    row = dict(row) if row else dict.fromkeys([d[0] for d in cur.description])

    return row

# ====================================================================
    return row
if __name__ == "__main__":
    sys.exit(main())
