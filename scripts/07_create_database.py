# ======================================================================
# scripts/07_create_database.py
# MODULE 7: Load the project CSV files into a SQLite database
#
# SQLite is a small database that lives in one file. Python has it built in.
# Run from the project root with:
#     py scripts/07_create_database.py
# ======================================================================

import os
import sqlite3
import pandas as pd

DB_PATH = "data/processed/risk_analytics.db"

# table name: the CSV file that fills it
TABLES = {
    "customers":       "data/raw/customers.csv",
    "loans_source":    "data/raw/loans_source.csv",
    "loans_reporting": "data/raw/loans_reporting.csv",
    "payments":        "data/raw/payments.csv",
    "assumptions":     "config/assumptions.csv",
    "risk_limits":     "config/risk_limits.csv",
    "issue_log":       "data/processed/issue_log.csv",
}

# start fresh each time, so the script can be run again safely
if os.path.exists(DB_PATH):
    os.remove(DB_PATH)

connection = sqlite3.connect(DB_PATH)

for table_name, csv_path in TABLES.items():
    if not os.path.exists(csv_path):
        print("MISSING FILE:", csv_path)
        continue
    data = pd.read_csv(csv_path)
    data.to_sql(table_name, connection, index=False)
    print(f"{table_name:<16} {len(data):>7,} rows loaded from {csv_path}")

connection.close()
print("\nDatabase saved to", DB_PATH)