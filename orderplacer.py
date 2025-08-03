from dhanhq import dhanhq

dhan = dhanhq(
    "1103203149","eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzUxMiJ9.eyJpc3MiOiJkaGFuIiwicGFydG5lcklkIjoiIiwiZXhwIjoxNzU0MzA0ODUzLCJ0b2tlbkNvbnN1bWVyVHlwZSI6IlNFTEYiLCJ3ZWJob29rVXJsIjoiIiwiZGhhbkNsaWVudElkIjoiMTEwMzIwMzE0OSJ9.g93bYzEAhdsONnBylK6REIJOKSrIOp9gME_zyYIJo4XmikfAqbRR4NIr7y5nB5fsFF5r-aLPPEu3mDVSlkykeg"          # Dhan API Access Token
)


dhan.place_order(security_id='1333',            # HDFC Bank
    exchange_segment=dhan.NSE,
    transaction_type=dhan.BUY,
    quantity=10,
    order_type=dhan.MARKET,
    product_type=dhan.INTRA,
    price=0)

