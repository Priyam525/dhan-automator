import pandas as pd
from dhanhq import dhanhq

dhan = dhanhq(
    client_id="",               # Dhan Client ID
    access_token="eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzUxMiJ9.eyJpc3MiOiJkaGFuIiwicGFydG5lcklkIjoiIiwiZXhwIjoxNzU0MzA0ODUzLCJ0b2tlbkNvbnN1bWVyVHlwZSI6IlNFTEYiLCJ3ZWJob29rVXJsIjoiIiwiZGhhbkNsaWVudElkIjoiMTEwMzIwMzE0OSJ9.g93bYzEAhdsONnBylK6REIJOKSrIOp9gME_zyYIJo4XmikfAqbRR4NIr7y5nB5fsFF5r-aLPPEu3mDVSlkykeg"          # Dhan API Access Token
)

# To place the order
def place_order(
    security_id: int,
    quantity: int,
    transaction_type: str = "BUY",
    product_type: str = "DELIVERY",
    order_type: str = "MARKET",
    exchange_segment: str = "NSE"  # Corrected from "NSE_EQ" to "NSE"
):
    try:
        response = dhan.place_order(
           security_id=security_id,
           exchange_segment=dhan.NSE,
           transaction_type=dhan.BUY,
           quantity=quantity,
           order_type=dhan.MARKET,
           product_type=dhan.INTRA,
           price=0
        )

        print("[✓] Order Placed Successfully:")
        print(response)
        return response

    except Exception as e:
        print("[‼] Error placing order:", e)


# To get security ID for a given trading symbol in NSE segment:
def get_security_id(
    target_symbol: str,
    url: str = "https://images.dhan.co/api-data/api-scrip-master.csv"
):
    """
    Return and print SEM_SMST_SECURITY_ID for a given trading symbol in NSE segment.
    """
    try:
        df = pd.read_csv(url, low_memory=False)
        df.columns = df.columns.str.strip().str.upper()

        # Clean necessary columns
        df['SEM_EXM_EXCH_ID'] = df['SEM_EXM_EXCH_ID'].astype(str).str.strip().str.upper()
        df['SEM_TRADING_SYMBOL'] = df['SEM_TRADING_SYMBOL'].astype(str).str.strip().str.upper()

        # Filter NSE
        nse_df = df[df['SEM_EXM_EXCH_ID'] == 'NSE']

        if nse_df.empty:
            print("[✘] No rows found for NSE segment.")
            return

        # Match symbol exactly
        match = nse_df[nse_df['SEM_TRADING_SYMBOL'] == target_symbol.upper()]

        if match.empty:
            print(f"[✘] No matching symbol found for '{target_symbol}'.")
            return

        # Print only security IDs
        security_id = match['SEM_SMST_SECURITY_ID'].iloc[0]  # Get first match
        print(f"[✓] Security ID for '{target_symbol.upper()}': {security_id}")
        return security_id

    except Exception as e:
        print(f"[‼] Error: {e}")

# Run only when this script is executed directly
if __name__ == "__main__":
    symbol = input("Enter the trading symbol: ")
    security_id = get_security_id(symbol)


    if security_id:
        quantity = int(input("Enter the quantity to buy: "))
        place_order(
            security_id=int(security_id),
            quantity=quantity
        )
    else:
        print("[✘] Unable to place order due to missing security ID.")