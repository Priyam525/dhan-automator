import time
from dhanhq import dhanhq
import stoplossplacer

# Initialize Dhan API client (use your credentials)
dhan = dhanhq(
    "11032031459", "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzUxMiJ9.eyJpc3MiOiJkaGFuIiwicGFydG5lcklkIjoiIiwiZXhwIjoxNzU2ODk5MjM5LCJ0b2tlbkNvbnN1bWVyVHlwZSI6IlNFTEYiLCJ3ZWJob29rVXJsIjoiIiwiZGhhbkNsaWVudElkIjoiMTEwMzIwMzE0OSJ9.E0QdNv24rKIG3fj5bv6oyik_1502agYJVrzsPxR6Qb1m8qAGHFzEHekoOut2Bk1Fh-lGdVEJATOdacQ17Jk07w"
)
count = 1

def get_open_positions_and_holdings_count():
    """Return the count of open positions and holdings with netQty > 0."""
    count = 0
    # Count open positions
    positions = dhan.get_positions()
    for position in positions.get('data', []):
        if position.get('netQty', 0) > 0: # type: ignore
            count += 1
    # Count open holdings
    holdings = dhan.get_holdings()
    for holding in holdings.get('data', []):
        if holding.get('availableQty', 0) > 0: # type: ignore
            count += 1
    return count




def monitor_new_positions(poll_interval=10, risk_in_rupees=5):
    """Monitor for new positions and run stop loss function when detected."""
    print("🔄 Monitoring for new positions...")
    previous_count = get_open_positions_and_holdings_count()
    while True:
        current_count = get_open_positions_and_holdings_count()
        if current_count > previous_count:
            print("🟢 New position added! Running stop loss function...")
            stoplossplacer.place_stop_loss_orders(risk_in_rupees)
        previous_count = current_count
        time.sleep(poll_interval)

if __name__ == "__main__":
    monitor_new_positions(risk_in_rupees=5)
 