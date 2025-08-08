import time
from dhanhq import dhanhq
import dhan_client
# Initialize Dhan API client
dhan = dhan_client.dhan


def trailing_stop_loss_system(risk_amount, check_interval=15):
    """
    Implements a 2R trailing stop loss system that adjusts stop loss orders based on risk/reward multiples.
    
    Args:
        risk_amount (float): The risk amount in rupees
        check_interval (int): Time in seconds between position checks
    """
    print(f"[✓] Starting 2R trailing stop loss system with risk amount: ₹{risk_amount}")
    
    # Store the current R level for each position to avoid unnecessary order modifications
    position_r_levels = {}
    
    # Store initial quantities and adjusted risk amounts for each position
    position_initial_qty = {}
    position_risk_amounts = {}
    Position_sold_qty = {}
    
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
                            'trigger_price': order.get('triggerPrice', 0), # type: ignore
                            'quantity': order.get('quantity', 0) # type: ignore
                        }
            
            # Process positions
            if 'data' in positions and positions['data']:
                for position in positions['data']:
                    # Only process long positions (netQty > 0)
                    if position.get('positionType') == 'LONG' or position.get('netQty', 0) > 0: # type: ignore
                        process_position(position, existing_sl_orders, risk_amount, position_r_levels, 
                                        position_initial_qty, position_risk_amounts, 'position')
            
            # Process holdings
            if 'data' in holdings and holdings['data']:
                for holding in holdings['data']:
                    # Calculate unrealized profit for holdings
                    quantity = holding.get('dpQty', 0) # type: ignore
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
                    holding['exchangeSegment'] = 'NSE'  # type: ignore # Assuming all holdings are equity
                    holding['productType'] = 'CNC'  # type: ignore # Assuming all holdings are delivery
                    
                    # Process the holding like a position
                    process_position(holding, existing_sl_orders, risk_amount, position_r_levels, 
                                    position_initial_qty, position_risk_amounts, 'holding')
            
            time.sleep(check_interval)
            
        except Exception as e:
            print(f"[✘] Error in trailing stop loss system: {str(e)}")
            time.sleep(check_interval)


