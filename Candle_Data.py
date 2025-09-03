from fyers_apiv3 import fyersModel
from datetime import datetime, timedelta

app_id = open("fyers_appid.txt", 'r').read()
access_token = open("fyers_token.txt", 'r').read()

# Replace the following variables with your own values
symbol = "NSE:SBIN-EQ"
interval = "1D"
start_date = int((datetime.now() - timedelta(days=1)).timestamp())  # Convert start_date to epoch timestamp
to_date = int((datetime.now() - timedelta(days=1)).timestamp())  # Convert to_date to epoch timestamp

# Initialize the fyersModel instance
fyers = fyersModel.FyersModel(client_id=app_id, token=access_token)

data = {
    "symbol": symbol,
    "resolution": interval,
    "date_format": "0",
    "range_from": start_date,
    "range_to": to_date,
    "cont_flag": "1"
}

response = fyers.history(data)
print(response)