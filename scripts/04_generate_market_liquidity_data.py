# ======================================================================
# scripts/04_generate_market_liquidity_data.py
# MODULES 4 and 5: Generate synthetic market and liquidity data
#
# All data is SYNTHETIC (invented). Prices are random walks, not real markets.
# Run from the project root with:
#     py scripts/04_generate_market_liquidity_data.py
# ======================================================================

import os
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)            # same seed = same data every run
os.makedirs("data/raw", exist_ok=True)

# ----------------------------------------------------------------------
# SECTION 1: Market prices (random walks)
# Each day: new price = old price x (1 + a random daily return)
# ----------------------------------------------------------------------
N_DAYS = 250
dates = pd.bdate_range(end="2025-12-31", periods=N_DAYS)   # business days only

# name: (start price, average daily return, daily volatility)
INSTRUMENTS = {
    "Equity_Index_Fund":  (1000.0, 0.0004, 0.011),
    "Large_Cap_Stock":    (500.0,  0.0004, 0.015),
    "Govt_Bond_Fund":     (100.0,  0.0001, 0.003),
    "Corp_Bond_Fund":     (100.0,  0.0002, 0.005),
    "USD_INR":            (83.0,   0.0001, 0.004),
    "Gold_per_gram":      (6000.0, 0.0003, 0.009),
}

prices = pd.DataFrame({"Date": dates})
for name, (start, drift, vol) in INSTRUMENTS.items():
    daily_returns = rng.normal(drift, vol, size=N_DAYS)
    if name in ("Equity_Index_Fund", "Large_Cap_Stock"):
        daily_returns[120:123] = -0.03                      # a 3-day market dip
    price_path = start * np.cumprod(1 + daily_returns)      # running product = price over time
    prices[name] = np.round(price_path, 2)

prices["Date"] = prices["Date"].dt.strftime("%Y-%m-%d")
prices.to_csv("data/raw/market_prices.csv", index=False)

# ----------------------------------------------------------------------
# SECTION 2: Holdings (what the bank owns)
# ----------------------------------------------------------------------
holdings = pd.DataFrame({
    "Holding_ID":  ["H01", "H02", "H03", "H04", "H05", "H06"],
    "Asset_Class": ["Equity", "Equity", "Government Bond", "Corporate Bond", "Foreign Exchange", "Commodity"],
    "Instrument":  ["Equity_Index_Fund", "Large_Cap_Stock", "Govt_Bond_Fund", "Corp_Bond_Fund", "USD_INR", "Gold_per_gram"],
    "Quantity":    [20000, 40000, 300000, 150000, 150000, 2500],
    "Currency":    ["INR", "INR", "INR", "INR", "USD", "INR"],
})
holdings.to_csv("data/raw/market_holdings.csv", index=False)

# ----------------------------------------------------------------------
# SECTION 3: Cash flows for the next 30 days (business days of Jan 2026)
# ----------------------------------------------------------------------
OPENING_CASH = 600_000_000.0                                # Rs. 600 million (invented)
flow_dates = pd.bdate_range(start="2026-01-01", periods=22)

# category: (direction, minimum amount, maximum amount)
FLOWS = {
    "Loan repayments":      ("Inflow",  40_000_000, 70_000_000),
    "Interest income":      ("Inflow",   5_000_000, 10_000_000),
    "Deposit withdrawals":  ("Outflow", 35_000_000, 60_000_000),
    "Interest paid":        ("Outflow",  3_000_000,  6_000_000),
    "Operating expenses":   ("Outflow",  4_000_000,  7_000_000),
    "Loan disbursements":   ("Outflow", 10_000_000, 30_000_000),
}

cash_rows = []
for d in flow_dates:
    for category, (direction, low, high) in FLOWS.items():
        cash_rows.append({
            "Date": d.strftime("%Y-%m-%d"),
            "Category": category,
            "Direction": direction,
            "Amount": round(float(rng.uniform(low, high)), 2),
        })
cash_flows = pd.DataFrame(cash_rows)
cash_flows.to_csv("data/raw/cash_flows.csv", index=False)

# ----------------------------------------------------------------------
# SECTION 4: Liquid assets (used for the simplified LCR in Module 5)
# ----------------------------------------------------------------------
liquid_assets = pd.DataFrame({
    "Asset": ["Cash and central bank balances", "Government securities", "Corporate bonds (high quality)"],
    "Level": ["Level 1", "Level 1", "Level 2"],
    "Market_Value": [OPENING_CASH, 250_000_000.0, 120_000_000.0],
    "Haircut": [0.00, 0.00, 0.15],                           # haircut = value cut for safety
})
liquid_assets.to_csv("data/raw/liquid_assets.csv", index=False)

# ----------------------------------------------------------------------
# SECTION 5: Maturity profile (assets vs liabilities by time bucket)
# ----------------------------------------------------------------------
buckets = ["0-7 days", "8-30 days", "31-90 days", "91-180 days", "181-365 days", "Over 1 year"]
assets_maturing = [150_000_000, 220_000_000, 300_000_000, 380_000_000, 520_000_000, 1_730_000_000]
liabilities_maturing = [520_000_000, 480_000_000, 520_000_000, 430_000_000, 380_000_000, 970_000_000]

maturity = pd.DataFrame({
    "Bucket": buckets,
    "Assets_Maturing": [float(x) for x in assets_maturing],
    "Liabilities_Maturing": [float(x) for x in liabilities_maturing],
})
maturity.to_csv("data/raw/maturity_profile.csv", index=False)

# ----------------------------------------------------------------------
# SECTION 6: Print a summary so you can check your run
# ----------------------------------------------------------------------
print("DONE. Files saved in data/raw/\n")
print("market_prices:", prices.shape, "from", prices["Date"].iloc[0], "to", prices["Date"].iloc[-1])
print("\nLast prices:")
print(prices.iloc[-1].to_string())

last = prices.iloc[-1]
mv = holdings["Quantity"] * holdings["Instrument"].map(last)
print("\nHolding market values (Rs.):")
for hid, inst, v in zip(holdings["Holding_ID"], holdings["Instrument"], mv):
    print(f"  {hid} {inst:<20} {v:>18,.2f}")
print(f"  Total portfolio value        {mv.sum():>18,.2f}")

inflow = cash_flows.loc[cash_flows["Direction"] == "Inflow", "Amount"].sum()
outflow = cash_flows.loc[cash_flows["Direction"] == "Outflow", "Amount"].sum()
print("\ncash_flows:", cash_flows.shape)
print(f"  Total inflows:   {inflow:>18,.2f}")
print(f"  Total outflows:  {outflow:>18,.2f}")
print(f"  Net:             {inflow - outflow:>18,.2f}")
print(f"  Opening cash:    {OPENING_CASH:>18,.2f}")
print(f"  Closing cash:    {OPENING_CASH + inflow - outflow:>18,.2f}")
