# -*- coding: utf-8 -*-
# C:\boatrace\UI\Helpers\querries.py

from typing                 import Dict, Optional
from dateutil.relativedelta import relativedelta
from datetime               import datetime as dt, date, timedelta, timezone
from collections            import defaultdict
import Dal as dal
import os

P_GEN_PRE  = [0, 10,  8, 6, 4, 2, 1]
P_GEN_FIN  = [0, 11,  9, 7, 6, 4, 3]
P_G12_PRE  = [0, 11,  9, 7, 5, 3, 2]
P_G12_FIN  = [0, 12, 10, 8, 7, 5, 4]
P_SG_PRE   = [0, 12, 10, 8, 6, 4, 3]
P_SG_FIN   = [0, 13, 11, 9, 8, 6, 5]

BT_KEY  = "ファン感謝３Ｄａｙｓボートレースバトルトーナメント"
WIN_MVS = { "逃げ":("逃げ",), "差し":("差し",), "まくり差し":("まくり差し","つけまい",),
            "まくり":("まくり",), "抜き":("抜き",), "恵まれ":("恵まれ",)                 }

# ===========  共通ヘルパー  ===========
def today_iso() -> str:

    JST = timezone(timedelta(hours=9))

    return dt.now(JST).date().strftime("%Y-%m-%d")

#-------------------
def yesterday(x) -> str:

    if isinstance(x, date): return to_str(x -timedelta(days=1))
    if isinstance(x,  str): return to_str(to_date(x) -timedelta(days=1))

#-------------------
def tommorow(x) -> str:

    if isinstance(x, date): return to_str(x +timedelta(days=1))
    if isinstance(x,  str): return to_str(to_date(x) +timedelta(days=1))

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
def days_pass(d:str, range:int):

    d = to_date(d)

    return to_str(d +timedelta(days=range))

