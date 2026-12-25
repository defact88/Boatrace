
/*-------------------------------------------------------------------------------------*/
CREATE TABLE Players(

  player_id      INTEGER PRIMARY KEY,
  name           TEXT    NOT NULL,
  name_kana      TEXT    NOT NULL,
  sex            TEXT    NOT NULL,
  age            INTEGER,
  regist_period  INTEGER NOT NULL,
  regions        TEXT,
  height         INTEGER NOT NULL,
  weight         INTEGER NOT NULL,
  blood_type     TEXT    NOT NULL,
  birthday       DATE    NOT NULL,
  birthplace     TEXT,
  flying_st      INTEGER NOT NULL DEFAULT 0,
  late_st        INTEGER NOT NULL DEFAULT 0,
  class_now      TEXT,
  schedule_today TEXT,
  schedule_1     TEXT,
  schedule_2     TEXT,
  schedule_3     TEXT,
  schedule_4     TEXT,
  comment        TEXT,
  retirement     INTEGER,
  penalty_point  INTEGER,
  penalty_rate   REAL

  CHECK(sex IN ('男','女'))

);

CREATE INDEX IF NOT EXISTS idx_players_player_id
                        ON Players(player_id);

/*-------------------------------------------------------------------------------------*/
CREATE TABLE Season_result(

  player_id      INTEGER NOT NULL REFERENCES Players(player_id),
  year           INTEGER NOT NULL,
  season         INTEGER NOT NULL,
  class_in       TEXT    NOT NULL,
  starts         INTEGER,
  score_ave      INTEGER,
  penalty_point  INTEGER,
  penalty_rate   REAL,
  top2_ave       INTEGER,
  ST_ave         INTEGER,
  overall_rating INTEGER,

  PRIMARY KEY(player_id, year, season),

  CHECK(season IN (1,2))
);

CREATE INDEX IF NOT EXISTS idx_season_result_search 
                        ON Season_result(year, season, player_id);

/*-------------------------------------------------------------------------------------*/
CREATE TABLE Venues(

  venue_id    INTEGER PRIMARY KEY,
  venue_name  TEXT NOT NULL,
  upd_motor   DATE NOT NULL,
  upd_boat    DATE NOT NULL,
  home_region TEXT NOT NULL,
  water_type  TEXT,
  direction   TEXT
);

CREATE INDEX IF NOT EXISTS idx_venues_venue_id
                        ON Venues(venue_id);

/*-------------------------------------------------------------------------------------*/
CREATE TABLE Races(

  race_id      INTEGER PRIMARY KEY,
  date         DATE    NOT NULL,
  venue_id     INTEGER NOT NULL,
  series_id    INTEGER,
  series_title TEXT    NOT NULL,
  grade        INTEGER,
  day_no       INTEGER NOT NULL,
  race_no      INTEGER NOT NULL,
  race_title   TEXT,
  is_prefinal  INTEGER DEFAULT 0,
  is_final     INTEGER DEFAULT 0,
  all_ladies   INTEGER DEFAULT 0,
  distance     INTEGER,
  stabilizer   INTEGER NOT NULL DEFAULT 0,
  weather      TEXT,
  wind_dir     TEXT,
  wind_spd     INTEGER,
  wave_hgt     INTEGER,
  status       TEXT    NOT NULL DEFAULT 'held',

  CHECK(race_no BETWEEN 1 AND 12)
);

CREATE INDEX IF NOT EXISTS idx_races_race_id
                        ON Races(race_id);

CREATE INDEX IF NOT EXISTS idx_races_d_v_r
                        ON Races(date, venue_id, race_no);

CREATE INDEX IF NOT EXISTS idx_races_venue_date_status
                        ON Races(venue_id, date, status, is_final);

