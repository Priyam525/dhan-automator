from dhanhq import dhanhq
import time
import stoplossplacer

dhan = dhanhq(
    "1103203149", "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzUxMiJ9.eyJpc3MiOiJkaGFuIiwicGFydG5lcklkIjoiIiwiZXhwIjoxNzU2ODk5MjM5LCJ0b2tlbkNvbnN1bWVyVHlwZSI6IlNFTEYiLCJ3ZWJob29rVXJsIjoiIiwiZGhhbkNsaWVudElkIjoiMTEwMzIwMzE0OSJ9.E0QdNv24rKIG3fj5bv6oyik_1502agYJVrzsPxR6Qb1m8qAGHFzEHekoOut2Bk1Fh-lGdVEJATOdacQ17Jk07w"
)

order_list = dhan.get_order_list()
Positions = dhan.get_positions()
holdings = dhan.get_holdings()

def get_stoploss_count():
    print("✅ Pending SELL Orders:")
    for order in order_list.get('data', []):
        if (
            order.get('orderStatus', '').upper() == 'PENDING' # type: ignore
            and order.get('transactionType', '').upper() == 'SELL' # type: ignore
        ):
            print(f"Order ID: {order.get('orderId')}, Status: {order.get('orderStatus')} symbol: {order.get('tradingSymbol')}") # type: ignore



def get_open_trades_count():
    print("\n✅ Open Trades:")
    for position in Positions.get('data', []):
        if position.get('netQty', 0) > 0: # type: ignore
            print(
                f"Symbol: {position.get('tradingSymbol')}, Quantity: {position.get('netQty')}, Buy Avg: {position.get('buyAvg')}" # type: ignore
            )
    return len(Positions.get('data', []))



def get_holdings_count():
    print("\n✅ Holdings:")
    for holding in holdings.get('data', []):
        if holding.get('netQty', 0) > 0: # type: ignore
            # Only print holdings with positive quantity
            print(f"Symbol: {holding.get('tradingSymbol')}, Quantity: {holding.get('quantity')}, Avg Price: {holding.get('avgPrice')}") # type: ignore
        else:
            print("No holdings or quantity is zero.")



def on_position_added():
    print("🟢 New position added! Running function...")
    stoplossplacer.place_stop_loss_orders()

# Initial count
previous_count = get_open_trades_count()

while True:
    current_count = get_open_trades_count()

    if current_count >= previous_count + 1:
        on_position_added()
    else:
        print("No new position added.")
    
    # Update previous count
    previous_count = current_count

    # Wait for 10 seconds before checking again
    time.sleep(10)
