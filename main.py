import requests
import auth
from customtypes import *

# Init selenium
auth.init_driver()

# Grab authentication
oauth = auth.load_oauth()
if auth.is_token_expired(oauth):
    print("Token expired... launching user signin flow!")
    oauth = auth.user_signin()
    auth.save_oauth(oauth)

# Stuff state into requests
session = requests.Session()
session.headers.update({
    "Authorization": f"Bearer {oauth['access_token']}",
    "User-Agent": auth.grab_ua()
})

auth.driver_die()

def get_hsa_summary():
    # Profit!
    r = session.get("https://api.my.healthequity.com/apps/memberaccountaggregationbefe/hsaDetails")
    r.raise_for_status()
    return HealthEquityAccountSummary.from_dict(r.json())

print(get_hsa_summary())


