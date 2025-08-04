from dhanhq import dhanhq

# Initialize Dhan API client
dhan = dhanhq(
    "1103203149", "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzUxMiJ9.eyJpc3MiOiJkaGFuIiwicGFydG5lcklkIjoiIiwiZXhwIjoxNzU0MzA0ODUzLCJ0b2tlbkNvbnN1bWVyVHlwZSI6IlNFTEYiLCJ3ZWJob29rVXJsIjoiIiwiZGhhbkNsaWVudElkIjoiMTEwMzIwMzE0OSJ9.g93bYzEAhdsONnBylK6REIJOKSrIOp9gME_zyYIJo4XmikfAqbRR4NIr7y5nB5fsFF5r-aLPPEu3mDVSlkykeg"
)
print(type(dhan.get_positions()))

response = {'status': 'success', 'remarks': '', 'data': [{'dhanClientId': '1103203149', 'tradingSymbol': 'MCX', 'securityId': '31181', 'positionType': 'CLOSED', 'exchangeSegment': 'NSE_EQ', 'productType': 'CNC', 'buyAvg': 7812.0, 'costPrice': 7812.0, 'buyQty': 1, 'sellAvg': 7824.0, 'sellQty': 1, 'netQty': 0, 'realizedProfit': 12.0, 'unrealizedProfit': 0.0, 'rbiReferenceRate': 1.0, 'multiplier': 1, 'carryForwardBuyQty': 0, 'carryForwardSellQty': 0, 'carryForwardBuyValue': 0.0, 'carryForwardSellValue': 0.0, 'dayBuyQty': 1, 'daySellQty': 1, 'dayBuyValue': 7812.0, 'daySellValue': 7824.0, 'drvExpiryDate': '0001-01-01', 'drvOptionType': 'NA', 'drvStrikePrice': 0.0, 'crossCurrency': False}, {'dhanClientId': '1103203149', 'tradingSymbol': 'NBCC', 'securityId': '31415', 'positionType': 'LONG', 'exchangeSegment': 'NSE_EQ', 'productType': 'CNC', 'buyAvg': 110.55, 'costPrice': 110.55, 'buyQty': 24, 'sellAvg': 0.0, 'sellQty': 0, 'netQty': 24, 'realizedProfit': 0.0, 'unrealizedProfit': 0.0, 'rbiReferenceRate': 1.0, 'multiplier': 1, 'carryForwardBuyQty': 0, 'carryForwardSellQty': 0, 'carryForwardBuyValue': 0.0, 'carryForwardSellValue': 0.0, 'dayBuyQty': 24, 'daySellQty': 0, 'dayBuyValue': 2653.2, 'daySellValue': 0.0, 'drvExpiryDate': '0001-01-01', 'drvOptionType': 'NA', 'drvStrikePrice': 0.0, 'crossCurrency': False}, {
    'dhanClientId': '1103203149', 'tradingSymbol': 'IDEA', 'securityId': '14366', 'positionType': 'CLOSED', 'exchangeSegment': 'NSE_EQ', 'productType': 'INTRADAY', 'buyAvg': 6.83, 'costPrice': 6.83, 'buyQty': 1, 'sellAvg': 6.82, 'sellQty': 1, 'netQty': 0, 'realizedProfit': -0.01, 'unrealizedProfit': 0.0, 'rbiReferenceRate': 1.0, 'multiplier': 1, 'carryForwardBuyQty': 0, 'carryForwardSellQty': 0, 'carryForwardBuyValue': 0.0, 'carryForwardSellValue': 0.0, 'dayBuyQty': 1, 'daySellQty': 1, 'dayBuyValue': 6.83, 'daySellValue': 6.82, 'drvExpiryDate': '0001-01-01', 'drvOptionType': 'NA', 'drvStrikePrice': 0.0, 'crossCurrency': False}, {'dhanClientId': '1103203149', 'tradingSymbol': 'PARADEEP', 'securityId': '9741', 'positionType': 'CLOSED', 'exchangeSegment': 'NSE_EQ', 'productType': 'CNC', 'buyAvg': 229.48, 'costPrice': 229.48, 'buyQty': 10, 'sellAvg': 230.24, 'sellQty': 10, 'netQty': 0, 'realizedProfit': 7.6, 'unrealizedProfit': 0.0, 'rbiReferenceRate': 1.0, 'multiplier': 1, 'carryForwardBuyQty': 0, 'carryForwardSellQty': 0, 'carryForwardBuyValue': 0.0, 'carryForwardSellValue': 0.0, 'dayBuyQty': 10, 'daySellQty': 10, 'dayBuyValue': 2294.8, 'daySellValue': 2302.4, 'drvExpiryDate': '0001-01-01', 'drvOptionType': 'NA', 'drvStrikePrice': 0.0, 'crossCurrency': False}]}

 # Fetch all open positions
positions = dhan.get_positions()
        # Fetch all existing orders
order_list = dhan.get_order_list()
full_positions = len(positions)
for pos in positions:
            # Only consider positions with netQty > 0 (open long positions)
            print(type(positions))
            if full_positions >= 0:
                continue

            trading_symbol = positions["tradingSymbol"]
            security_id = positions["securityId"]
            quantity = positions["netQty"]
            buy_avg = positions["buyAvg"]