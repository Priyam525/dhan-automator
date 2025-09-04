from dhan_client import dhan, Risk_Amount

def modify_pending_sell_sl_orders():
    orders = dhan.get_order_list()
    if orders.get('status') != 'success':
        print("[✘] Could not fetch order list.")
        return

    # Step 1: Filter pending SELL stop loss orders
    pending_sell_sl_orders = []
    for order in orders.get('data', []):
        if (
            order.get('transactionType', '').upper() == 'SELL'
            and order.get('orderType', '').upper() in ['STOPLOSS', 'STOP_LOSS_MARKET']
            and order.get('orderStatus', '').upper() == 'PENDING'
        ):
            pending_sell_sl_orders.append(order)

    if not pending_sell_sl_orders:
        print("[i] No pending SELL stop loss orders found.")
        return

    # Step 2: Collect data and process each order
    for order in pending_sell_sl_orders:
        print(f"[→] Processing order: {order.get('orderId')} for {order.get('tradingSymbol')}")
        security_id = order.get('securityId')
        quantity = order.get('quantity', 0)
        trigger_price = order.get('triggerPrice', 0)
        product_type = order.get('productType')
        exchange_segment = order.get('exchangeSegment', 'NSE')
        # Calculate trailing jump
        trailing_jump = round(Risk_Amount / quantity, 2) if quantity else 0

        # Step 3: Cancel the old order
        try:
            cancel_resp = dhan.cancel_order(order_id=order['orderId'])
            print(f"[✓] Cancelled order {order['orderId']}: {cancel_resp}")
        except Exception as e:
            print(f"[✘] Failed to cancel order {order['orderId']}: {e}")
            continue

        # Step 4: Place new SL order with trailing jump (super order)
        try:
            place_resp = dhan.place_order(
                security_id=str(security_id),
                exchange_segment=exchange_segment,
                transaction_type="SELL",
                quantity=quantity,
                order_type="SL-M",  # SLM order
                product_type=product_type,
                price=0,
                trigger_price=trigger_price,  # Use old trigger price
                trailingJump=trailing_jump   # Super order trailing jump
            )
            print(f"[✓] Placed new SLM order for {order.get('tradingSymbol')}: {place_resp}")
        except Exception as e:
            print(f"[✘] Failed to place new SLM order for {order.get('tradingSymbol')}: {e}")

if __name__ == "__main__":
    modify_pending_sell_sl_orders()
