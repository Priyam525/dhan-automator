import time
import dhan_client

# Initialize Dhan API client
dhan = dhan_client.dhan

def trailing_stop_loss_system(risk_amount, check_interval=15):
    """
    Simplified trailing stop loss system:
    - Calculates R multiples for each position/holding
    - Updates stop loss based on R level
    - No partial selling, only SL modification
    """
    print(f"[✓] Starting trailing stop loss system with risk amount: ₹{risk_amount}")
    
    # Store the highest R level seen for each position to avoid repeated modifications
    position_r_levels = {}
    
    while True:
        try:
            # Fetch positions, holdings and orders
            positions = dhan.get_positions()
            holdings = dhan.get_holdings()
            orders = dhan.get_order_list()
            
            if positions.get('status') != 'success' or holdings.get('status') != 'success' or orders.get('status') != 'success':
                print("[✘] Failed to fetch data from Dhan API")
                time.sleep(check_interval)
                continue
            
            # Get existing stop loss orders
            existing_sl_orders = {}
            if 'data' in orders and orders['data']:
                for order in orders['data']:
                    if (order.get('transactionType') == 'SELL' and
                        order.get('orderType') in ['STOP_LOSS_LIMIT', 'STOP_LOSS_MARKET', 'SL', 'SLM'] and
                        order.get('orderStatus') in ['OPEN', 'PENDING', 'TRIGGER_PENDING']):
                        existing_sl_orders[order.get('tradingSymbol')] = {
                            'order_id': order.get('orderId'),
                            'trigger_price': order.get('triggerPrice', 0),
                            'quantity': order.get('quantity', 0)
                        }
            
            # Process positions
            if 'data' in positions and positions['data']:
                for position in positions['data']:
                    if position.get('positionType') == 'LONG' or position.get('netQty', 0) > 0:
            
                    # Combine realized and unrealized to avoid RR skew
                        total_profit = position.get('realizedProfit', 0) + position.get('unrealizedProfit', 0)
            
                        position_data = {
                        'tradingSymbol': position.get('tradingSymbol'),
                        'securityId': position.get('securityId'),
                        'netQty': position.get('netQty', 0),
                        'buyAvg': position.get('buyAvg', 0),
                        'unrealizedProfit': total_profit,  # <-- combined
                        'exchangeSegment': position.get('exchangeSegment', 'NSE_EQ'),
                        'productType': position.get('productType', 'CNC')
                            }
            
                        process_position(position_data, existing_sl_orders, risk_amount, position_r_levels)

            
            # Process holdings
            if 'data' in holdings and holdings['data']:
                for holding in holdings['data']:
                    qty = holding.get('availableQty', 0)
                    avg_cost = holding.get('avgCostPrice', 0)
                    last_price = holding.get('lastTradedPrice', 0)
                    
                    if not qty or not avg_cost or not last_price:
                        continue
                    
                    unrealized_profit = (last_price - avg_cost) * qty
                    
                    holding_data = {
                        'tradingSymbol': holding.get('tradingSymbol'),
                        'securityId': holding.get('securityId'),
                        'netQty': qty,
                        'buyAvg': avg_cost,
                        'unrealizedProfit': unrealized_profit,
                        'exchangeSegment': 'NSE',
                        'productType': 'CNC'
                    }
                    
                    process_position(holding_data, existing_sl_orders, risk_amount, position_r_levels)
            
            time.sleep(check_interval)
        
        except Exception as e:
            print(f"[✘] Error in trailing stop loss system: {str(e)}")
            time.sleep(check_interval)


def process_position(position_data, existing_sl_orders, risk_amount, position_r_levels):

    trading_symbol = position_data.get('tradingSymbol')
    security_id = position_data.get('securityId')
    quantity = position_data.get('netQty', 0)
    buy_avg = position_data.get('buyAvg', 0)
    unrealized_profit = position_data.get('unrealizedProfit', 0)

    if not trading_symbol or not security_id or not quantity or not buy_avg:
        return
    
    position_key = f"{trading_symbol}_{security_id}"
    
    # Calculate R multiple
    r_value = unrealized_profit / risk_amount if risk_amount > 0 else 0
    current_r_level = int(r_value)
    previous_r_level = position_r_levels.get(position_key, 0)
    
    if current_r_level >= 1 and current_r_level > previous_r_level:
        position_r_levels[position_key] = current_r_level
        
        # SL adjustment logic
        if current_r_level == 1:
            sl_r_level = 0.5
        elif current_r_level == 2:
            sl_r_level = 0.2
        else:
            sl_r_level = current_r_level - 2
        
        risk_per_share = risk_amount / quantity
        stop_loss_price = round(buy_avg + (risk_per_share * sl_r_level), 1)  # <-- round to 1 decimal

        print(f"\n[i] Updating SL for {trading_symbol}: R={r_value:.2f}, SL Price={stop_loss_price}")

        if trading_symbol in existing_sl_orders:
            existing_order = existing_sl_orders[trading_symbol]
            existing_trigger = existing_order.get('trigger_price', 0)

            if stop_loss_price > existing_trigger:
                try:
                    response = dhan.modify_order(
                        order_id=existing_order['order_id'],
                        order_type=dhan.SLM,
                        leg_name="NA",
                        quantity=quantity,
                        price=0,
                        trigger_price=stop_loss_price,  # <-- 1 decimal
                        disclosed_quantity=0,
                        validity="DAY"
                    )
                    
                    if response.get('status') == 'success':
                        print(f"[✓] SL modified for {trading_symbol}")
                    else:
                        print(f"[✘] Failed to modify SL for {trading_symbol}: {response.get('remarks', 'Unknown error')}")
                except Exception as e:
                    print(f"[✘] Error modifying SL for {trading_symbol}: {str(e)}")
            else:
                print(f"    Existing SL {existing_trigger} is higher, no change.")


if __name__ == "__main__":
    try:
        risk_amount = dhan_client.Risk_Amount
        if risk_amount > 0:
            trailing_stop_loss_system(risk_amount)
        else:
            print("[✘] Risk amount must be positive")
    except Exception as e:
        print(f"[✘] Unexpected error: {str(e)}")
