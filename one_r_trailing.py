import time
from dhanhq import dhanhq

# Initialize Dhan API client
dhan = dhanhq(
    "11032031459", "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzUxMiJ9.eyJpc3MiOiJkaGFuIiwicGFydG5lcklkIjoiIiwiZXhwIjoxNzU2ODk5MjM5LCJ0b2tlbkNvbnN1bWVyVHlwZSI6IlNFTEYiLCJ3ZWJob29rVXJsIjoiIiwiZGhhbkNsaWVudElkIjoiMTEwMzIwMzE0OSJ9.E0QdNv24rKIG3fj5bv6oyik_1502agYJVrzsPxR6Qb1m8qAGHFzEHekoOut2Bk1Fh-lGdVEJATOdacQ17Jk07w"
)


def trailing_stop_loss_system(risk_amount, check_interval=15):
    """
    Implements a 1R trailing stop loss system that adjusts stop loss orders based on risk/reward multiples.
    
    Args:
        risk_amount (float): The risk amount in rupees
        check_interval (int): Time in seconds between position checks
    """
    print(f"[✓] Starting 1R trailing stop loss system with risk amount: ₹{risk_amount}")
    # print(f"[i] Checking positions every {check_interval} seconds")
    
    # Store the current R level for each position to avoid unnecessary order modifications
    position_r_levels = {}
    
    while True:
        try:
            # Fetch positions, holdings and orders
            positions = dhan.get_positions()
            holdings = dhan.get_holdings()
            orders = dhan.get_order_list()
            
            # Check if we have valid data
            if positions.get('status') != 'success' or holdings.get('status') != 'success' or orders.get('status') != 'success':
                print("[✘] Failed to fetch data from Dhan API")
                time.sleep(check_interval)
                continue
            
            # Get existing stop loss orders
            existing_sl_orders = {}
            if 'data' in orders and orders['data']:
                for order in orders['data']:
                    if (order.get('transactionType') == 'SELL' and  # type: ignore
                        order.get('orderType') in ['STOP_LOSS_LIMIT', 'STOP_LOSS_MARKET', 'SL', 'SLM'] and # type: ignore
                        order.get('orderStatus') in ['OPEN', 'PENDING', 'TRIGGER_PENDING']): # type: ignore
                        existing_sl_orders[order.get('tradingSymbol')] = { # type: ignore
                            'order_id': order.get('orderId'), # type: ignore
                            'trigger_price': order.get('triggerPrice', 0) # type: ignore
                        }
            
            # Process positions
            if 'data' in positions and positions['data']:
                for position in positions['data']:
                    # Only process long positions (netQty > 0)
                    if position.get('positionType') == 'LONG' or position.get('netQty', 0) > 0: # type: ignore
                        process_position(position, existing_sl_orders, risk_amount, position_r_levels, 'position')
            
            # Process holdings
            if 'data' in holdings and holdings['data']:
                for holding in holdings['data']:
                    # Calculate unrealized profit for holdings
                    quantity = holding.get('totalQty', 0) # type: ignore
                    avg_cost = holding.get('avgCostPrice', 0) # type: ignore
                    last_price = holding.get('lastTradedPrice', 0) # type: ignore
                    
                    # Skip if any value is missing or zero
                    if not quantity or not avg_cost or not last_price:
                        continue
                    
                    # Calculate unrealized profit
                    unrealized_profit = (last_price - avg_cost) * quantity
                    
                    # Add unrealized profit to the holding object for consistent processing
                    holding['unrealizedProfit'] = unrealized_profit # type: ignore
                    holding['buyAvg'] = avg_cost # type: ignore
                    holding['netQty'] = quantity # type: ignore
                    holding['exchangeSegment'] = 'NSE_EQ'  # type: ignore # Assuming all holdings are equity
                    holding['productType'] = 'CNC'  # type: ignore # Assuming all holdings are delivery
                    
                    # Process the holding like a position
                    process_position(holding, existing_sl_orders, risk_amount, position_r_levels, 'holding')
            
            # print(f"[✓] Position check complete. Next check in {check_interval} seconds.")
            time.sleep(check_interval)
            
        except Exception as e:
            print(f"[✘] Error in trailing stop loss system: {str(e)}")
            time.sleep(check_interval)


