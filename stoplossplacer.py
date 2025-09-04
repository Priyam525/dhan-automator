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

    # Add positions with netQty != 0 (open positions, both long and short)
    if 'data' in positions and positions['data']:
        for position in positions['data']:
            if position.get('netQty', 0) != 0:  # both long and short
                all_positions.append(position)

    # Add holdings with availableQty (open holdings, only long)
    if 'data' in holdings and holdings['data']:
        for holding in holdings['data']:
            if holding.get('availableQty', 0) > 0:
                holding_position = {
                    'tradingSymbol': holding.get('tradingSymbol'),
                    'securityId': holding.get('securityId'),
                    'netQty': holding.get('availableQty', 0),
                    'buyAvg': holding.get('avgCostPrice', 0),
                    'productType': 'CNC',
                    'exchangeSegment': 'NSE',
                }
                all_positions.append(holding_position)

    if len(all_positions) == 0:
        print("[✘] No open positions or holdings found")
        return

    # Get existing stop loss orders (SELL for longs, BUY for shorts)
    existing_sl_orders = {}
    if 'data' in orders and orders['data']:
        for order in orders['data']:
            if order.get('orderType') in ['SL', 'SLM', 'SL-M'] and order.get('orderStatus') in ['OPEN', 'PENDING', 'TRIGGER_PENDING']:
                key = (order.get('tradingSymbol'), order.get('transactionType'))
                existing_sl_orders[key] = True

    for position in all_positions:
        trading_symbol = position.get('tradingSymbol')
        security_id = position.get('securityId')
        quantity = abs(position.get('netQty', 0))
        product_type = position.get('productType')
        exchange_segment = position.get('exchangeSegment')

        # LONG POSITION (netQty > 0): Place SELL SL
        if position.get('netQty', 0) > 0:
            buy_avg = position.get('buyAvg', 0)
            key = (trading_symbol, 'SELL')
            if key in existing_sl_orders:
                print(f"[✓] {trading_symbol} already has a SELL stop loss order, skipping")
                continue
            if quantity <= 0 or buy_avg <= 0:
                print(f"[✘] Invalid quantity or buy price for {trading_symbol}, skipping")
                continue
            risk_per_share = Risk_Amount / quantity
            stop_loss_price = round(buy_avg - risk_per_share, 1)
            if stop_loss_price <= 0:
                print(f"[✘] Calculated stop loss price for {trading_symbol} is too low, skipping")
                continue
            print(f"\n[i] Placing SELL stop loss order for LONG {trading_symbol}: {stop_loss_price}")
            try:
                response = dhan.place_order(
                    security_id=str(security_id),
                    exchange_segment=dhan.NSE,
                    transaction_type=dhan.SELL,
                    quantity=quantity,
                    order_type=dhan.SLM,
                    product_type=getattr(dhan, product_type[0:5], 'CNC'),
                    price=0,
                    trigger_price=stop_loss_price
                )
                if response.get('status') == 'success':
                    print(f"[✓] Stop loss order placed successfully for {trading_symbol}")
                else:
                    print(f"[✘] Failed to place stop loss order for {trading_symbol}")
            except Exception as e:
                print(f"[✘] Error placing stop loss order for {trading_symbol}: {str(e)}")

        # SHORT POSITION (netQty < 0): Place BUY SL
        elif position.get('netQty', 0) < 0:
            sell_avg = position.get('sellAvg', 0)
            key = (trading_symbol, 'BUY')
            if key in existing_sl_orders:
                print(f"[✓] {trading_symbol} already has a BUY stop loss order, skipping")
                continue
            if quantity <= 0 or sell_avg <= 0:
                print(f"[✘] Invalid quantity or sell price for {trading_symbol}, skipping")
                continue
            risk_per_share = Risk_Amount / quantity
            stop_loss_price = round(sell_avg + risk_per_share, 1)
            print(f"\n[i] Placing BUY stop loss order for SHORT {trading_symbol}: {stop_loss_price}")
            try:
                response = dhan.place_order(
                    security_id=str(security_id),
                    exchange_segment=dhan.NSE,
                    transaction_type=dhan.BUY,
                    quantity=quantity,
                    order_type=dhan.SLM,
                    product_type=getattr(dhan, product_type[0:5], 'CNC'),
                    price=0,
                    trigger_price=stop_loss_price
                )
                if response.get('status') == 'success':
                    print(f"[✓] Stop loss order placed successfully for {trading_symbol}")
                else:
                    print(f"[✘] Failed to place stop loss order for {trading_symbol}")
            except Exception as e:
                print(f"[✘] Error placing stop loss order for {trading_symbol}: {str(e)}")

if __name__ == "__main__":
    try:
        Risk_Amount = dhan_client.Risk_Amount
        if Risk_Amount <= 0:
            print("[✘] Risk amount must be positive")
        else:
            place_stop_loss_orders(Risk_Amount)
    except ValueError:
        print("[✘] Please enter a valid number for risk amount")
    except Exception as e:
        print(f"[✘] An unexpected error occurred: {str(e)}")
