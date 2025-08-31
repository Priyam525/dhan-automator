import pandas as pd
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

# Global cache to avoid re-downloading
_security_id_map = None

def load_security_id_map(url="https://images.dhan.co/api-data/api-scrip-master.csv"):
    global _security_id_map
    if _security_id_map is None:
        try:
            print("[…] Loading symbol data from Dhan...")
            df = pd.read_csv(url, usecols=['SEM_EXM_EXCH_ID', 'SEM_TRADING_SYMBOL', 'SEM_SMST_SECURITY_ID'])
            # Filter for NSE only and strip whitespace
            df = df[df['SEM_EXM_EXCH_ID'].str.strip().str.upper() == 'NSE']
            df['SEM_TRADING_SYMBOL'] = df['SEM_TRADING_SYMBOL'].str.strip().str.upper()
            # Convert to dictionary for O(1) lookups
            _security_id_map = dict(zip(df['SEM_TRADING_SYMBOL'], df['SEM_SMST_SECURITY_ID']))
            print("[✓] Symbol data loaded into memory.")
        except Exception as e:
            print(f"[‼] Error loading security ID map: {e}")
            _security_id_map = {}

def get_security_id(target_symbol):
    if _security_id_map is None:
        load_security_id_map()
    symbol = target_symbol.strip().upper()
    security_id = _security_id_map.get(symbol) # type: ignore
    if not security_id:
        print(f"[✘] No matching symbol found for '{symbol}'.")
        return None
    print(f"[✓] Security ID for '{symbol}': {security_id}")
    return security_id

def monitor():    
    stoplossplacer.place_stop_loss_orders(Risk_Amount=risk_amount) # type: ignore
    position_monitor.monitor_new_positions(risk_in_rupees=risk_amount) # type: ignore

if __name__ == "__main__":
    print("Welcome to Dhan Trading Bot!")
    print("This bot will help you place orders and manage stop loss automatically.")    
    User_commands = input("Do you want to place an order? (yes/no): ").strip().lower()
    if User_commands != "yes":
        print("Okay, then I will monitor for new positions.")
        if(Current_time.time() <= close_time):    
            monitor()
    else:
        orders_to_place = []  # Store all orders before 9:15

        # Collect multiple orders
        while True:
            symbol = input("Enter the trading symbol: ").strip()
            security_id = get_security_id(symbol)
            if not security_id:
                print("[✘] Order aborted due to missing security ID.")
                continue

            quantity = int(input("Enter quantity: "))
            transaction_type = input("Enter transaction type (BUY/SELL): ").strip().upper()
            if transaction_type not in ["BUY", "SELL"]:
                print("[✘] Invalid transaction type.")
                continue

            product_type = input("Enter product type (INTRA/CNC): ").strip().upper()
            if product_type not in ["INTRA", "CNC"]:
                print("[✘] Invalid product type.")
                continue

            order_type = input("Enter order type (MARKET/LIMIT): ").strip().upper()
            if order_type not in ["MARKET", "LIMIT"]:
                print("[✘] Invalid order type.")
                continue

            price = 0.0
            if order_type == "LIMIT":
                price = float(input("Enter limit price: "))

            # Save order details for later execution
            orders_to_place.append({
                "security_id": security_id,
                "quantity": quantity,
                "transaction_type": transaction_type,
                "product_type": product_type,
                "order_type": order_type,
                "price": price
            })

            more_orders = input("Do you want to place another order? (yes/no): ").strip().lower()
            if more_orders != "yes":
                break

        # Wait until 9:15 AM before placing
        print(f"All orders will be placed at {target_time.strftime('%H:%M')}. Waiting...")
        while True:
            now = datetime.datetime.now()
            if now.time() >= target_time:
                break
            time.sleep(1)

        # Place all stored orders at 9:15 one by one
        if Current_time.time() <= close_time:
            for order in orders_to_place:
                place_order(
                    order["security_id"],
                    order["quantity"],
                    order["transaction_type"],
                    order["product_type"],
                    order["order_type"],
                    order["price"]
                )

        # After placing all orders, start monitoring
        if Current_time.time() <= close_time:
            monitor()


