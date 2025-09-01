# -*- coding: utf-8 -*-
"""
Created on Sat May 31 15:04:20 2025

@author: ACER
"""

# Import the required module from the fyers_apiv3 package
from fyers_apiv3 import fyersModel
import os
import time
from fyers_apiv3.FyersWebsocket import data_ws
import pandas as pd
from datetime import datetime,timedelta

# today=datetime.today().strftime('%Y-%m-%d')
# yesterday = (datetime.today() - timedelta(days=1)).strftime('%Y-%m-%d')

today='2025-06-02'
yestarday='2025-05-30'
symbol='NSE:NIFTY2560524850CE'



os.getcwd()
os.chdir("C:\\Users\\ACER\\Desktop\\algotrading")

def get_auth_code():
    global client_id, secret_key, redirect_uri, response_type, state
    # Replace these values with your actual API credentials
    client_id = "ABCD"
    secret_key = "xyz"
    redirect_uri = "https://www.google.com"
    response_type = "code"  
    state = "sample_state"
    
    # Create a session model with the provided credentials
    session = fyersModel.SessionModel(
        client_id=client_id,
        secret_key=secret_key,
        redirect_uri=redirect_uri,
        response_type=response_type
    )
    
    # Generate the auth code using the session model
    response = session.generate_authcode()
    return response


get_auth_code()


def get_access_token(auth_code,grant_type = "authorization_code") :
   
    session = fyersModel.SessionModel(
        client_id=client_id,
        secret_key=secret_key, 
        redirect_uri=redirect_uri, 
        response_type=response_type, 
        grant_type=grant_type
    )
    
    # Set the authorization code in the session object
    session.set_token(auth_code)
    
    # Generate the access token using the authorization code
    response = session.generate_token()
    return response["access_token"]


# Print the response, which should contain the access token and other details
auth_code="abcdefghijklmnopqrstuvwxyz"
access_token = get_access_token(auth_code)


# Initialize the FyersModel instance with your client_id, access_token, and enable async mode
fyers = fyersModel.FyersModel(client_id=client_id,  token=access_token, log_path="")


def getting_option_chain(expiry,strikeprice):
    symbol=[]
    data = {
    "symbol":"NSE:NIFTY50-INDEX",
    "strikecount":1,
    "timestamp": ""
    }
    response = fyers.optionchain(data=data);
    
    for i in response['data']['optionsChain']:
        if expiry in i['symbol'] and strikeprice in i['symbol']:
            symbol.append(i['symbol'])
        
    return symbol
    
# symbols=getting_option_chain('25605','24800')



def getting_yestarday_closing_price(sym):
    data = {
        "symbol":sym,
        "resolution":"1",
        "date_format":"1",
        "range_from": yestarday,
        "range_to":yestarday,
        "cont_flag":"1",
        "oi_flag":"1"
    }
    
    yest_data=fyers.history(data=data)
    df = pd.DataFrame(yest_data["candles"])
    return df.iloc[-1,:][4]
    


data = {
    "symbol":symbols[0],
    "resolution":"1",
    "date_format":"1",
    "range_from":"2025-05-30",
    "range_to":"2025-05-30",
    "cont_flag":"1",
    "oi_flag":"1"
}

data_25605_24800 = fyers.history(data=data)
print(response['data']['optionsChain'])

# create web-socket object
websocket_access_token  = client_id+':'+access_token # access token for websocket connection
data_type               = "symbolData"
fs                      = data_ws.FyersDataSocket(access_token=websocket_access_token, log_path="")



def calculate_vwap(data):
    data=pd.DataFrame(data['candles'])
    data["Volume_Price"] = data[5] * data[4] # volume * close price
    data["Cumulative_Volume_Price"] = data["Volume_Price"].cumsum()
    data["Cumulative_Volume"] = data[5].cumsum()
    data["VWAP"] = data["Cumulative_Volume_Price"] / data["Cumulative_Volume"]
    # data['vwap'] = ta.volume.volume_weighted_average_price(data['high'], data['low'], data['close'], data['volume'], window=90, fillna=True)
    # data['vwap_1'] = ta.vwap(data[2], data[3], data[4], data[5], anchor=None, offset=None)
    #data.reset_index(inplace = True)
    return data

data_vwap=calculate_vwap(data)

data_vwap.head()


# initialize variables
is_trade          = False
ema_period        = 5
stop_loss_pts     = ''
target_pts        = ''
candle_low        = ''
candle_high       = ''
candle_ema        = ''

option_symbol   = 'NSE:NIFTY2560524850CE'
fyers_symbol    = ''
nifty50='NSE:NIFTY50-INDEX'