/*------------------------------------------------------------------------------------*/
CREATE TABLE Race_entries(

  entry_id    INTEGER PRIMARY KEY,
  race_id     INTEGER NOT NULL,
  race_no     INTEGER NOT NULL,
  venue_id    INTEGER NOT NULL,
  date        DATE    NOT NULL,
  frame_no    INTEGER NOT NULL,
  player_id   INTEGER NOT NULL,
  course      INTEGER,
  win_move    TEXT, 
  finish_rank INTEGER,
  fault_code  TEXT    NOT NULL DEFAULT 'N',
  fault_level INTEGER,
  motor_no    INTEGER NOT NULL,
  boat_no     INTEGER NOT NULL,
  slit_ADJ    INTEGER,
  race_time   TEXT,

  CHECK(frame_no    BETWEEN 1 AND 6),
  CHECK(fault_code  IN ('N','F','L','S','K')),
  CHECK(fault_level IN (0,1,2))
);

CREATE INDEX IF NOT EXISTS idx_entries_race_id
                        ON Race_entries(race_id);

CREATE INDEX IF NOT EXISTS idx_entries_entry_id
                        ON Race_entries(entry_id);

CREATE INDEX IF NOT EXISTS idx_entries_venue_id
                        ON Race_entries(venue_id);

CREATE INDEX IF NOT EXISTS idx_entries_player_id
                        ON Race_entries(player_id);

CREATE INDEX IF NOT EXISTS idx_entries_d_v_r
                        ON Race_entries(date, venue_id, race_no);

CREATE INDEX IF NOT EXISTS idx_entries_pid_date
                        ON Race_entries(player_id, date, race_id);

CREATE INDEX IF NOT EXISTS idx_entries_performance 
                        ON Race_entries(player_id, finish_rank, fault_code);

/*-------------------------------------------------------------------------------------*/
CREATE TABLE Race_programs(

  entry_id      INTEGER  PRIMARY KEY,
  date          DATE     NOT NULL,
  venue_id      INTEGER  NOT NULL,
  series_id     INTEGER,
  held_type     INTEGER,
  series_title  TEXT     NOT NULL,
  grade         INTEGER,
  day_no        INTEGER  NOT NULL,
  race_no       INTEGER  NOT NULL,
  race_title    TEXT     NOT NULL,
  all_ladies    INTEGER           DEFAULT 0,
  deadline_vote DATETIME NOT NULL,

  frame_no      INTEGER  NOT NULL,
  player_id     INTEGER  NOT NULL REFERENCES Players(player_id),
  weight_tdy    REAL     NOT NULL,
  motor_no      INTEGER  NOT NULL,
  boat_no       INTEGER  NOT NULL,
  motor_ave     REAL     NOT NULL,
  boat_ave      REAL     NOT NULL,
  is_absent     INTEGER  NOT NULL DEFAULT 0,

  UNIQUE(entry_id, player_id)
);

CREATE INDEX IF NOT EXISTS idx_programs_entry_id
                        ON Race_programs(entry_id);

CREATE INDEX IF NOT EXISTS idx_programs_venue_id
                        ON Race_programs(venue_id);

CREATE INDEX IF NOT EXISTS idx_programs_player_id
                        ON Race_programs(player_id);

CREATE INDEX IF NOT EXISTS idx_programs_venue_series_date
                        ON Race_programs (venue_id, series_title, date);

CREATE INDEX IF NOT EXISTS idx_programs_series_id
                        ON Race_programs(series_id);

CREATE INDEX IF NOT EXISTS idx_programs_date_venue_pid
                        ON Race_programs (date, venue_id, player_id, race_no);

/*-------------------------------------------------------------------------------------*/
CREATE TABLE Before_info(

  race_id     INTEGER,
  entry_id    INTEGER PRIMARY KEY,
  venue_id    INTEGER NOT NULL,
  date        DATE    NOT NULL,
  race_no     INTEGER NOT NULL,
  lap_reduct  INTEGER NOT NULL DEFAULT 0,
  stabilizer  INTEGER NOT NULL DEFAULT 0,
  weather     TEXT,
  wind_dir    TEXT,
  wind_spd    INTEGER,
  wave_hgt    INTEGER,

  player_id   INTEGER NOT NULL,
  frame_no    INTEGER NOT NULL,
  is_absent   INTEGER NOT NULL DEFAULT 0,
  course      INTEGER,

  exhibition  REAL,
  slit_ADJ    REAL,
  tilt        REAL,
  rep_parts   TEXT,

  CHECK(frame_no BETWEEN 1 AND 6),
  CHECK(course   BETWEEN 1 AND 6)
);

