import time
import dhan_client
import stoplossplacer

# Use the shared Dhan client instead of creating a new one
dhan = dhan_client.dhan

def get_open_positions_and_holdings_count():
    """Return the count of open positions and holdings with netQty > 0."""
    count = 0
    # Count open positions
    positions = dhan.get_positions()
    if positions.get('status') == 'success' and 'data' in positions:
        for position in positions.get('data', []):
            if position.get('positionType', 0) == 'LONG':
                if position.get('netQty', 0) > 0: # type: ignore
                    count += 1
            if position.get('positionType', 0) == 'SHORT':
                if position.get('netQty', 0) < 0: # type: ignore
                    count += 1   
                         
    # Count open holdings
    holdings = dhan.get_holdings()
    if holdings.get('status') == 'success' and 'data' in holdings:
        for holding in holdings.get('data', []):
            if holding.get('availableQty', 0) > 0: # type: ignore
                count += 1           
    return count


def monitor_new_positions(poll_interval=10, risk_in_rupees=5):
    """Monitor for new positions and run stop loss function when detected."""
    print("🔄 Monitoring for new positions...")
    try:
        previous_count = get_open_positions_and_holdings_count()
        while True:
            current_count = get_open_positions_and_holdings_count()
            if current_count > previous_count:
                print("🟢 New position added! Running stop loss function...")
                stoplossplacer.place_stop_loss_orders(risk_in_rupees)
            previous_count = current_count
            time.sleep(poll_interval)
    except Exception as e:
        print(f"[✘] Error in position monitor: {str(e)}")
        time.sleep(poll_interval)

if __name__ == "__main__":
    monitor_new_positions(risk_in_rupees=5)
 