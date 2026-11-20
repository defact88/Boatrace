# -*- coding: utf-8 -*-
# C:\boatrace\UI\Helpers\selenium_buyer.py

from __future__       import annotations
from typing           import List, Optional, Tuple, Dict
from logging          import getLogger, FileHandler, Formatter, INFO
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by  import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support    import expected_conditions as EC
from selenium.common.exceptions    import TimeoutException, NoSuchElementException, NoAlertPresentException
import undetected_chromedriver as uc
import os, re, time, concurrent.futures, json

logger = getLogger(__name__)
logger.setLevel(INFO)

OUTPUT_JSON  = r"C:\boatrace\tmp\log\bet_log.json"
LOG_DIR      = r"C:\boatrace\tmp\log"
log_path     = os.path.join(LOG_DIR, "selenium.log")

fh = FileHandler(log_path, encoding='utf-8')
fh.setLevel(INFO)

formatter = Formatter('%(asctime)s - %(levelname)s - %(message)s')
fh.setFormatter(formatter)
logger.addHandler(fh)

TOP_PAGE     = "https://www.boatrace.jp"
LOGIN_URL    = f"{TOP_PAGE}/owpc/pc/login"

KACHISHIKI_SEL = { "TT":"#betkati1 a",
                   "FF":"#betkati2 a",
                   "2T":"#betkati3 a",
                   "2F":"#betkati4 a",
                   "KK":"#betkati5 a",
                   "3T":"#betkati6 a",
                   "3F":"#betkati7 a", }

KACHISHIKI_COLS = { "TT": 1,
                    "FF": 1,
                    "2T": 2,
                    "2F": 2,
                    "KK": 2,
                    "3T": 3,
                    "3F": 3, }

SEL_AMOUNT      = "#amount"
SEL_ADD_BTN     = "#regAmountBtn a"
SEL_COMP_BTN    = ".btnSubmit a"
SEL_CONF_AMT    = "#distamoTotal"
SEL_CONF_PW     = "#transferBetPassword"

#=====================================================================
class PurchaseError(Exception):
    def __init__(self, message: str = ""):
        super().__init__(message)
        logger.error(f"{type(self).__name__}: {message}")
class LoginError(PurchaseError): pass
class BetError(PurchaseError):   pass

