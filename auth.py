import base64
import uuid
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from pathlib import Path
import json
from datetime import datetime
import humanfriendly
import time
from selenium.common.exceptions import WebDriverException
import shelve

PROFILE_PATH = "chrome_selenium_path"
DB_PATH = "db/fhe.db"
OIDC_KEY = "oidc.user:https://api.my.healthequity.com/identity:apps-member-portal"

# stores the selenium driver
driver = None

def get_token(driver, key: str = OIDC_KEY) -> dict | None:
    raw = driver.execute_script("return window.sessionStorage.getItem(arguments[0]);", key)
    if not raw:
        return None
    
    try:
        data = json.loads(raw)
    except (TypeError, ValueError):
        return None
    
    return data if isinstance(data, dict) else None


def is_token_expired(user_data: dict | None, buffer_seconds: int = 30) -> bool:
    if not user_data or not isinstance(user_data, dict):
        return True

    expires_at = user_data.get("expires_at")
    if not isinstance(expires_at, (int, float)):
        return True

    return time.time() >= (expires_at - buffer_seconds)


def wait_for_auth(driver, key: str = OIDC_KEY, timeout: int = 120, buffer_seconds: int = 30) -> dict:
    current_auth = get_token(driver, key=key)

    if current_auth and not is_token_expired(current_auth, buffer_seconds=buffer_seconds):
        print("Currently saved auth session is not expired... using!")
        return current_auth

    old_token = current_auth.get("access_token") if isinstance(current_auth, dict) else None
    old_expires_at = current_auth.get("expires_at") if isinstance(current_auth, dict) else None

    def _get_refreshed_auth(d) -> dict | None:
        new_auth = get_token(d, key=key)
        if not new_auth or not isinstance(new_auth, dict):
            return None

        new_token = new_auth.get("access_token")
        new_expires_at = new_auth.get("expires_at")

        if not new_token:
            return None
        if new_token == old_token and new_expires_at == old_expires_at:
            return None
        if is_token_expired(new_auth, buffer_seconds=buffer_seconds):
            return None

        return new_auth

    return WebDriverWait(
        driver,
        timeout,
        poll_frequency=0.25,
        ignored_exceptions=(WebDriverException,),
    ).until(_get_refreshed_auth)

def save_oauth(user_data):
    print(f"Saving OAuth to database at {DB_PATH}...")
    with shelve.open(DB_PATH) as db:
        db["user_data"] = user_data

def load_oauth():
    print(f"Loading OAuth from database at {DB_PATH}...")
    with shelve.open(DB_PATH) as db:
        user_data = db.get("user_data", None)
        if user_data and not is_token_expired(user_data):
            exp = datetime.fromtimestamp(user_data["expires_at"]) - datetime.now()
            print(f"Token loaded... expires in {humanfriendly.format_timespan(exp)}!")
        elif user_data and is_token_expired(user_data):
            # Is this a bit paranoid? yes.
            # I'd rather not get banned from my HSA web management though.
            user_data["access_token"] = "[REDACTED]"
            user_data["id_token"] = "[REDACTED]"
            user_data["session_state"] = "[REDACTED]"

        return user_data

def init_driver():
    # Driver is already init'ed... no need to do it again!
    global driver
    if driver:
        return

    # Ensure profile path exists before init'ing selenium
    ppath = Path(PROFILE_PATH).resolve()
    ppath.mkdir(exist_ok=True)
    print(f"Saving Chrome profile to {ppath}")

    # Init the webengine while keeping a profile
    # This allows to user to use something like Bitwarden for a passkey
    # while looking more like a "normal" user to avoid tripping anti-bot.
    options = Options()
    options.add_argument(f"--user-data-dir={ppath}")
    driver = webdriver.Chrome(options=options)

def driver_die():
    if not driver:
        raise RuntimeWarning("cannot kill a driver that isn't there")

    driver.quit()

# Used to avoid needless selenium popups just to grab the UA
def grab_ua():
    if not driver:
        raise RuntimeError("cannot perform action with no driver????")

    # Return useragent
    ua = driver.execute_script("return navigator.userAgent;")
    print(f"Using user agent: {ua}")
    return ua

def user_signin():
    if not driver:
        raise RuntimeError("cannot perform action with no driver????")

    # Let's do eet
    driver.get("https://login.healthequity.com/")
    print("Waiting for OAuth...")
    print("If you're waiting more than 15 minutes after page load, something is broken.")
    oauth = wait_for_auth(driver)

    # Got tha token
    exp = datetime.fromtimestamp(oauth["expires_at"]) - datetime.now()
    print(f"Token captured... expires in {humanfriendly.format_timespan(exp)}!")

    return oauth