def process_position(position, existing_sl_orders, risk_amount, position_r_levels, 
                    position_initial_qty, position_risk_amounts, position_type, position_sold_qty={}):
    """
    Process a single position or holding for trailing stop loss management.
    
    Args:
        position (dict): Position or holding data
        existing_sl_orders (dict): Dictionary of existing stop loss orders
        risk_amount (float): Risk amount in rupees
        position_r_levels (dict): Dictionary to track R levels for each position
        position_initial_qty (dict): Dictionary to track initial quantities for each position
        position_risk_amounts (dict): Dictionary to track adjusted risk amounts for each position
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
    
    # Get the position key for tracking
    position_key = f"{trading_symbol}_{security_id}"
    
    # Store initial quantity if not already stored
    if position_key not in position_initial_qty:
        position_initial_qty[position_key] = quantity
    
    # Store initial risk amount if not already stored
    if position_key not in position_risk_amounts:
        position_risk_amounts[position_key] = risk_amount
    # Store initial sold quantity if not already stored
    if position_key not in position_sold_qty:
        position_sold_qty[position_key] = 0

    # Get the current risk amount for this position
    current_risk_amount = position_risk_amounts[position_key]
    
    # Calculate R value (profit/risk ratio) using the current risk amount
    r_value = unrealized_profit / current_risk_amount if current_risk_amount > 0 else 0
    
    # Get current R level (floor value of R)
    current_r_level = int(r_value)
    
    # Get previously recorded R level, default to 0
    previous_r_level = position_r_levels.get(position_key, 0)
    
    # Only proceed if we've reached a new R level and it's at least 1
    if current_r_level >= 1 and current_r_level > previous_r_level:
        # Update the stored R level
        position_r_levels[position_key] = current_r_level
        
        # Get initial quantity for this position
        initial_quantity = position_initial_qty[position_key]
        
        # Calculate new stop loss price based on R level and 2R trailing logic
        if current_r_level == 1:
            # At 1R, move SL to half the risk amount
            sl_r_level = 0.5
        elif current_r_level >= 2 and current_r_level < 3:
            # At 2R, move SL to 0.2R
            sl_r_level = 0.2
            # Cut 20% of the initial quantity
            qty_to_sell = int(initial_quantity * 0.2)
            if qty_to_sell > 0:
                # Reduce risk amount by 20%
                position_risk_amounts[position_key] = max(current_risk_amount - (risk_amount * 0.2), 1e-6)
                # ensuring to don't sell more the existing
                # Place a market sell order for 20% of initial quantity
                place_quantity_reduction_order(security_id, exchange_segment, product_type, qty_to_sell, trading_symbol)
        else:
            # For 3R and above, use the formula: SL at (R-2)R
            sl_r_level = current_r_level - 2
            
            # For even R levels (4R, 6R, etc.), cut another 20% of initial quantity
            if current_r_level % 2 == 0 and current_r_level >= 4:
                qty_to_sell = int(initial_quantity * 0.2)
                if qty_to_sell > 0:
                    # Place a market sell order for 20% of initial quantity
                    place_quantity_reduction_order(security_id, exchange_segment, product_type, qty_to_sell, trading_symbol)
                     # Reduce risk amount by 20%
                    position_risk_amounts[position_key] = max(current_risk_amount - (risk_amount * 0.2), 1e-6)
                    # ensuring to don't sell more the existing

        # Calculate the actual stop loss price
        risk_per_share = current_risk_amount / quantity
        stop_loss_price = round(buy_avg + (risk_per_share * sl_r_level), 2)
        
        print(f"\n[i] Updating trailing stop loss for {trading_symbol}:")
        print(f"    Security ID: {security_id}")
        print(f"    Current R Value: {r_value:.2f}")
        print(f"    New R Level: {current_r_level}")
        print(f"    Stop Loss R Level: {sl_r_level}")
        print(f"    New Stop Loss Price: {stop_loss_price}")
        print(f"    Current Quantity: {quantity}")
        print(f"    Initial Quantity: {initial_quantity}")
        print(f"    Current Risk Amount: {current_risk_amount:.2f}")
        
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


def place_quantity_reduction_order(security_id, exchange_segment, product_type, quantity, trading_symbol):
    """
    Place a market sell order to reduce position quantity.
    
    Args:
        security_id (str): Security ID
        exchange_segment (str): Exchange segment
        product_type (str): Product type
        quantity (int): Quantity to sell
        trading_symbol (str): Trading symbol for logging
    """
    try:
        print(f"    Placing market sell order for {quantity} shares of {trading_symbol}")
        
        response = dhan.place_order(
            security_id=str(security_id),
            exchange_segment=getattr(dhan, exchange_segment),
            transaction_type=dhan.SELL,
            quantity=quantity,
            order_type=dhan.MARKET,
            product_type=getattr(dhan, product_type),
            price=0
        )
        
        if response.get('status') == 'success':
            print(f"[✓] Market sell order placed successfully for {trading_symbol}")
            print(f"    Order ID: {response.get('data', {}).get('orderId', 'N/A')}")
        else:
            print(f"[✘] Failed to place market sell order for {trading_symbol}")
            print(f"    Error: {response.get('remarks', 'Unknown error')}")
    except Exception as e:
        print(f"[✘] Error placing market sell order for {trading_symbol}: {str(e)}")


# This allows the module to be imported into dhan.py
if __name__ == "__main__":
    try:
        # Get risk amount from config
        risk_amount = dhan_client.Risk_Amount  # type: ignore
        
        if risk_amount <= 0:
            print("[✘] Risk amount must be positive")
        else:
            trailing_stop_loss_system(risk_amount)
    except ValueError:
        print("[✘] Please enter valid numbers")
    except Exception as e:
        print(f"[✘] An unexpected error occurred: {str(e)}")