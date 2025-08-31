import time
import dhan_client

# Initialize Dhan API client
dhan = dhan_client.dhan

def place_stop_loss_orders(Risk_Amount):
    # Fetch positions and holdings
    positions = dhan.get_positions()
    holdings = dhan.get_holdings()
    orders = dhan.get_order_list()

    # Check if we have valid data
    if positions.get('status') != 'success' or holdings.get('status') != 'success' or orders.get('status') != 'success':
        print("[✘] Failed to fetch data from Dhan API")
        return

    # Combine positions and holdings data
    all_positions = []

    # Add positions with netQty > 0 (open positions)
    if 'data' in positions and positions['data']:
        for position in positions['data']:
            if position.get('netQty', 0) > 0: # type: ignore
                all_positions.append(position)

    # Add holdings with availableQty (open holdings)
    if 'data' in holdings and holdings['data']:
        for holding in holdings['data']:
            if holding.get('availableQty', 0) > 0: # type: ignore
                # Convert holding to position-like dict for uniform processing
                holding_position = {
                    'tradingSymbol': holding.get('tradingSymbol'), # type: ignore
                    'securityId': holding.get('securityId'), # type: ignore
                    'netQty': holding.get('availableQty', 0),  # Use availableQty as netQty # type: ignore
                    'buyAvg': holding.get('avgCostPrice', 0),  # Use avgCostPrice as buyAvg # type: ignore
                    'productType': 'CNC',
                    'exchangeSegment': 'NSE', 
                }
                all_positions.append(holding_position)

    # Check if we have any positions
    if len(all_positions) == 0:
        print("[✘] No open positions or holdings found")
        return

    # Get existing sell orders
    existing_sell_orders = {}
    if 'data' in orders and orders['data']:
        for order in orders['data']:
            if order.get('transactionType') == 'SELL' and order.get('orderStatus') in ['OPEN', 'PENDING', 'TRIGGER_PENDING']: # type: ignore
                existing_sell_orders[order.get('tradingSymbol')] = True # type: ignore

    # Process each position
    for position in all_positions:
        trading_symbol = position.get('tradingSymbol')
        security_id = position.get('securityId')
        quantity = position.get('netQty', 0)
        buy_avg = position.get('buyAvg', 0)
        product_type = position.get('productType')
        exchange_segment = position.get('exchangeSegment')

        # Skip if there's already a sell order for this symbol
        if trading_symbol in existing_sell_orders:
            print(f"[✓] {trading_symbol} already has a sell order, skipping")
            continue

        # Calculate stop loss price based on risk amount
        if quantity <= 0 or buy_avg <= 0:
            print(
                f"[✘] Invalid quantity or buy price for {trading_symbol}, skipping")
            continue

        # Calculate stop loss price: buy_avg - (Risk_Amount / quantity)
        risk_per_share = Risk_Amount / quantity
        stop_loss_price = round(buy_avg - risk_per_share, 1)  # <-- round to 1 decimal

        # Ensure stop loss price is positive
        if stop_loss_price <= 0:
            print(
                f"[✘] Calculated stop loss price for {trading_symbol} is too low, skipping")
            continue

        print(f"\n[i] Placing stop loss order for {trading_symbol}:")
        print(f"    Security ID: {security_id}")
        print(f"    Quantity: {quantity}")
        print(f"    Buy Average: {buy_avg}")
        print(f"    Stop Loss Price: {stop_loss_price}")
        print(f"    Risk Amount: {Risk_Amount}")

        try:
            # Place stop loss order
            response = dhan.place_order(
                security_id=str(security_id),
                exchange_segment=dhan.NSE,
                transaction_type=dhan.SELL,
                quantity=quantity,
                order_type=dhan.SLM,
                product_type=getattr(dhan, product_type[0:5], 'CNC'),
                price=0,
                trigger_price=stop_loss_price  # <-- 1 decimal
            )

            if response.get('status') == 'success':
                print(
                    f"[✓] Stop loss order placed successfully for {trading_symbol}")
                print(
                    f"    Order ID: {response.get('data', {}).get('orderId', 'N/A')}")
            else:
                print(
                    f"[✘] Failed to place stop loss order for {trading_symbol}")
                print(f"    Error: {response.get('remarks', 'Unknown error')}")
        except Exception as e:
            print(
                f"[✘] Error placing stop loss order for {trading_symbol}: {str(e)}")


if __name__ == "__main__":
    try:
        # Ask user for risk amount
        Risk_Amount = dhan_client.Risk_Amount
        if Risk_Amount <= 0:
            print("[✘] Risk amount must be positive")
        else:
            place_stop_loss_orders(Risk_Amount)
    except ValueError:
        print("[✘] Please enter a valid number for risk amount")
    except Exception as e:
        print(f"[✘] An unexpected error occurred: {str(e)}")