CREATE INDEX IF NOT EXISTS idx_before_info_race_id
                        ON Before_info(race_id);

CREATE INDEX IF NOT EXISTS idx_before_info_entry_id
                        ON Before_info(entry_id);

CREATE INDEX IF NOT EXISTS idx_before_info_player_id
                        ON Before_info(player_id);

CREATE INDEX IF NOT EXISTS idx_before_d_v_r
                        ON Before_info(date, venue_id, race_no);

/*-------------------------------------------------------------------------------------*/

COMBOS = { "3T":[f"combo_{''.join(n)} REAL" for n in itertools.permutations('123456', 3)],
           "3F":[f"combo_{''.join(n)} REAL" for n in itertools.combinations('123456', 3)],
           "2T":[f"combo_{''.join(n)} REAL" for n in itertools.permutations('123456', 2)],
           "2F":[f"combo_{''.join(n)} REAL" for n in itertools.combinations('123456', 2)],
           "TT":[f"combo_{n} REAL" for n in '123456'],
           "FF":[f"combo_{n} TEXT" for n in '123456'],
           "KK":[f"combo_{''.join(n)} TEXT" for n in itertools.combinations('123456', 2)], }

CREATE TABLE Odds_{bet_type}(

  race_id  INTEGER PRIMARY KEY,
  date     DATE    NOT NULL,
  venue_id INTEGER NOT NULL,
  race_no  INTEGER NOT NULL,
  ',\n  '.join(COMBOS[bet_type])

);

CREATE UNIQUE INDEX IF NOT EXISTS odds_{bet_type}_race_id
                               ON Odds_{bet_type}(race_id);

/*-------------------------------------------------------------------------------------*/
CREATE TABLE Payouts(

  race_id    INTEGER,
  date       DATE    NOT NULL,
  venue_id   INTEGER NOT NULL,
  race_no    INTEGER NOT NULL,

  status     TEXT, -- 同着が無ければ 1レースに対して1レコード(status='normal')のみ

  -- status = 'normal'「通常」    対象賭式成立: combo_xx = 該当組式(nnn or nn or n), payout_xx = 該当payout
  -- status = 'normal'「通常」  対象賭式不成立: combo_xx =  0,                       payout_xx = None 
  -- status = 'normal'「特払い」発生時対象賭式: combo_xx =  8,                       payout_xx = 70
  -- status = 'normal'「的中無」      対象賭式: combo_xx =  8,                       payout_xx = None
  -- status = 'tie_x' 「同着」  発生時対象賭式: combo_xx = 該当組式(nnn or nn or n), payout_xx = 該当payout
  -- status = 'tie_x' 「同着」発生時対象外賭式: combo_xx =  9,                       payout_xx = None

  combo_3T   INTEGER NOT NULL,
  combo_3F   INTEGER NOT NULL,
  combo_2T   INTEGER NOT NULL,
  combo_2F   INTEGER NOT NULL,
  combo_TT   INTEGER NOT NULL,
  combo_FF1  INTEGER NOT NULL,
  combo_FF2  INTEGER NOT NULL,
  combo_KK1  INTEGER NOT NULL,
  combo_KK2  INTEGER NOT NULL,
  combo_KK3  INTEGER NOT NULL,

  payout_3T  INTEGER,
  payout_3F  INTEGER,
  payout_2T  INTEGER,
  payout_2F  INTEGER,
  payout_TT  INTEGER,
  payout_FF1 INTEGER,
  payout_FF2 INTEGER,
  payout_KK1 INTEGER,
  payout_KK2 INTEGER,
  payout_KK3 INTEGER,

  PRIMARY KEY (race_id, status)

  CHECK( status IN ('normal', 'tie_1', 'tie_2') )

);