#=====================================================================
class SeleniumBuyer:
    def __init__( self, kanyusha_no :Optional[str] = None,
                        ansyo_no    :Optional[str] = None,
                        auth_pw     :Optional[str] = None,
                        bet_pw      :Optional[str] = None,
                        headless    :bool          = False,
                        timeout     :int           = 5      ):

        self.kanyusha_no = kanyusha_no or os.environ.get("MBRACE_KANYUSHA", "")
        self.ansyo_no    = ansyo_no    or os.environ.get("MBRACE_ANSYO",    "")
        self.auth_pw     = auth_pw     or os.environ.get("MBRACE_AUTHPW",   "")
        self.bet_pw      = bet_pw      or os.environ.get("MBRACE_BETPW",    "")
        self.timeout     = timeout
        self._driver     = None

        missing = [ n for n, v in [ ("加入者番号", self.kanyusha_no),
                                    ("暗証番号",   self.ansyo_no),
                                    ("認証用PW",   self.auth_pw),
                                    ("購入用PW",   self.bet_pw)       ] if not v ]
        if missing:
            raise ValueError(f"未設定の認証情報: {', '.join(missing)}")

        self._force_kill_leftovers()

        opts = uc.ChromeOptions()
        opts.binary_location = (r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe")

        if headless: opts.add_argument("--headless=new")
        block_domains = [
           "MAP ://gunosy.com 127.0.0.1",
           "MAP *.yahoo.co.jp 127.0.0.1",
           "MAP *.googleadservices.com 127.0.0.1",
           "MAP *.doubleclick.net 127.0.0.1",
           "MAP *.googletagmanager.com 127.0.0.1",
           "MAP *.google-analytics.com 127.0.0.1",]

        opts.add_argument(f"--host-resolver-rules={','.join(block_domains)}")
        prefs = {
            "credentials_enable_service": False,
            "profile.password_manager_enabled": False,
            "autofill.credit_card_enabled": False
        }
        opts.add_experimental_option("prefs", prefs)

        opts.add_argument("--no-first-run")
        opts.add_argument("--no-default-browser-check")
        opts.add_argument("--restore-last-session=false") 
        opts.add_argument("--disable-session-crashed-bubble")
        opts.add_argument("--disable-notifications")
        opts.add_argument("--host-resolver-rules=MAP tr.gunosy.com 127.0.0.1")
        opts.add_argument("--disable-features=BraveShields")
        opts.add_argument("--disable-features=BraveRewards,BraveAds,BraveWallet")
        opts.add_argument("--disable-features=IsolateOrigins,site-per-process")
        opts.page_load_strategy = 'eager' 

        opts.add_argument("--force-device-scale-factor=0.9")

        self._driver = uc.Chrome(options=opts, version_main=155, use_subprocess=True)
        logger.info("Brave 起動完了")

    #-----------------------------------------------------------------
    def login(self, venue_id:int):

        time.sleep(0.2)
        self._close_extra_windows()
        self._navigate_to_bet_window()
        self._navigate_to_venue(venue_id)

        logger.info(f"ログイン/投票ウィンドウ遷移 完了")

    #-----------------------------------------------------------------
    def _navigate_to_bet_window(self):

        self._driver.set_window_size(1200, 950)
        self._driver.set_window_position(1000, 450)

        self._driver.get(TOP_PAGE)
        logger.info(f"トップページ アクセス →")

        handles_before = set(self._driver.window_handles)

        try:
            self._driver.find_element(By.ID,"commonHead").click()
            logger.info("「ログイン」ボタン検知 OK → クリック")
        except TimeoutException:
            logger.warning("「ログイン」ボタンク検知 NG")
        time.sleep(0.3)
        try:
            logger.info("ログインページ移行 OK → 入力開始")
            for fid, val in [ ("in_KanyusyaNo", self.kanyusha_no),
                              ("in_AnsyoNo",    self.ansyo_no),
                              ("in_PassWord",   self.auth_pw)     ]:
                self._driver.find_element(By.ID, fid).send_keys(val)

            handles_before = set(self._driver.window_handles)
            btn = self._wait(1).until(EC.element_to_be_clickable((By.NAME, "TENTP017A_2")))
            self._driver.execute_script("arguments[0].click();", btn)
            logger.info("「ログイン」ボタン クリック →")

        except TimeoutException:
            logger.info("ログインページ移行 NG")

        if len(self._driver.window_handles) == 1:
            try:
                self._driver.find_element(By.ID,"commonHead").click()
                logger.info("「投票」ボタン検知 OK → クリック")
            except TimeoutException:
                logger.warning("「投票」ボタンク検知 NG")

        try:
            self._wait(3).until(lambda d:set(d.window_handles) != handles_before)
            new_handle = (set(self._driver.window_handles) - handles_before).pop()
            self._driver.close()
            self._driver.switch_to.window(new_handle)
            logger.info(f"投票ウィンドウ切替 OK")

        except TimeoutException:
            raise LoginError("投票ウィンドウ切替 NG")

        try:
            self._wait(3).until(EC.presence_of_element_located((By.ID,"todayForm")))
            logger.info("場選択画面 遷移 OK")
        except TimeoutException:
            raise LoginError(f"場選択画面 遷移 NG: {self._driver.current_url}")

    #-----------------------------------------------------------------
    def _navigate_to_venue(self, venue_id:int):

        self._driver.set_window_size(1000, 700)
        self._driver.set_window_position(800, 300)

        selector = f"#jyo{venue_id:02d} a"

        logger.info(f"場選択実行: {venue_id} →")
        try:
            btn = self._wait(3).until( EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))
            btn.click()
        except Exception:
            logger.info(f"告知ウィンドウ確認→クローズ")
            try:
                cb = self._wait(3).until(EC.element_to_be_clickable(( By.CSS_SELECTOR,
                                                                          "#isAllread" )))
                cb.click()
                self._driver.find_element(By.ID ,"newsoverviewdispCloseButton").click()

            except Exception:
                raise LoginError("告知ウィンドウ クローズ失敗")
            try:
                btn = self._driver.find_element(By.CSS_SELECTOR, selector)
                btn.click()
            except Exception:
                raise LoginError("場選択ボタンクリック失敗")

        try:
            self._wait(3).until(lambda d:"betcom" in d.current_url or "nextrace" in d.current_url)
            time.sleep(0.2)
            logger.info(f"投票画面 遷移: OK")
        except TimeoutException:
            raise LoginError(f"投票画面 遷移: NG: {self._driver.current_url}")

    #-----------------------------------------------------------------
    def _select_race(self, race_no:int):

        selectors = [ f"a[data-race='{race_no}']",
                      f"a[data-raceno='{race_no}']",
                      f"li.raceTab:nth-child({race_no}) a",
                      f"//a[contains(text(),'{race_no}R')]", ]

        for sel in selectors:
            try:
                if sel.startswith("//"):
                    el = self._driver.find_element(By.XPATH, sel)
                else:
                    el = self._driver.find_element(By.CSS_SELECTOR, sel)
                el.click()
                time.sleep(0.1)
                logger.info(f"レース選択: OK ({race_no}R)")
                return
            except NoSuchElementException:
                continue

        logger.warning(f"レースタブ検知：NG ({race_no}R)")

    #-----------------------------------------------------------------
    def purchase_all( self, selected:List[Tuple], date_str:str, venue_id:int, race_no:int,
                                                                         dry_run:bool=True ):

        result = {"targets":None, "success":[],   "total":None,
                   "failed":[],   "skipped":[],   "balance":None, "dry_run":dry_run }
        bets   = []

        for item in selected:
            bet_type, key, label = item[0], item[1], item[2]
            lot                = item[3] if len(item) > 3 else ""

            bets.append((bet_type, key, label, lot))

        if not bets:
            logger.warning("購入対象 0 件 (入力値異常)")
            return result

        try:
            self._select_race(race_no)
        except Exception as e:
            logger.warning(f"レース選択失敗（続行）: {e}")

        result["targets"] = len(bets)
        total = 0

        for (bet_type, key, label, lot) in bets:
            try:
                self._add_one_bet(bet_type, key, lot)
                result["success"].append(f"{label}   {lot}00円")
                logger.info(f"ベット登録完了: {label} / {lot}口")
                total += lot
            except BetError as e:
                result["failed"].append(label)
                logger.error(f"ベット登録失敗: {label} → {e}")

        if not result["success"]:
            logger.warning("登録成功件数 0 件。購入を中止します")
            return result
        else:
            result["total"] = f"合計   {total}00円"
        try:
            self._click_comp_btn()
        except BetError as e:
            logger.error(f"「投票入力完了」実行エラー: {e}")
            result["failed"] += result["success"]
            result["success"] = []
            return result

        if dry_run:
            logger.info("[DRY RUN] 投票入力完了まで。最終確認画面へは進みません")
            return result

        try:
            self._confirm_and_vote(f"{total*100}")
            logger.info("購入完了")
        except BetError as e:
            logger.error(f"購入確定エラー: {e}")
            result["failed"] += result["success"]
            result["success"] = []

        result["balance"] = self.get_balance()

        return result

    #-----------------------------------------------------------------
    def _add_one_bet(self, bet_type:str, key:tuple, lot:int):

        wait      = self._wait(5)
        kachi_sel = KACHISHIKI_SEL.get(bet_type)

        if not kachi_sel:
            raise BetError(f"未対応賭式: {bet_type}")

        try:
            wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, kachi_sel))).click()
            time.sleep(0.1)
            logger.info(f"賭式選択: {bet_type} ({kachi_sel})")
        except TimeoutException:
            raise BetError(f"賭式ボタン検知異常: {kachi_sel}")

        n_cols = KACHISHIKI_COLS.get(bet_type, 1)
        boats  = list(key)

        if n_cols == 1:
            for boat in boats:
                sel = f"#regbtn_{boat}_1 a"
                try:
                    wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, sel))).click()
                    logger.info(f"艇番クリック: {boat}号艇 (列1)")
                except TimeoutException:
                    try:
                        self._driver.find_element(By.ID, f"regbtn_{boat}_1").click()
                    except NoSuchElementException:
                        raise BetError(f"艇番ボタン検知異常: {sel}")
        else:
            for col, boat in enumerate(boats[:n_cols], start=1):
                sel = f"#regbtn_{boat}_{col} a"
                try:
                    wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, sel))).click()
                    logger.info(f"艇番クリック: {boat}号艇 ({col}着列)")
                except TimeoutException:
                    try:
                        self._driver.find_element(By.ID, f"regbtn_{boat}_{col}").click()
                    except NoSuchElementException:
                        raise BetError(f"艇番ボタン検知異常: {sel}")

        try:
            amt_el = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, SEL_AMOUNT)))
            amt_el.clear()
            amt_el.send_keys(str(lot))
            logger.info(f"金額入力: {lot}（={lot*100}円）")
        except TimeoutException:
            raise BetError("金額フィールド検知異常")

        try:
            self._wait(5).until( lambda d:"off" not in ( d.find_element(
                                      By.ID, "regAmountBtn" ).get_attribute("class") or "" ) )
        except TimeoutException:
            raise BetError("「ベット追加」ボタン検知異常")
        try:
            wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, SEL_ADD_BTN))).click()
            time.sleep(0.1)
            logger.info("「ベット追加」クリック完了")
        except TimeoutException:
            raise BetError("「ベット追加」クリック異常")

    #-----------------------------------------------------------------
    def _click_comp_btn(self):

        try:
            self._wait(3).until( lambda d:"off" not in ( d.find_element(
                                 By.CSS_SELECTOR, ".btnSubmit").get_attribute("class") or "" ))
        except TimeoutException:
            raise BetError("「投票入力完了」ボタン検知異常")

        try:
            self._wait(3).until(EC.element_to_be_clickable((By.CSS_SELECTOR, SEL_COMP_BTN))).click()
            logger.info("「投票入力完了」クリック → 購入確認画面 待機中")
        except TimeoutException:
            raise BetError("「投票入力完了」クリック異常")

        try:
            self._wait(3).until(lambda d: "betconf" in d.current_url)
            time.sleep(0.1)
            logger.info(f"購入確認画面 遷移: OK")
        except TimeoutException:
            raise BetError(f"購入確認画面 遷移: NG {self._driver.current_url}")

    #-----------------------------------------------------------------
    def _confirm_and_vote(self, total_yen:int):

        wait = WebDriverWait(self._driver, 10)

        try:
            amt_el = wait.until(EC.element_to_be_clickable((By.ID, "amount")))
            amt_el.send_keys(str(total_yen))
            time.sleep(0.1)
            logger.info(f"購入金額入力: {total_yen}円")
        except TimeoutException:
            raise BetError("購入金額フィールド(#amount)検知異常")

        try:
            pw_el = wait.until(EC.element_to_be_clickable((By.ID, "pass")))
            pw_el.send_keys(self.bet_pw)
            time.sleep(0.1)
            logger.info("投票用パスワード入力完了")
        except TimeoutException:
            raise BetError("投票用PWフィールド(#pass)検知異常")

        try:
            vote_btn = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "#submitBet a")))
            vote_btn.click()
            logger.info("「投票」ボタンクリック")
            time.sleep(0.1)
        except TimeoutException:
            raise BetError("「投票」ボタン(#submitBet a)検知異常")

        ok_clicked = False
        ok_selectors = [ (By.XPATH,        "//a[normalize-space()='OK']"),
                         (By.XPATH,        "//button[normalize-space()='OK']"),
                         (By.CSS_SELECTOR, "#btnOK a"),
                         (By.CSS_SELECTOR, ".btnOk a"),
                         (By.CSS_SELECTOR, ".popupBtn a"),                      ]
        time.sleep(0.3)
        for by, sel in ok_selectors:
            try:
                ok_el = WebDriverWait(self._driver, 3).until(EC.element_to_be_clickable((by, sel)))
                ok_el.click()
                ok_clicked = True
                logger.info(f"「最終確認」ボタン検知異常: {sel}")
                break
            except (TimeoutException, NoSuchElementException):
                continue
        time.sleep(0.3)
        if not ok_clicked:
            try:
                WebDriverWait(self._driver, 3).until(EC.alert_is_present())
                self._driver.switch_to.alert().accept()
                ok_clicked = True
                logger.info("JS confirm ダイアログ OKクリック")
            except (TimeoutException, NoAlertPresentException):
                pass

        if not ok_clicked:
            logger.warning("「最終確認」ボタン実行エラー")

        logger.info(f"購入処理完了")

    #-----------------------------------------------------------------
    def _force_kill_leftovers(self):

        targets = ["chromedriver.exe", "undetected_chromedriver.exe", "brave.exe"]
        for target in targets:
            try:
                subprocess.run(['taskkill', '/IM', target, '/T'], capture_output=True, shell=True)
            except Exception:
                pass

    #-----------------------------------------------------------------
    def shutdown(self):
        if hasattr(self, '_driver') and self._driver:
            for h in self._driver.window_handles:
                    self._driver.switch_to.window(h)
                    self._driver.close()
            try:
                self._driver.quit()
            except Exception as e:
                logger.warning(f"Selenium終了中エラー: {e}")
            finally:
                self._driver = None

        logger.info("終了処理完了")

    #-----------------------------------------------------------------
    def _reset_brave_session(self):

        user_data    = r"C:\boatrace\tmp\Brave_profile\User Data"
        default_dir  = os.path.join(user_data, "Default")
        prefs_path   = os.path.join(default_dir, "Preferences")

        for fname in ["Last Session", "Last Tabs", "Current Session", "Current Tabs"]:
            fpath = os.path.join(default_dir, fname)
            if os.path.exists(fpath):
                try:
                    os.remove(fpath)
                    logger.info(f"セッションファイル削除: {fname}")
                except Exception as e:
                    logger.warning(f"削除失敗: {fname} ({e})")

        if os.path.exists(prefs_path):
            try:
                with open(prefs_path, encoding="utf-8") as f:
                    prefs = json.load(f)

                prefs.setdefault("profile", {})["exit_type"] = "normal"
                prefs.setdefault("profile", {})["exited_cleanly"] = True
                prefs.setdefault("profile", {})["restore_on_startup"] = 1 

                sessions = prefs.get("profile", {}).get("sessions", {})
                if sessions:
                    prefs["profile"]["sessions"] = {}

                with open(prefs_path, "w", encoding="utf-8") as f:
                    json.dump(prefs, f)
                logger.info("Braveセッション復元フラグ リセット")

            except Exception as e:
                logger.warning(f"Preferences 書換失敗: {e}")

    #-----------------------------------------------------------------
    def _close_extra_windows(self):

        handles = self._driver.window_handles

        if len(handles) > 1:
            logger.info(f"不要ウィンドウ {len(handles)-1}件 → 削除")
            current = self._driver.current_window_handle

            for h in handles:
                if h != current:
                    self._driver.switch_to.window(h)
                    self._driver.close()

            self._driver.switch_to.window(current)

    #-----------------------------------------------------------------
    def _wait(self, time:int):

        return WebDriverWait(self._driver, time)
    #-----------------------------------------------------------------
    def get_balance(self) -> str:

        try:
            time.sleep(0.5)
            el = self._driver.find_element(By.CSS_SELECTOR, "#currentBetLimitAmount")
            balance_str = el.text.strip()
            if balance_str:
                logger.info(f"残高取得成功: {balance_str}")
                return balance_str

            logger.warning("残高要素のテキス無し。")
            return "----"

        except Exception as e:
            logger.warning(f"残高取得エラー: {e}")
            return "----"

    # -----------------------------------------------------------------
    def execute_charge(self, amount:int, reload:bool) -> str:

        wait = self._wait(1)
        if not reload:
            try:
                deposit_tab = self._driver.find_element(By.ID, "gnavi01")
                deposit_tab.click()
                time.sleep(0.3)
                logger.info("「入金・精算」タブ クリッ")
            except Exception as e:
                raise BetError(f"「入金・精算」タブ クリック失敗: {e}")
            #===========
            try:
                nyukin_link = self._driver.find_element(By.CSS_SELECTOR, "#charge a")
                nyukin_link.click()
                time.sleep(0.3)
                logger.info("「入金」タブ クリック")
            except Exception as e:
                raise BetError(f"「入金」タブ クリック失敗: {e}")
            #===========
            try:
                unit_amount  = amount
                amount_input = self._driver.find_element(By.CSS_SELECTOR, "#chargeInstructAmt")
                amount_input.send_keys(str(unit_amount))
                time.sleep(0.3)
                actual_val = amount_input.get_attribute("value")
                logger.info(f"金額入力: 設定値={unit_amount} / 実フォーム値=[{actual_val}]")
            except Exception as e:
                raise BetError(f"金額入力失敗: {e}")
            #===========
            try:
                pw_el = self._driver.find_element(By.CSS_SELECTOR, "#chargeBetPassword")
                pw_el.send_keys(self.bet_pw)
                time.sleep(0.3)
                logger.info("パスワード入力完了")
            except TimeoutException:
                raise BetError("パスワード入力フォーム検知失敗")
            #===========
            try:
                self._driver.find_element(By.CSS_SELECTOR, "#executeCharge a").click()
                logger.info("「入金する」ボタン クリック")
                time.sleep(0.3)
            except Exception as e:
                raise BetError(f"「入金する」ボタン クリック失敗: {e}")
            #===========
            try:
                self._driver.find_element(By.CSS_SELECTOR, "#ok").click()
                logger.info("確認ダイアログ「OK」ボタン クリック")
                time.sleep(0.3)
            except Exception as e:
                logger.warning(f"確認ダイアログ「OK」ボタン 検知失敗: {e}")
            #===========
            try:
                self._driver.find_element(By.CSS_SELECTOR, "#closeChargecomp a").click()
                logger.info("入金結果画面「閉じる」ボタン クリック")
                time.sleep(0.5)
            except TimeoutException:
                logger.warning("入金結果画面「閉じる」ボタン 検知失敗")

            #===========
            try:
                deposit_tab.click()
                time.sleep(0.3)
                logger.info("「入金・精算」タブ クリック")
            except Exception as e:
                raise BetError(f"「入金・精算」タブ クリック失敗: {e}")
            #===========
            try:
                nyukin_link.click()
                time.sleep(0.3)
                logger.info("「入金」タブ クリック")
            except Exception as e:
                raise BetError(f"「入金」タブ クリック失敗: {e}")
            #===========
            time.sleep(0.5)
            try:
                self._driver.find_element(By.ID, "closeCharge").click()
                logger.info("「キャンセル」ボタン クリック完了")
                time.sleep(0.3)
            except Exception as e:
                raise BetError(f"「キャンセル」ボタン クリック失敗: {e}")
            #===========

        return self.get_balance()
