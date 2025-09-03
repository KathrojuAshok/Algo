import json
import requests
import pyotp
import sys
import hashlib
from urllib import parse

# Load config
with open("config.json", "r") as f:
    cfg = json.load(f)

FY_ID        = cfg["FY_ID"]
APP_ID_TYPE  = cfg["APP_ID_TYPE"]
TOTP_KEY     = cfg["TOTP_KEY"]
PIN          = cfg["PIN"]
APP_ID       = cfg["APP_ID"]
REDIRECT_URI = cfg["REDIRECT_URI"]
APP_TYPE     = cfg["APP_TYPE"]
APP_SECRET   = cfg["APP_SECRET"]

# Calculate app hash
a_string = f"{APP_ID}-{APP_TYPE}:{APP_SECRET}"
APP_ID_HASH = hashlib.sha256(a_string.encode("utf-8")).hexdigest()

# API endpoints
BASE_URL = "https://api-t2.fyers.in/vagator/v2"
BASE_URL_2 = "https://api-t1.fyers.in/api/v3"
URL_SEND_LOGIN_OTP = BASE_URL + "/send_login_otp"
URL_VERIFY_TOTP = BASE_URL + "/verify_otp"
URL_VERIFY_PIN = BASE_URL + "/verify_pin"
URL_TOKEN = BASE_URL_2 + "/token"
URL_VALIDATE_AUTH_CODE = BASE_URL_2 + "/validate-authcode"

SUCCESS, ERROR = 1, -1

# ---- Utility functions ---- #
def send_login_otp(fy_id, app_id):
    try:
        payload = {"fy_id": fy_id, "app_id": app_id}
        r = requests.post(URL_SEND_LOGIN_OTP, json=payload)
        if r.status_code != 200: return [ERROR, r.text]
        return [SUCCESS, r.json()["request_key"]]
    except Exception as e:
        return [ERROR, str(e)]

def generate_totp(secret):
    try: return [SUCCESS, pyotp.TOTP(secret).now()]
    except Exception as e: return [ERROR, str(e)]

def verify_totp(request_key, totp):
    try:
        payload = {"request_key": request_key, "otp": totp}
        r = requests.post(URL_VERIFY_TOTP, json=payload)
        if r.status_code != 200: return [ERROR, r.text]
        return [SUCCESS, r.json()["request_key"]]
    except Exception as e:
        return [ERROR, str(e)]

def verify_PIN(request_key, pin):
    try:
        payload = {"request_key": request_key, "identity_type": "pin", "identifier": pin}
        r = requests.post(URL_VERIFY_PIN, json=payload)
        if r.status_code != 200: return [ERROR, r.text]
        return [SUCCESS, r.json()["data"]["access_token"]]
    except Exception as e:
        return [ERROR, str(e)]

def token(fy_id, app_id, redirect_uri, app_type, access_token):
    try:
        payload = {
            "fyers_id": fy_id,
            "app_id": app_id,
            "redirect_uri": redirect_uri,
            "appType": app_type,
            "response_type": "code",
            "state": "sample_state",
            "create_cookie": True
        }
        headers = {"Authorization": f"Bearer {access_token}"}
        r = requests.post(URL_TOKEN, json=payload, headers=headers)
        if r.status_code != 308: return [ERROR, r.text]
        url = r.json()["Url"]
        auth_code = parse.parse_qs(parse.urlparse(url).query)['auth_code'][0]
        return [SUCCESS, auth_code]
    except Exception as e:
        return [ERROR, str(e)]

def validate_authcode(app_id_hash, auth_code):
    try:
        payload = {"grant_type": "authorization_code", "appIdHash": app_id_hash, "code": auth_code}
        r = requests.post(URL_VALIDATE_AUTH_CODE, json=payload)
        if r.status_code != 200: return [ERROR, r.text]
        return [SUCCESS, r.json()["access_token"]]
    except Exception as e:
        return [ERROR, str(e)]

# ---- Main ---- #
def main():
    # Step 1
    send_otp_result = send_login_otp(FY_ID, APP_ID_TYPE)
    if send_otp_result[0] != SUCCESS: sys.exit(f"send_login_otp failed: {send_otp_result[1]}")
    
    # Step 2
    totp = generate_totp(TOTP_KEY)[1]
    verify_totp_result = verify_totp(send_otp_result[1], totp)
    if verify_totp_result[0] != SUCCESS: sys.exit(f"verify_totp failed: {verify_totp_result[1]}")
    
    # Step 3
    pin_token = verify_PIN(verify_totp_result[1], PIN)
    if pin_token[0] != SUCCESS: sys.exit(f"verify_PIN failed: {pin_token[1]}")
    
    # Step 4
    auth_code = token(FY_ID, APP_ID, REDIRECT_URI, APP_TYPE, pin_token[1])[1]
    
    # Step 5
    vtoken = validate_authcode(APP_ID_HASH, auth_code)
    if vtoken[0] != SUCCESS: sys.exit(f"validate_authcode failed: {vtoken[1]}")

    # Save results
    final_access_token = APP_ID + "-" + APP_TYPE + ":" + vtoken[1]
    with open("fyers_appid.txt", "w") as f: f.write(APP_ID + "-" + APP_TYPE)
    with open("fyers_token.txt", "w") as f: f.write(vtoken[1])
    
    print("✅ Login successful")
    print("AppId saved in fyers_appid.txt")
    print("Access token saved in fyers_token.txt")
    print(f"Access token: {final_access_token}")

if __name__ == "__main__":
    main()