CREATE UNIQUE INDEX IF NOT EXISTS payouts_race_id
                               ON Payouts(race_id, status);

CREATE INDEX IF NOT EXISTS payouts_d_v_r
                        ON Payouts(date, venue_id, race_no);

/*-------------------------------------------------------------------------------------*/
CREATE TABLE IF NOT EXISTS Oriten(

  entry_id          INTEGER PRIMARY KEY,
  date              DATE    NOT NULL,
  venue_id          INTEGER NOT NULL,
  race_no           INTEGER NOT NULL,
  frame_no          INTEGER NOT NULL,

  time_turning      REAL,
  time_acceleration REAL,
  time_lap          REAL

);

CREATE UNIQUE INDEX IF NOT EXISTS oriten_entry_id
                               ON Oriten(entry_id);

CREATE INDEX IF NOT EXISTS oriten_d_v_r
                        ON Oriten(date, venue_id, race_no);

/*-------------------------------------------------------------------------------------*/
CREATE TABLE Bet_record(

  date      DATE    NOT NULL,
  venue_id  INTEGER NOT NULL,
  race_no   INTEGER NOT NULL,
  race_id   INTEGER NOT NULL,
  bet_no    INTEGER NOT NULL,
  bet_id    INTEGER NOT NULL PRIMARY KEY,
  bet_type  TEXT    NOT NULL,
  combo     INTEGER NOT NULL,
  bet       INTEGER NOT NULL,

  CHECK(bet_type IN ('3T','3F','2T','2F','TT','FF','KK'))
);

/*-------------------------------------------------------------------------------------*/
CREATE TABLE IF NOT EXISTS Motor_Achievements(

  motor_id INTEGER PRIMARY KEY,
  venue_id INTEGER NOT NULL,
  motor_no INTEGER NOT NULL,
  rate_1st REAL,
  rate_2nd REAL,
  rate_3rd REAL
);

/*-------------------------------------------------------------------------------------*/
CREATE TABLE Series_index(

  series_id    INTEGER PRIMARY KEY,
  venue_id     INTEGER NOT NULL,
  series_title TEXT    NOT NULL,
  due_date     DATE    NOT NULL,
  final_date   DATE    NOT NULL

);

/*-------------------------------------------------------------------------------------*/
CREATE TABLE Daily_Overall(

    date      DATE PRIMARY KEY,
    all_venue TEXT,
    excld_edo TEXT
);

/*-------------------------------------------------------------------------------------*/
CREATE VIEW V_daily_schedule

  AS SELECT date,
            venue_id,
            MIN(series_title)  AS series_title,
            MIN(day_no)        AS day_no,
            MIN(grade)         AS grade,
            MIN(held_type)     AS held_type

       FROM Race_programs
   GROUP BY date, venue_id;

/*-------------------------------------------------------------------------------------*/
CREATE VIEW V_race_finish

  AS SELECT e.race_id,
            e.date,
            MAX(CASE WHEN e.course = 1 THEN e.finish_rank END) AS c1,
            MAX(CASE WHEN e.course = 2 THEN e.finish_rank END) AS c2,
            MAX(CASE WHEN e.course = 3 THEN e.finish_rank END) AS c3,
            MAX(CASE WHEN e.course = 4 THEN e.finish_rank END) AS c4,
            MAX(CASE WHEN e.course = 5 THEN e.finish_rank END) AS c5,
            MAX(CASE WHEN e.course = 6 THEN e.finish_rank END) AS c6

       FROM Race_entries e
      WHERE e.fault_code NOT IN ('F','L','K')
        AND(e.finish_rank IS NULL OR e.finish_rank != 0)
    AND NOT(e.fault_code   = 'S' AND e.fault_level  = 0)

   GROUP BY e.race_id, e.date;

/*-------------------------------------------------------------------------------------*/
