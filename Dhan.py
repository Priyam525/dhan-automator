import pandas as pd
from dhanhq import dhanhq
import stoplossplacer
import position_monitor
import datetime
import time
import dhan_client


# Initialize Dhan API client
dhan = dhan_client.dhan

# Trading details
risk_amount = dhan_client.Risk_Amount

# time settings
target_time = datetime.time(9, 15)
close_time = datetime.time(15, 30)
Current_time = datetime.datetime.now()



def place_order(security_id, quantity, transaction_type, product_type, order_type, price):
    try:
        response = dhan.place_order(
            security_id=str(security_id),
            exchange_segment=dhan.NSE,
            transaction_type=getattr(dhan, transaction_type),
            quantity=quantity,
            order_type=getattr(dhan, order_type),
            product_type=getattr(dhan, product_type),
            price=price
        )
        print("[✓] Order Placed Successfully:")
        print(response)
    except Exception as e:
        print("[‼] Error placing order:", e)

def get_security_id(target_symbol, url="https://images.dhan.co/api-data/api-scrip-master.csv"):
    try:
        df = pd.read_csv(url, low_memory=False)
        df.columns = df.columns.str.strip().str.upper()
        df['SEM_EXM_EXCH_ID'] = df['SEM_EXM_EXCH_ID'].astype(str).str.strip().str.upper()
        df['SEM_TRADING_SYMBOL'] = df['SEM_TRADING_SYMBOL'].astype(str).str.strip().str.upper()
        nse_df = df[df['SEM_EXM_EXCH_ID'] == 'NSE']
        match = nse_df[nse_df['SEM_TRADING_SYMBOL'] == target_symbol.upper()]
        if match.empty:
            print(f"[✘] No matching symbol found for '{target_symbol}'.")
            return None
        security_id = match['SEM_SMST_SECURITY_ID'].iloc[0]
        print(f"[✓] Security ID for '{target_symbol.upper()}': {security_id}")
        return security_id
    except Exception as e:
        print(f"[‼] Error fetching security ID: {e}")
        return None

def monitor():    
    stoplossplacer.place_stop_loss_orders(Risk_Amount=risk_amount) # type: ignore
    position_monitor.monitor_new_positions(risk_in_rupees=risk_amount) # type: ignore

if __name__ == "__main__":
    print("Welcome to Dhan Trading Bot!")
    print("This bot will help you place orders and manage stop loss automatically.")    
    User_commands = input("Do you want to place an order? (yes/no): ").strip().lower()
    if User_commands != "yes":
        print("Okay,then I will monitor for new positions.")
        if(Current_time.time() <= close_time):    
            monitor()
    symbol = input("Enter the trading symbol: ").strip()
    security_id = get_security_id(symbol)
    if not security_id:
        print("[✘] Order aborted due to missing security ID.")
        exit()

    quantity = int(input("Enter quantity: "))
    transaction_type = input("Enter transaction type (BUY/SELL): ").strip().upper()
    if transaction_type not in ["BUY", "SELL"]:
        print("[✘] Invalid transaction type.")
        exit()

    product_type = input("Enter product type (INTRA/CNC): ").strip().upper()
    if product_type not in ["INTRA", "CNC"]:
        print("[✘] Invalid product type.")
        exit()

    order_type = input("Enter order type (MARKET/LIMIT): ").strip().upper()
    if order_type not in ["MARKET", "LIMIT"]:
        print("[✘] Invalid order type.")
        exit()

    price = 0.0
    if order_type == "LIMIT":
        price = float(input("Enter limit price: "))

   #Wait until 9:15 AM
    print(f"Order will be placed at {target_time.strftime('%H:%M')}. Waiting...")
    while True:
        now = datetime.datetime.now()
        if now.time() >= target_time:
            break
        time.sleep(1)
if(User_commands == "yes" and Current_time.time() <= close_time): # type: ignore
    place_order(security_id, quantity, transaction_type, product_type, order_type, price) # type: ignore
    monitor()   # type: ignore


