# ======================================================================
# scripts/08_prepare_powerbi_data.py
# MODULE 8: Gather the finished result files into one folder for Power BI
#
# Run from the project root with:
#     py scripts/08_prepare_powerbi_data.py
# Output folder: powerbi/data/
# ======================================================================

import os
import pandas as pd

OUT_FOLDER = "powerbi/data"
os.makedirs(OUT_FOLDER, exist_ok=True)

# new file name: where it comes from
FILES = {
    "loans.csv":             "data/processed/loans_with_ecl.csv",
    "customers.csv":         "data/raw/customers.csv",
    "portfolio_daily.csv":   "data/processed/portfolio_daily.csv",
    "market_allocation.csv": "data/processed/market_allocation.csv",
    "daily_liquidity.csv":   "data/processed/daily_liquidity.csv",
    "maturity_ladder.csv":   "data/processed/maturity_ladder.csv",
    "issue_log.csv":         "data/processed/issue_log.csv",
    "limit_monitoring.csv":  "reports/limit_monitoring.csv",
    "market_summary.csv":    "reports/market_risk_summary.csv",
    "liquidity_summary.csv": "reports/liquidity_summary.csv",
}

for new_name, source_path in FILES.items():
    if not os.path.exists(source_path):
        print("MISSING FILE:", source_path)
        continue
    data = pd.read_csv(source_path)

    if new_name == "loans.csv":
        # one extra column: the month a loan defaulted, as text such as 2025-10
        data["Default_Month"] = pd.to_datetime(data["Default_Date"]).dt.strftime("%Y-%m")

    data.to_csv(os.path.join(OUT_FOLDER, new_name), index=False)
    print(f"{new_name:<24} {len(data):>6,} rows, {len(data.columns):>2} columns")

print("\nFiles saved in", OUT_FOLDER)