def process_position(position, existing_sl_orders, risk_amount, position_r_levels, position_type):
    """
    Process a single position or holding for trailing stop loss management.
    
    Args:
        position (dict): Position or holding data
        existing_sl_orders (dict): Dictionary of existing stop loss orders
        risk_amount (float): Risk amount in rupees
        position_r_levels (dict): Dictionary to track R levels for each position
        position_type (str): 'position' or 'holding'
    """
    trading_symbol = position.get('tradingSymbol')
    security_id = position.get('securityId')
    quantity = position.get('netQty', 0)
    buy_avg = position.get('buyAvg', 0)
    unrealized_profit = position.get('unrealizedProfit', 0)
    exchange_segment = position.get('exchangeSegment')
    product_type = position.get('productType')
    
    # Skip if any required value is missing
    if not trading_symbol or not security_id or not quantity or not buy_avg:
        return
    
    # Calculate R value (profit/risk ratio)
    r_value = unrealized_profit / risk_amount if risk_amount > 0 else 0
    
    # Get the position key for tracking R levels
    position_key = f"{trading_symbol}_{security_id}"
    
    # Get current R level (floor value of R)
    current_r_level = int(r_value)
    
    # Get previously recorded R level, default to 0
    previous_r_level = position_r_levels.get(position_key, 0)
    
    # Only proceed if we've reached a new R level and it's at least 1
    if current_r_level >= 1 and current_r_level > previous_r_level:
        # Update the stored R level
        position_r_levels[position_key] = current_r_level
        
        # Calculate new stop loss price based on R level
        # When 1R is hit, move SL to break even + 0.2R
        # When 2R is hit, move SL to 1R
        # When 3R is hit, move SL to 2R, and so on...
        if current_r_level >= 1 and current_r_level < 2:
            # At 1R, move to break even + 0.2R
            sl_r_level = 0.2
        else:
            # At 2R or higher, use arithmetic progression
            sl_r_level = current_r_level - 1
        
        # Calculate the actual stop loss price
        risk_per_share = risk_amount / quantity
        stop_loss_price = round(buy_avg + (risk_per_share * sl_r_level), 2)
        
        print(f"\n[i] Updating trailing stop loss for {trading_symbol}:")
        print(f"    Security ID: {security_id}")
        print(f"    Current R Value: {r_value:.2f}")
        print(f"    New R Level: {current_r_level}")
        print(f"    Stop Loss R Level: {sl_r_level}")
        print(f"    New Stop Loss Price: {stop_loss_price}")
        
        # Check if there's an existing stop loss order
        if trading_symbol in existing_sl_orders:
            existing_order = existing_sl_orders[trading_symbol]
            existing_trigger = existing_order.get('trigger_price', 0)
            
            # Only modify if the new stop loss price is higher (better)
            if stop_loss_price > existing_trigger:
                try:
                    # Modify existing order
                    order_id = existing_order.get('order_id')
                    print(f"    Modifying existing stop loss order: {order_id}")
                    
                    response = dhan.modify_order(
                        order_id=order_id,
                        order_type=dhan.SLM,
                        leg_name="NA",
                        quantity=quantity,
                        price=0,
                        trigger_price=stop_loss_price,
                        disclosed_quantity=0,
                        validity="DAY"
                    )
                    
                    if response.get('status') == 'success':
                        print(f"[✓] Stop loss order modified successfully for {trading_symbol}")
                    else:
                        print(f"[✘] Failed to modify stop loss order for {trading_symbol}")
                        print(f"    Error: {response.get('remarks', 'Unknown error')}")
                except Exception as e:
                    print(f"[✘] Error modifying stop loss order for {trading_symbol}: {str(e)}")
            else:
                print(f"    Existing stop loss at {existing_trigger} is higher than new stop loss at {stop_loss_price}, no modification needed")
        else:
            try:
                # Place new stop loss order
                print(f"    Placing new stop loss order")
                
                response = dhan.place_order(
                    security_id=str(security_id),
                    exchange_segment=getattr(dhan, exchange_segment),
                    transaction_type=dhan.SELL,
                    quantity=quantity,
                    order_type=dhan.SLM,
                    product_type=getattr(dhan, product_type),
                    price=0,
                    trigger_price=stop_loss_price
                )
                
                if response.get('status') == 'success':
                    print(f"[✓] Stop loss order placed successfully for {trading_symbol}")
                    print(f"    Order ID: {response.get('data', {}).get('orderId', 'N/A')}")
                else:
                    print(f"[✘] Failed to place stop loss order for {trading_symbol}")
                    print(f"    Error: {response.get('remarks', 'Unknown error')}")
            except Exception as e:
                print(f"[✘] Error placing stop loss order for {trading_symbol}: {str(e)}")


# This allows the module to be imported into dhan.py
if __name__ == "__main__":
    try:
        # Ask user for risk amount and check interval
        risk_amount = float(input("Enter your risk amount in rupees: "))
        
        if risk_amount <= 0:
            print("[✘] Risk amount must be positive")
        else:
            trailing_stop_loss_system(risk_amount)
    except ValueError:
        print("[✘] Please enter valid numbers")
    except Exception as e:
        print(f"[✘] An unexpected error occurred: {str(e)}")