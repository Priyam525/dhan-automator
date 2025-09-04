# dhan_client.py
import json
from dhanhq import dhanhq

with open("config.json", "r") as file:
    config = json.load(file)
# Your credentials
CLIENT_ID = config["dhan"]["client_id"]
ACCESS_TOKEN = config["dhan"]["access_token"]
Risk_Amount = config["TradingDetails"]["RiskAmount"]

# Create a singleton Dhan client
dhan = dhanhq(CLIENT_ID, ACCESS_TOKEN)
response = [{'status': 'success', 'remarks': '', 'data': [{'dhanClientId': '1103203149', 'tradingSymbol': 'TATAMOTORS', 'securityId': '3456', 'positionType': 'SHORT', 'exchangeSegment': 'NSE_EQ', 'productType': 'INTRADAY', 'buyAvg': 0.0, 'costPrice': 687.35, 'buyQty': 0, 'sellAvg': 687.35, 'sellQty': 1, 'netQty': -1, 'realizedProfit': 0.0, 'unrealizedProfit': 0.4, 'rbiReferenceRate': 1.0, 'multiplier': 1, 'carryForwardBuyQty': 0, 'carryForwardSellQty': 0, 'carryForwardBuyValue': 0.0, 'carryForwardSellValue': 0.0, 'dayBuyQty': 0, 'daySellQty': 1, 'dayBuyValue': 0.0, 'daySellValue': 687.35, 'drvExpiryDate': '0001-01-01', 'drvOptionType': 'NA', 'drvStrikePrice': 0.0, 'crossCurrency': False}]}]