def get_candle_details():
    #if(time.localtime().tm_min % 15 == 0 and time.localtime().tm_sec > 5 and time.localtime().tm_sec < 15):
    global candle_low, candle_high, candle_ema
    symbolData  = {
        "symbol":option_symbol,
        "resolution":"1",
        "date_format":"1",
        "range_from":today,
        "range_to":today,
        "cont_flag":"1"
    }
    data = fyers.history(data=symbolData)
    df      = pd.DataFrame(data["candles"])
    # calculate EMA values
    df['ema_period'] = df[4].ewm(span=ema_period, adjust=False).mean()
    candle_low       = df[3].iloc[-1]
    candle_high      = df[2].iloc[-1]
    candle_ema       = df['ema_period'].iloc[-1]
    print(candle_low, candle_high, candle_ema)


get_candle_details()

def calculate_vwap(data):
    data["Volume_Price"] = data[5] * data[4] # volume * close price
    data["Cumulative_Volume_Price"] = data["Volume_Price"].cumsum()
    data["Cumulative_Volume"] = data[5].cumsum()
    data["VWAP"] = data["Cumulative_Volume_Price"] / data["Cumulative_Volume"]
    # data['vwap'] = ta.volume.volume_weighted_average_price(data['high'], data['low'], data['close'], data['volume'], window=90, fillna=True)
    data['vwap_1'] = ta.vwap(data[2], data[3], data[4], data[5], anchor=None, offset=None)
    #data.reset_index(inplace = True)
    return data

def on_price_update(data):
    
    global fs, is_trade, stop_loss_pts, target_pts, fyers_symbol, candle_low, candle_high, candle_ema
    # extract LTP from the data
    ltp         = float(data[0]['ltp'])
    
    if(time.localtime().tm_min % 15 == 0 and time.localtime().tm_sec > 5 and time.localtime().tm_sec < 15):
        get_candle_details()

    print(str(time.localtime().tm_hour)+':'+str(time.localtime().tm_min)+':'+str(time.localtime().tm_sec)+\
          " LTP : "+str(ltp)+" 5 EMA : "+str(candle_ema)+" High : "+str(candle_high)+" Low : "+str(candle_low))
    
    # check entry condition
    if candle_high < candle_ema and ltp > candle_high and not is_trade and :
        print(str(time.localtime().tm_hour)+':'+str(time.localtime().tm_min)+':'+str(time.localtime().tm_sec)+\
              " Buy ATM Call Option (Crosses Above)")
        round_to_strike = int(round(float(ltp), -2)) # round ltp to nearest strike price
        fyers_symbol    = str(option_symbol)+str(round_to_strike)+'CE'
        trade       = { 'symbol': fyers_symbol,
                        'qty': 15,
                        'type': 2, # 1 Limit Order, 2 Market
                        'side': 1, # 1 => Buy & -1 => Sell
                        'productType': 'INTRADAY', # MARGIN, CNC, INTRADAY
                        'limitPrice': 0,
                        'stopPrice': 0,
                        'disclosedQty': 0,
                        'validity': 'DAY',
                        'offlineOrder': 'False',
                        'stopLoss': 0,
                        'takeProfit': 0 }
        print(trade)
        # orderDetails = fyers_obj.place_order(data=trade)
        # print('Order Details :: ', orderDetails)
        # stop_loss_pts       = candle_low
        # target_pts          = candle_high + float(float(candle_high - candle_low) * 2)
        # is_trade            = True

    # check for stop loss or target if trade is taken
    if is_trade:
        if ltp < stop_loss_pts or ltp > target_pts:
            print(str(time.localtime().tm_hour)+':'+str(time.localtime().tm_min)+':'+str(time.localtime().tm_sec)+\
              " Stop Loss / Target Hit")
            trade       = { 'symbol': fyers_symbol, 
                            'qty': 15,
                            'type': 2, # 1 Limit Order, 2 Market
                            'side': -1, # 1 => Buy & -1 => Sell
                            'productType': 'INTRADAY', # MARGIN, CNC, INTRADAY
                            'limitPrice': 0,
                            'stopPrice': 0,
                            'disclosedQty': 0,
                            'validity': 'DAY',
                            'offlineOrder': 'False',
                            'stopLoss': 0,
                            'takeProfit': 0 }
            print(trade)
            # orderDetails = fyers_obj.place_order(data=trade)
            # print('SL/Target Order Details :: ', orderDetails)
            # is_trade = False

fs.websocket_data = get_candle_details # function to run on every web socket response 
symbol            = [symbol]
fs.subscribe(symbol=symbol, data_type=data_type)
fs.keep_running()