# ====================================================================
class Query():
    def __init__( self, date_from, date_to,
                       q_results:bool=False,
                   q_self_others:bool=False,

                       player_id:Optional[int]=None,
                           grade:Optional[list]=None,
                        venue_id:Optional[int]=None,
                      all_ladies:Optional[int]=None,
                      stabilizer:Optional[int]=None,
                         weather:Optional[str]=None,
                        wind_spd:Optional[int]=None,
                        wind_dir:Optional[int]=None,
                        wave_hgt:Optional[int]=None,
                          course:Optional[int]=None,
                     finish_rank:Optional[int]=None,
                      fault_code:Optional[str]=None,
                     fault_level:Optional[int]=None,
                        slit_ADJ:Optional[int]=None,
                      water_type:Optional[int]=None,
                        point_up:Optional[bool]=False,
                      per_season:Optional[bool]=False,

                   exclude_venue:Optional[int]=None,
                          flying:Optional[bool]=False,
                      not_flying:Optional[bool]=False,
                  exclude_rookie:Optional[list]=[False,False] ):

        super().__init__()

        self.option         = {k:v for k, v in locals().items() if v is not None} or {}
        self.date_from      = to_str(date_from)
        self.date_to        = to_str(date_to)
        self.player_id      = player_id
        self.exclude_rookie = exclude_rookie
        self.point_up       = point_up
        self.per_season     = per_season

        self.parts = {   "player_id":(" AND e.player_id   = ?", lambda s:[player_id]),
                             "grade":(" AND r.grade IN (%s)" % ",".join("?"*len(grade))
                                                              if grade else None, grade ),
                          "wind_dir":(" AND r.wind_dir IN (%s)" % ",".join("?"*len(wind_dir))
                                                              if wind_dir else None, wind_dir ),
                        "water_type":(" AND v.water_type  = ?", lambda s:[water_type]),
                          "venue_id":(" AND r.venue_id    = ?", lambda s:[venue_id]),
                     "exclude_venue":(" AND r.venue_id   != ?", lambda s:[exclude_venue]),     
                        "all_ladies":(" AND r.all_ladies  = ?", lambda s:[all_ladies]),
                        "stabilizer":(" AND r.stabilizer  = ?", lambda s:[stabilizer]),
                           "weather":(" AND r.weather     = ?", lambda s:[weather]),
                          "wind_spd":(" AND r.wind_spd   >= ?", lambda s:[wind_spd]),
                          "wave_hgt":(" AND r.wave_hgt   >= ?", lambda s:[wave_hgt]),
                            "course":(" AND e.course      = ?", lambda s:[course]),
                       "finish_rank":(" AND e.finish_rank = ?", lambda s:[finish_rank]),
                        "fault_code":(" AND e.fault_code  = ?", lambda s:[fault_code]),
                       "fault_level":(" AND e.fault_level = ?", lambda s:[fault_level]),
                          "slit_ADJ":(" AND e.slit_ADJ    = ?", lambda s:[slit_ADJ]),       }

        if q_results:     self.rows1 = self._q_statistics_results()
        if q_self_others: self.rows2 = self._q_relative_others()

    #=================================================================
    def _pack( self,  by_grade:bool=False,
                     by_course:bool=False,
                     by_series:bool=False,
                     for_trend:bool=False,
                     for_index:bool=False,
                     for_graph:bool=False,
                for_distribute:bool=False   ):

        if   by_grade:
            out = self._packing_by_grade(self.rows1, self.point_up)
        elif by_course:
            out = self._packing_by_course(self.rows1)
        elif by_series:
            rows_by_series = self._packing_by_series(self.rows1)
            if   for_trend:
                out = self._repacking_trend(rows_by_series)
            elif for_index:
                out = self._repacking_index(rows_by_series)

        elif for_distribute:
            out = self._packing_distribute(self.rows2[1])
        elif for_graph:
            out = self._packing_graph(*self.rows2)

        return out

    # ------------------------------------------------------
    def _q_statistics_results(self):

        sql = """
            SELECT r.date,
                   r.venue_id,
                   r.series_title,
                   r.day_no,
                   s.final_date as fin_d,
                   r.grade,
                   r.race_no,
                   r.is_final,
                   r.is_prefinal,
                   e.frame_no,
                   e.course,
                   e.slit_adj,
                   e.finish_rank,
                   e.fault_code,
                   e.fault_level

              FROM Race_entries e
              JOIN Races r  ON e.race_id  = r.race_id
              JOIN Venues v ON e.venue_id = v.venue_id
              JOIN Series_index s ON r.series_id = s.series_id
             WHERE e.date BETWEEN ? AND ?
               AND r.status  = 'held' 
              """

        exec_r              = self.exclude_rookie[0]
        add_sql, add_params = self._build_filter_clause(exec_r)
        sql                += add_sql
        sql                += " ORDER BY e.date ASC, e.race_no ASC"
        params              = [self.date_from, self.date_to] +add_params

        return dal.fetch_all(sql, tuple(params)) or []

    # ------------------------------------------------------
    def _q_relative_others(self):

        sql_base= """
            WITH base AS (  SELECT e.race_id,
                                   e.course,
                                   e.slit_adj,
                                   e.finish_rank,
                                   e.fault_code,
                                   e.fault_level

                              FROM Race_entries e 
                              JOIN        Races r ON  e.race_id = r.race_id
                              JOIN       Venues v ON e.venue_id = v.venue_id

                             WHERE e.date BETWEEN ? AND ?
                               AND r.status       = 'held'
                               AND e.finish_rank != 0
                           AND NOT e.fault_code  IN ('F','L','K')
                           AND NOT (     e.fault_code  = 'S'
                                     AND e.fault_level =  0 )
                   """

        sql_own = """
              ) SELECT course,
                       COUNT(*)                                         AS starts,
                       SUM(CASE WHEN finish_rank = 1 THEN 1 ELSE 0 END) AS win1,
                       SUM(CASE WHEN finish_rank = 2 THEN 1 ELSE 0 END) AS win2,
                       SUM(CASE WHEN finish_rank = 3 THEN 1 ELSE 0 END) AS win3,
                       SUM(CASE WHEN finish_rank = 4 THEN 1 ELSE 0 END) AS win4,
                       SUM(CASE WHEN finish_rank = 5 THEN 1 ELSE 0 END) AS win5,
                       SUM(CASE WHEN finish_rank = 6 THEN 1 ELSE 0 END) AS win6,
                       SUM(slit_adj)                                    AS st_sum
                  FROM base

              GROUP BY course
                  """

        sql_oths = """
               ) SELECT e.race_id,
                        e.player_id,
                        e.course,
                        e.finish_rank,
                        e.fault_code,
                        e.fault_level,
                        e.win_move

                   FROM Race_entries e
                   JOIN base bs ON bs.race_id = e.race_id
                    """

        add_sql, add_param = self._build_filter_clause(False)
        sql_own   = (sql_base +add_sql +sql_own)
        rk_sql    = self._build_exclude_rookie_clause() if self.exclude_rookie[1] else ""
        sql_oths  = sql_base +add_sql +sql_oths +rk_sql +" ORDER BY e.race_id, e.course"
        params    = [self.date_from, self.date_to] +add_param

        own_rows  = dal.fetch_all(sql_own,  tuple(params))
        oths_rows = dal.fetch_all(sql_oths, tuple(params))

        return (own_rows, oths_rows)

    # ------------------------------------------------------
    def _packing_by_grade(self, rows, point_up:bool=False):  # ｸﾞﾚｰﾄﾞ別選手成績一覧

        out = { g:{   "starts":0,  "series":0,
                       "final":0,  "prefin":0, 
                     "victory":0,
                      "sc_ave":0,  "st_ave":0,
                         "F_L":0,  "S":0,  "K":0,
                          "r1":0, "r2":0, "r3":0,
                          "r4":0, "r5":0, "r6":0  } for g in ["ALL","SG","G1","G2","G0"] }

        cnts = { g:{ "sc_sum":0, "st_sum":0,
                     "sc_cnt":0, "st_cnt":0, "series":set() } for g in ["ALL","SG","G1","G2","G0"] }

        for _,_,title,_,_,grade,_,is_final, is_pre,_,_,s_adj, rank, f_code, f_level in rows:

            if   grade ==    5 : targets = ["ALL", "SG"]
            elif grade in (4,3): targets = ["ALL", "G1"]
            elif grade ==    2 : targets = ["ALL", "G2"]
            elif grade in (1,0): targets = ["ALL", "G0"]

            for gr in targets:
                o = out[gr]
                c = cnts[gr]

                c["series"].add(title)
                o["starts"] += 1     if not (f_code in ('S','K','L',) and f_level == 0) else 0
                c["st_sum"] += s_adj if (f_code not in ('F','L')) and s_adj else 0
                c["st_cnt"] += 1     if (f_code not in ('F','L')) and s_adj else 0

                if point_up:
                    pts, cnt = self._point_for(title, grade, is_final, rank, f_level)
                else:   # grade別成績にgrade加点しない
                    pts, cnt = self._point_for(title, 0,     is_final, rank, f_level) 
                c["sc_sum"] += pts
                c["sc_cnt"] += cnt

                if f_code  in ('F','L')  : o["F_L"]      += 1
                if f_code  in ('S')      : o["S"]        += 1
                if f_code  in ('K')      : o["K"]        += 1
                if rank  in (1,2,3,4,5,6): o[f"r{rank}"] += 1
                if is_final:
                    o["final"] += 1
                    if rank == 1: o["victory"] += 1
                if is_pre:
                    o["prefin"] += 1

        for c, o in zip(cnts.values(), out.values()):
            o["series"] = len(c["series"]) if c["series"] else 0

            if c["sc_cnt"] > 0: o["sc_ave"] = c["sc_sum"] / c["sc_cnt"]
            if c["st_cnt"] > 0: o["st_ave"] = c["st_sum"] / c["st_cnt"]

        return out

    # ------------------------------------------------------
    def _packing_by_course(self, rows):

        out = { c:{ "cnt":0, "st_ave":0, "sc_ave":0, "F_L":0,
                   "rate":{rk:0 for rk in range(1,7)}         } for c in range(0,7) }

        sum = { c:{ "st":0, "rk":{rk:0 for rk in range(1,7)}  } for c in range(0,7) }

        sc_sum, sc_cnt = 0, 0

        for _,_,title,_,_,grade,_,is_final,_,_,c, s_adj, rank, f_code, f_level in rows:

            pts, cnt = self._point_for(title, grade, is_final, rank, f_level)
            sc_cnt += cnt
            sc_sum += pts

            if f_code in ["F","L"] and c: out[c]["F_L"] += 1 
            if f_code in ["F","L","K"]:   continue

            out[c]["cnt"] += 1
            out[0]["cnt"] += 1
            sum[c]["st"]  += s_adj if s_adj else 0
            sum[0]["st"]  += s_adj if s_adj else 0

            if rank:
                sum[c]["rk"][rank] += 1
                sum[0]["rk"][rank] += 1

        out[0]["sc_ave"] = f"{(sc_sum / sc_cnt):.2f}" if sc_cnt else 0.0

        for c in range(0,7):
            out[c]["st_ave"] = f"{(sum[c]['st'] / out[c]['cnt']):.2f}" if out[c]['cnt'] else 0.0
            for r in range(1,7):
                out[c]["rate"][r] = (sum[c]["rk"][r] / out[c]["cnt"]) if out[c]['cnt'] else 0.0

        return dict(out)

    # ------------------------------------------------------
    def _packing_by_series(self, rows):

        out         = [{},{},{}]
        cnts, sum   = 0, 0
        series      = {}
        prev_series = None
        for d, vid, title, day_no, fin_d, grade, r_no, final, prefnl, frn, cour, s_adj, rank, fcode, flevel in rows:

            year = to_date(d).year
            if year not in out[0]:
                out[0][year] = []
                if prev_series:
                    series["intvl"] = (to_date(series["start"]) -to_date(prev_series["end"])).days
                if series:
                    if series["fin_d"] != series["end"]:
                        series["d_pack"][tommorow(series["end"])] = [{ 
                                               "date":tommorow(series["end"]),
                                               "day_no":0, "r_no":None,
                                               "final":0, "prefnl":0,
                                               "frn":0, "cour":"", "s_adj":"", "finish":""  }]
                    out[0][s_year].append(series)
                prev_series = None
                series = { "start":d, "end":d, "vid":vid, "title":title, "grade":grade,
                           "fin_d":fin_d, "intvl":None, "results":[], "slots":[], "d_pack":{} }
                s_year = year

            if ( to_date(d) >= to_date(series["start"])+timedelta(days=9) or
                (to_date(d) >= to_date(series["end"  ])+timedelta(days=2) and
                                                     series["title"] != title) ):
                if series["fin_d"] != series["end"]:
                    series["d_pack"][tommorow(series["end"])] = [{ 
                                               "date":tommorow(series["end"]),
                                               "day_no":0, "r_no":None, "final":0, "prefnl":0,
                                               "frn":0, "cour":"", "s_adj":"", "finish":""   }]
                if prev_series:
                    series["intvl"] = (to_date(series["start"]) -to_date(prev_series["end"])).days
                out[0][s_year].append(series)
                prev_series = series
                series = { "start":d, "end":d, "vid":vid, "title":title, "grade":grade,
                           "fin_d":fin_d, "intvl":None, "results":[], "slots":[], "d_pack":{} }
                s_year = year

            series["end"] = d
            if d not in series["d_pack"]:
                series["d_pack"][d] = []
            series["results"].append([grade, final, rank, fcode, flevel, s_adj])
            series["d_pack"][d].append({ "date":d, "day_no":day_no, "r_no":r_no,
                                         "final":final, "prefnl":prefnl, "frn":frn,
                                         "cour":cour if cour  else "",
                                         "s_adj":s_adj if s_adj else None,
                                         "finish":( rank if rank  else 
                                                    fcode if fcode != "S" else
                                                    f"S{flevel}" if flevel !=2 else "妨" ) })

            pts, cnt = self._point_for(title, grade, final, rank, flevel)
            sum += pts ;cnts += cnt

            season = self._to_season(d)
            if season not in out[2]:
                out[2][season] = [{"results":[], "title":title }]
            out[2][season][0]["results"].append([grade, final, rank, fcode, flevel, s_adj])

        out[1]["sc_total"] = (sum / cnts) *5 if cnts else 0

        return out

    # ------------------------------------------------------
    def _repacking_index(self, rows):

        for year, values in rows[0].items():
            for seri in values:
                for day, values in seri["d_pack"].items(): 
                    seri["slots"].extend(values)
                    if len(seri["d_pack"][day]) == 1:
                        seri["slots"].append({ "date":None, "day_no":None, "r_no":None,
                                               "final":0, "prefnl":0,
                                               "frn":0, "cour":"", "s_adj":"", "finish":""  })

                while len(seri["slots"]) < 14:
                    seri["slots"].append({ "date":None, "day_no":None, "r_no":None,
                                           "final":0, "prefnl":0,
                                           "frn":0, "cour":"", "s_adj":"", "finish":""  })

                seri.pop("d_pack", None)

        return rows[0]

    # ------------------------------------------------------
    def _repacking_trend(self, rows):

        out    = []
        cumltv = dict( sr_cnt=5, st_cnt=0,
                       sr_sum=0 if self.per_season else rows[1]["sc_total"], st_sum=0 )
        rows = rows[2] if self.per_season else rows[0]
        for year, values in rows.items():
            for idx, v in enumerate(values):
                title  = v["title"]
                single = dict(sr_cnt=0, st_cnt=0, sr_sum=0, st_sum=0)
                has_F  = False

                for grade, is_final, rank, f_code, f_level, s_adj in v["results"]:

                    if (f_code == 'F') or (f_code == 'L' and f_level != 0): has_F = True
                    pts, cnt = self._point_for(title, grade, is_final, rank, f_level)

                    single["sr_cnt"] += cnt
                    single["sr_sum"] += pts
                    single["st_cnt"] += 1     if (f_code not in ('F','L')) and s_adj else 0 
                    single["st_sum"] += s_adj if (f_code not in ('F','L')) and s_adj else 0 

                cumltv["sr_cnt"] += single["sr_cnt"] ;cumltv["sr_sum"] += single["sr_sum"]
                cumltv["st_cnt"] += single["st_cnt"] ;cumltv["st_sum"] += single["st_sum"]
 
                sr_single = (single["sr_sum"] / single["sr_cnt"]) if single["sr_cnt"] else 0
                sr_cumltv = (cumltv["sr_sum"] / cumltv["sr_cnt"]) if cumltv["sr_cnt"] else 0
                st_single = (single["st_sum"] / single["st_cnt"]) if single["st_cnt"] else None
                st_cumltv = (cumltv["st_sum"] / cumltv["st_cnt"]) if cumltv["st_cnt"] else None

                out.append( { "sr_cumltv": sr_cumltv,  "sr_single": sr_single,
                              "st_cumltv": st_cumltv,  "st_single": st_single,
                                  "label": str(idx),       "has_F": has_F,      
                                  "grade": grade                               } )

        return out

    # ------------------------------------------------------
    def _packing_distribute(self, rows):

        own_cnt  = {c:{rk:0 for rk in range(1,7)} for c in range(1,7)}
        oth_cnt  = {mc:{oc:{rk:0 for rk in range(1,7)} for oc in range(1,7)} for mc in range(1,7)}
        oth_by_r = {mc:{mrk:{oc:{rnk:0 for rnk in range(1,7)} 
                              for oc in range(1,7)} for mrk in range(1,7)} for mc in range(1,7)}
        win_move = {mc:{oc:{wm:0 for wm in WIN_MVS.keys()}
                              for oc in range(1,7)} for mc in range(1,7)}
        subj_wm  = {sc:{sr:{c:{wm:0 for wm in WIN_MVS.keys()} for c in range(1,7)}
                              for sr in range(1,7)} for sc in range(1,7)}
        starts   = {c:0 for c in range(0,7)} 

        by_race  = defaultdict(list)

        for r in rows:
            rid = r["race_id"]
            by_race[rid].append(r)

        for rid, entries in by_race.items():
            subj = None
            for ent in entries:
                if ent["player_id"] == self.player_id:
                    subj = ent
                    break
            if subj is None: continue

            subj_c = subj["course"]      or 0
            subj_r = subj["finish_rank"] or 0

            if subj_c not in range(1,7): continue
            if subj_r not in range(1,7): continue

            starts[subj_c]          += 1
            starts[0]               += 1
            own_cnt[subj_c][subj_r] += 1

            for ent in entries:
                if ent["finish_rank"] == 1:
                    c  = ent["course"] or 0
                    wm = ent["win_move"]
                    for key, values in WIN_MVS.items():
                        if wm in values: wm = key 
                    if c in range(1, 7) and wm not in (None, ""):
                        win_move[subj_c][c][wm] += 1
                        subj_wm[subj_c][subj_r][c][wm] += 1
                    break

            for ent in entries:
                cou = ent["course"]      or 0
                rk  = ent["finish_rank"] or 0

                if cou not in range(1, 7): continue
                if rk  not in range(1, 7): continue
                if cou ==     subj_c:      continue

                oth_cnt[subj_c][cou][rk]          += 1
                oth_by_r[subj_c][subj_r][cou][rk] += 1

        return {  "own_cnt": dict(own_cnt),
                  "oth_cnt": dict(oth_cnt),
                 "oth_by_r": dict(oth_by_r),
                 "win_move": dict(win_move),
                  "subj_wm": dict(subj_wm),
                   "starts": dict(starts),    }

    # ------------------------------------------------------
    def _packing_graph(self, rows1, rows2):

        own = {c:{   "rate":{rnk:0 for rnk in range(1,4)},
                   "st_ave":None,
                   "starts":0,                             } for c in range(0,7)}
        oth = {mc:{oc:{rnk:0 for rnk in range(1,4)} for oc in range(1,7)} for mc in range(1, 7)}
        cnt = {mc:{oc:{rnk:0 for rnk in range(1,4)} for oc in range(1,7)} for mc in range(1, 7)}
        cnt_st = {mc:{oc:0  for oc in range(1,7)} for mc in range(1,7)}

        for r in rows1:
            c  = r["course"] or 0
            s  = r["starts"] or 0
            st = r["st_sum"] or 0

            own[c]["rate"][1] = (r["win1"] / s) if s else 0.0 ; own[0]["rate"][1] += r["win1"]
            own[c]["rate"][2] = (r["win2"] / s) if s else 0.0 ; own[0]["rate"][2] += r["win2"]
            own[c]["rate"][3] = (r["win3"] / s) if s else 0.0 ; own[0]["rate"][3] += r["win3"]
            own[c]["starts"]  = s                             ; own[0]["starts"]  += s
            own[c]["st_ave"]  = (st        / s) if s else None

        own[0]["rate"][1] = own[0]["rate"][1] / own[0]["starts"] *100 if own[0]["rate"][1] else 0
        own[0]["rate"][2] = own[0]["rate"][2] / own[0]["starts"] *100 if own[0]["rate"][2] else 0
        own[0]["rate"][3] = own[0]["rate"][3] / own[0]["starts"] *100 if own[0]["rate"][3] else 0

        races = defaultdict(list)
        for rec in rows2:
            r_id = rec["race_id"]
            races[r_id].append(rec)

        for lst in races.values():
            mc = None
            for p in lst:
                if p["player_id"] == self.player_id:
                    mc = p["course"]
                    break
            if not mc or not (1 <= mc <= 6): continue

            for p in lst:
                if p["player_id"] == self.player_id: continue

                rank = p["finish_rank"]
                oc   = p["course"]
                if rank is None: continue

                cnt_st[mc][oc] += 1
                if rank == 1: cnt[mc][oc][1] += 1
                if rank == 2: cnt[mc][oc][2] += 1
                if rank == 3: cnt[mc][oc][3] += 1

        for mc in range(1,7):
            for oc in range(1,7):
                if mc == oc: continue
                s = cnt_st[mc][oc]

                oth[mc][oc][1] = (cnt[mc][oc][1] / s) if s else 0.0
                oth[mc][oc][2] = (cnt[mc][oc][2] / s) if s else 0.0
                oth[mc][oc][3] = (cnt[mc][oc][3] / s) if s else 0.0

        return {"own":dict(own), "oth":dict(oth)}

    # --------------- ｵﾌﾟｼｮﾝSQL, params作成 ----------------
    def _build_filter_clause(self, excl_rookie:bool=False):

        sql, params = [], []

        if self.option["flying"]:
            parts, param = self._build_flying_clause()
            if parts:
                sql.append(parts)
                params.extend(param)
        if self.option["not_flying"]:
            parts, param = self._build_flying_clause(not_f=True)
            if parts:
                sql.append(parts)
                params.extend(param)

        for key in self.option.keys():

            tpl = self.parts.get(key)
            if not tpl: continue
            parts, param = tpl
            sql.append(parts)

            if   callable(param):                  params.extend(param(self))
            elif isinstance(param, (list, tuple)): params.extend(param)
            elif param is not None:                params.append(param)

        if excl_rookie:
            frag = self._build_exclude_rookie_clause()
            sql.append(frag)

        return "".join(sql), params

    # ----------------- ﾌﾗｲﾝｸﾞﾌｨﾙﾀSQL作成 ------------------
    def _build_flying_clause(self, not_f:Optional[bool]=False):

        rows = dal.fetch_all(
            """
            SELECT date
              FROM Race_entries
             WHERE player_id  = ?
               AND fault_code ='F'
               AND date BETWEEN ? AND ?
            """,
            (self.player_id, self.date_from, self.date_to) ) or []

        wins = []

        for (d_str,) in rows:
            f_date           = to_date(d_str)
            _start, term_end = self._calc_term_bounds_for_date(f_date)
            start            = max(  f_date, to_date(self.date_from))
            end              = min(term_end, to_date(self.date_to  ))
            if start <= end: wins.append((start, end))

        if not wins: 
            if not_f: return         "", []
            else:     return " AND 1=0", []

        wins.sort(key=lambda x:x[0])
        merged = []

        for start, end in wins:
            if not merged or start > merged[-1][1]: merged.append([start, end])
            else:                                   merged[-1][1] = max(merged[-1][1], end)

        if not_f:
            frag = " AND NOT (" +" OR ".join(["(r.date BETWEEN ? AND ?)"] *len(merged)) +")"
        else:
            frag = " AND (" +" OR ".join(["(r.date BETWEEN ? AND ?)"] *len(merged)) +")"
            
        params = []

        for start, end in merged:
            params.extend([start.isoformat(), end.isoformat()])

        return frag, params

    # --------------------------------------------
    def _build_exclude_rookie_clause(self):

        frag = """
            AND e.player_id IN ( SELECT p.player_id
                                   FROM Players p
                                  WHERE p.regist_period < 133 +CAST(
                                                      ( (strftime('%Y','now')-2026)*12
                                                       +(strftime('%m','now')-11  )-24 ) / 6 
                                                                                AS INTEGER ) )
               """
        return frag

    # --------------------------------------------
    def _calc_term_bounds_for_date(self, d:date):

        y, m = d.year, d.month
        if 5 <= m <= 10: return (date(y, 5, 1), date(y,10,31))
        if      m >= 11: return (date(y,11, 1), date(y+1,4,30))

        return (date(y-1,11, 1), date(y, 4,30))
    # --------------------------------------------
    def _to_season(self, d:str):

        if 5 <= to_date(d).month <= 10: return f"{to_date(d).year}_1"
        if      to_date(d).month >= 11: return f"{to_date(d).year}_2"

        return f"{to_date(d).year-1}_2"

    # --------------------------------------------
    def _point_for( self, title:str, grade:int, is_final:int, rank:int, f_level:int):

        if f_level == 0 or rank == 0: return 0, 0

        if title.strip() in BT_KEY: tbl = P_G12_FIN if is_final else P_G12_PRE
        elif grade in (2, 3, 4):    tbl = P_G12_FIN if is_final else P_G12_PRE
        elif grade ==  5:           tbl = P_SG_FIN  if is_final else  P_SG_PRE
        else:                       tbl = P_GEN_FIN if is_final else P_GEN_PRE

        return tbl[rank or 0], 1