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

print(dhan.get_holdings())