from fyers_apiv3.FyersWebsocket import order_ws

def onOrder(message):
    """
    Callback function to handle incoming messages from the FyersDataSocket WebSocket.

    Parameters:
        message (dict): The received message from the WebSocket.

    """
    symbolData  = {
        "symbol":option_symbol,
        "resolution":"1",
        "date_format":"1",
        "range_from":today,
        "range_to":today,
        "cont_flag":"1"
    }
    data = fyers.history(data=symbolData)
    print(data.iloc[-1,:])

def onerror(message):
    """
    Callback function to handle WebSocket errors.

    Parameters:
        message (dict): The error message received from the WebSocket.

    """
    print("Error:", message)


def onclose(message):
    """
    Callback function to handle WebSocket connection close events.
    """
    print("Connection closed:", message)


def onopen():
    """
    Callback function to subscribe to data type and symbols upon WebSocket connection.

    """
    # Specify the data type and symbols you want to subscribe to
    data_type = "OnOrders"
    # data_type = "OnTrades"
    # data_type = "OnPositions"
    # data_type = "OnGeneral"
    # data_type = "OnOrders,OnTrades,OnPositions,OnGeneral"

    fyers.subscribe(data_type=data_type)

    # Keep the socket running to receive real-time data
    fyers.keep_running()


# Replace the sample access token with your actual access token obtained from Fyers
#access_token = "Xxxxx67IM-100:eyJxxxxxxIUzI1NiJ9.eyJpc3MiOiJhcGkuZnllcnMuaW4iLCJpYXQiOjE2OTA5NTMyNjAsImV4cCI6MTY5MTAyMjYyMCwibmJmIjoxNjkwOTUzMjYwLCJhdWQiOlsieDowIiwieDoxIiwieDoyIiwiZDoxIiwiZDoyIiwieDoxIiwieDowIl0sInN1YiI6ImFjY2Vzc190b2tlbiIsImF0X2hhc2giOiJnQUFBQUFCa3llWXMtX1FSSVdRLUItcUxENUdodFMxZ3JjeTZvREhSbjJhNE5EUEN2TWJLSEc1UEtaM3NqNWE5YWNzNDVueDQ1dHhkeWpqS1lNU1VTTmp2eDhfMlppXzNHQ2pJVkxDcE14U1BLUlhRTkFYV29xYz0iLCJkaXNwbGF5X25hbWUiOiJWSU5BWSBLVU1BUiBNQVVSWUEiLCJvbXMiOiJLMSIsImhzbV9rZXkiOiIwYTU1NjU0ZGE5ZGM4NTMxMTFjN2FjMjQ2MzZlOTI1NDExMTBiN2M1MmNjNWNiZDE0MDA2OTA1NyIsImZ5X2lkIjoiWFYyMDk4NiIsImFwcFR5cGUiOjEwMCwicG9hX2ZsYWciOiJOIn0.vDp4UV_JIPxxxxGXLQOT7NnGxxxxNSBoLo"

# Create a FyersDataSocket instance with the provided parameters
fyers = order_ws.FyersOrderSocket(
    access_token=access_token,  # Your access token for authenticating with the Fyers API.
    write_to_file=False,        # A boolean flag indicating whether to write data to a log file or not.
    log_path="",                # The path to the log file if write_to_file is set to True (empty string means current directory).
    #on_connect=onopen,          # Callback function to be executed upon successful WebSocket connection.
    # on_close=onclose,           # Callback function to be executed when the WebSocket connection is closed.
    # on_error=onerror,           # Callback function to handle any WebSocket errors that may occur.
    on_orders=onOrder,          # Callback function to handle order-related events from the WebSocket.
)


# Establish a connection to the Fyers WebSocket
fyers.connect()


------------------------------------------------------------------------------------------------------------------------------------------
Sample Success Response 
------------------------------------------------------------------------------------------------------------------------------------------
                      
{
  "s":"ok",
  "orders":{
      "clientId":"XV20986",
      "id":"23080400089344",
      "exchOrdId":"1100000009596016",
      "qty":1,
      "filledQty":1,
      "limitPrice":7.95,
      "type":2,
      "fyToken":"101000000014366",
      "exchange":10,
      "segment":10,
      "symbol":"NSE:IDEA-EQ",
      "instrument":0,
      "offlineOrder":false,
      "orderDateTime":"04-Aug-2023 10:12:58",
      "orderValidity":"DAY",
      "productType":"INTRADAY",
      "side":-1,
      "status":90,
      "source":"W",
      "ex_sym":"IDEA",
      "description":"VODAFONE IDEA LIMITED",
      "orderNumStatus":"23080400089344:2"
  }
}



