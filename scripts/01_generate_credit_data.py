# ======================================================================
# scripts/01_generate_credit_data.py
# MODULE 1: Generate synthetic credit-risk datasets
#
# All data is SYNTHETIC (invented). No real customer or bank data.
# Run from the project root with:   py scripts/01_generate_credit_data.py
#
# Files created in data/raw/:
#   customers.csv          1,000 customers
#   loans_source.csv       2,000 loans, the clean "system of record"
#   loans_reporting.csv    the reporting extract (has planted problems)
#   payments.csv           monthly payment history for 2025
#   answer_key.csv         summary numbers your Module 2 work must reproduce
#   answer_key_details.csv which loan got which planted problem
# ======================================================================

import os
import numpy as np
import pandas as pd

# ----------------------------------------------------------------------
# SECTION 1: Settings
# ----------------------------------------------------------------------
SEED = 42                                  # same seed = same data every run
rng = np.random.default_rng(SEED)          # the random number generator

REPORTING_DATE = pd.Timestamp("2025-12-31")
N_CUSTOMERS = 1000
N_LOANS = 2000

os.makedirs("data/raw", exist_ok=True)     # create the folder if missing

# ----------------------------------------------------------------------
# SECTION 2: Customers
# ----------------------------------------------------------------------
customer_ids = [f"C{i:04d}" for i in range(1, N_CUSTOMERS + 1)]
customer_types = ["Retail"] * 800 + ["SME"] * 150 + ["Corporate"] * 50

regions = rng.choice(
    ["North", "South", "East", "West", "Central"],
    size=N_CUSTOMERS,
    p=[0.28, 0.27, 0.15, 0.22, 0.08],
)

business_industries = ["Manufacturing", "Real Estate", "IT Services", "Healthcare",
                       "Textiles", "Agriculture", "Hospitality", "Retail Trade"]
business_probs = [0.22, 0.20, 0.16, 0.10, 0.12, 0.06, 0.06, 0.08]

industries = []
for c_type in customer_types:
    if c_type == "Retail":
        industries.append("Individual")
    else:
        industries.append(str(rng.choice(business_industries, p=business_probs)))

onboard_days = rng.integers(0, 3288, size=N_CUSTOMERS)   # 2015 to 2023
onboarding_dates = pd.Timestamp("2015-01-01") + pd.to_timedelta(onboard_days, unit="D")

customers = pd.DataFrame({
    "Customer_ID": customer_ids,
    "Customer_Type": customer_types,
    "Region": regions,
    "Industry": industries,
    "Onboarding_Date": onboarding_dates.strftime("%Y-%m-%d"),
})

# ----------------------------------------------------------------------
# SECTION 3: Loans (the clean source system)
# ----------------------------------------------------------------------
# Assumptions per product (all invented, for education only)
PRODUCTS = {
    "Home Loan":      {"cust": "Retail",    "exp_min": 1_500_000, "exp_max": 8_000_000,  "base_rate": 8.5,  "term": (10, 25), "share": 0.18},
    "Personal Loan":  {"cust": "Retail",    "exp_min": 50_000,    "exp_max": 800_000,    "base_rate": 11.0, "term": (2, 5),   "share": 0.25},
    "Auto Loan":      {"cust": "Retail",    "exp_min": 300_000,   "exp_max": 1_500_000,  "base_rate": 9.0,  "term": (3, 7),   "share": 0.17},
    "Credit Card":    {"cust": "Retail",    "exp_min": 20_000,    "exp_max": 300_000,    "base_rate": 36.0, "term": (3, 5),   "share": 0.20},
    "SME Loan":       {"cust": "SME",       "exp_min": 500_000,   "exp_max": 5_000_000,  "base_rate": 10.5, "term": (3, 10),  "share": 0.15},
    "Corporate Loan": {"cust": "Corporate", "exp_min": 5_000_000, "exp_max": 50_000_000, "base_rate": 8.0,  "term": (3, 10),  "share": 0.05},
}

RATINGS = ["AAA", "AA", "A", "BBB", "BB", "B", "CCC"]
RATING_PROBS = [0.05, 0.12, 0.25, 0.30, 0.16, 0.09, 0.03]
RISK_CATEGORY = {"AAA": "Low", "AA": "Low", "A": "Low",
                 "BBB": "Medium", "BB": "Medium", "B": "High", "CCC": "High"}
RATE_SPREAD = {"AAA": 0.0, "AA": 0.5, "A": 1.0, "BBB": 1.75, "BB": 3.0, "B": 4.5, "CCC": 6.5}
# Worse rating = more likely to miss payments
DELINQ_MULTIPLIER = {"AAA": 0.2, "AA": 0.4, "A": 0.7, "BBB": 1.0, "BB": 2.0, "B": 3.5, "CCC": 6.0}

# If a loan is delinquent, how many months in a row were missed (1 to 12)?
MISSED_MONTH_WEIGHTS = np.array([30, 20, 12, 8, 6, 5, 4, 4, 3, 3, 2, 3], dtype=float)
MISSED_MONTH_PROBS = MISSED_MONTH_WEIGHTS / MISSED_MONTH_WEIGHTS.sum()

# Payments are due on the 15th of each month of 2025
DUE_DATES_2025 = [pd.Timestamp(2025, m, 15) for m in range(1, 13)]

# Which customers can hold which product type
customers_by_type = {
    t: customers.loc[customers["Customer_Type"] == t, "Customer_ID"].tolist()
    for t in ["Retail", "SME", "Corporate"]
}

product_names = list(PRODUCTS.keys())
product_probs = [PRODUCTS[p]["share"] for p in product_names]

loan_rows = []
missed_months_by_loan = {}   # remembered so payments.csv matches the loans

for i in range(1, N_LOANS + 1):
    loan_id = f"L{i:05d}"
    product = str(rng.choice(product_names, p=product_probs))
    settings = PRODUCTS[product]

    customer_id = str(rng.choice(customers_by_type[settings["cust"]]))
    rating = str(rng.choice(RATINGS, p=RATING_PROBS))

    exposure = round(rng.uniform(settings["exp_min"], settings["exp_max"]) / 1000) * 1000
    outstanding = round(exposure * rng.uniform(0.20, 0.95), 2)
    interest = round(settings["base_rate"] + RATE_SPREAD[rating] + rng.uniform(-0.25, 0.25), 2)

    # Dates
    orig_date = pd.Timestamp("2019-01-01") + pd.Timedelta(days=int(rng.integers(0, 2192)))
    term_years = int(rng.integers(settings["term"][0], settings["term"][1] + 1))
    maturity = orig_date + pd.Timedelta(days=term_years * 365)
    if maturity < pd.Timestamp("2026-06-30"):          # keep every loan alive through 2025
        maturity = pd.Timestamp("2026-06-30") + pd.Timedelta(days=int(rng.integers(0, 365)))

    # Delinquency: how many months in a row were missed?
    p_delinquent = min(0.09 * DELINQ_MULTIPLIER[rating], 0.70)
    if rng.random() < p_delinquent:
        missed = int(rng.choice(np.arange(1, 13), p=MISSED_MONTH_PROBS))
    else:
        missed = 0
    missed_months_by_loan[loan_id] = missed

    if missed == 0:
        dpd = 0
        status = "Current"
        default_flag = 0
        default_date = None
    else:
        first_missed_due = DUE_DATES_2025[12 - missed]
        dpd = (REPORTING_DATE - first_missed_due).days     # days past due
        if dpd >= 90:
            status = "Default"
            default_flag = 1
            default_date = (first_missed_due + pd.Timedelta(days=90)).strftime("%Y-%m-%d")
        else:
            status = "Overdue"
            default_flag = 0
            default_date = None

    loan_rows.append({
        "Loan_ID": loan_id,
        "Customer_ID": customer_id,
        "Product_Type": product,
        "Origination_Date": orig_date.strftime("%Y-%m-%d"),
        "Maturity_Date": maturity.strftime("%Y-%m-%d"),
        "Exposure_Amount": float(exposure),
        "Outstanding_Balance": outstanding,
        "Interest_Rate": interest,
        "Credit_Rating": rating,
        "Risk_Category": RISK_CATEGORY[rating],
        "Days_Past_Due": dpd,
        "Payment_Status": status,
        "Default_Flag": default_flag,
        "Default_Date": default_date,
        "Reporting_Date": REPORTING_DATE.strftime("%Y-%m-%d"),
    })

loans_source = pd.DataFrame(loan_rows)

# ----------------------------------------------------------------------
# SECTION 4: Payments (monthly history, Jan to Dec 2025)
# ----------------------------------------------------------------------
payment_rows = []
payment_counter = 1

for _, loan in loans_source.iterrows():
    missed = missed_months_by_loan[loan["Loan_ID"]]
    amount_due = round(loan["Exposure_Amount"] * 0.02, 2)    # simple assumption: 2% of limit per month

    for month_number, due_date in enumerate(DUE_DATES_2025, start=1):
        is_missed = (missed > 0) and (month_number > 12 - missed)
        if is_missed:
            paid_date = None
            amount_paid = 0.0
            pay_status = "Missed"
        else:
            offset = int(rng.integers(-5, 4))                # paid 5 days early to 3 days late
            paid_date = (due_date + pd.Timedelta(days=offset)).strftime("%Y-%m-%d")
            amount_paid = amount_due
            pay_status = "Paid"

        payment_rows.append({
            "Payment_ID": f"PAY{payment_counter:06d}",
            "Loan_ID": loan["Loan_ID"],
            "Due_Date": due_date.strftime("%Y-%m-%d"),
            "Paid_Date": paid_date,
            "Amount_Due": amount_due,
            "Amount_Paid": amount_paid,
            "Payment_Status": pay_status,
        })
        payment_counter += 1

payments = pd.DataFrame(payment_rows)

# ----------------------------------------------------------------------
# SECTION 5: Reporting extract = copy of source + PLANTED problems
# ----------------------------------------------------------------------
reporting = loans_source.copy()
original_source = loans_source.copy()       # untouched copy, used for the "extra" loans

shuffled = rng.permutation(len(reporting))  # random order of row positions
# Each problem gets its OWN group of loans, so groups never overlap
drop_idx          = shuffled[0:15]      # 15 loans missing from reporting
material_idx      = shuffled[15:30]     # 15 balances changed by 5% to 30%
rounding_idx      = shuffled[30:35]     # 5 balances off by 0.50 (rounding)
rating_idx        = shuffled[35:43]     # 8 different credit ratings
missing_rate_idx  = shuffled[43:68]     # 25 missing credit ratings
negative_idx      = shuffled[68:83]     # 15 negative balances (invalid)
lower_idx         = shuffled[83:98]     # 15 product names in lowercase
space_idx         = shuffled[98:113]    # 15 product names with trailing space

details = []   # (Loan_ID, issue) for the answer key


def log_issue(indexes, issue):
    for pos in indexes:
        details.append((reporting.loc[pos, "Loan_ID"], issue))


# 5a. Material balance differences
factors = rng.uniform(0.05, 0.30, size=len(material_idx)) * rng.choice([-1, 1], size=len(material_idx))
reporting.loc[material_idx, "Outstanding_Balance"] = (
    reporting.loc[material_idx, "Outstanding_Balance"] * (1 + factors)
).round(2)
log_issue(material_idx, "Balance mismatch (material)")

# 5b. Tiny rounding differences
reporting.loc[rounding_idx, "Outstanding_Balance"] = (
    reporting.loc[rounding_idx, "Outstanding_Balance"] + rng.choice([-0.50, 0.50], size=len(rounding_idx))
).round(2)
log_issue(rounding_idx, "Balance mismatch (rounding, under 1.00)")

# 5c. Different credit rating
NEXT_RATING = {"AAA": "AA", "AA": "A", "A": "BBB", "BBB": "BB", "BB": "B", "B": "CCC", "CCC": "B"}
reporting.loc[rating_idx, "Credit_Rating"] = reporting.loc[rating_idx, "Credit_Rating"].map(NEXT_RATING)
log_issue(rating_idx, "Credit rating mismatch")

# 5d. Missing credit rating
reporting.loc[missing_rate_idx, "Credit_Rating"] = np.nan
log_issue(missing_rate_idx, "Missing Credit_Rating")

# 5e. Negative balance (invalid value)
reporting.loc[negative_idx, "Outstanding_Balance"] = -reporting.loc[negative_idx, "Outstanding_Balance"]
log_issue(negative_idx, "Negative Outstanding_Balance (invalid)")

# 5f. Inconsistent product names
reporting.loc[lower_idx, "Product_Type"] = reporting.loc[lower_idx, "Product_Type"].str.lower()
log_issue(lower_idx, "Product_Type lowercase")
reporting.loc[space_idx, "Product_Type"] = reporting.loc[space_idx, "Product_Type"] + " "
log_issue(space_idx, "Product_Type trailing space")

# 5g. Remove 15 loans from the reporting extract
log_issue(drop_idx, "Missing from reporting (in source only)")
reporting = reporting.drop(index=drop_idx)

# 5h. Add 10 loans that exist ONLY in reporting (new IDs L09001 to L09010)
extra_pos = rng.choice(len(original_source), size=10, replace=False)
extra_rows = original_source.iloc[extra_pos].copy()
extra_rows["Loan_ID"] = [f"L{9000 + k:05d}" for k in range(1, 11)]
for loan_id in extra_rows["Loan_ID"]:
    details.append((loan_id, "In reporting only (not in source)"))
reporting = pd.concat([reporting, extra_rows], ignore_index=True)

# 5i. Sort by Loan_ID, then add 20 exact duplicate rows
reporting = reporting.sort_values("Loan_ID", kind="stable").reset_index(drop=True)
dup_pos = rng.choice(len(reporting), size=20, replace=False)
duplicate_rows = reporting.iloc[dup_pos].copy()
for loan_id in duplicate_rows["Loan_ID"]:
    details.append((loan_id, "Exact duplicate row"))
reporting = pd.concat([reporting, duplicate_rows], ignore_index=True)
reporting = reporting.sort_values("Loan_ID", kind="stable").reset_index(drop=True)

# ----------------------------------------------------------------------
# SECTION 6: Save the files
# ----------------------------------------------------------------------
customers.to_csv("data/raw/customers.csv", index=False)
loans_source.to_csv("data/raw/loans_source.csv", index=False)
reporting.to_csv("data/raw/loans_reporting.csv", index=False)
payments.to_csv("data/raw/payments.csv", index=False)

pd.DataFrame(details, columns=["Loan_ID", "Planted_Issue"]).to_csv(
    "data/raw/answer_key_details.csv", index=False)

# ----------------------------------------------------------------------
# SECTION 7: Answer key (summary numbers)
# ----------------------------------------------------------------------
reporting_dedup = reporting.drop_duplicates()
source_ids = set(loans_source["Loan_ID"])
reporting_ids = set(reporting_dedup["Loan_ID"])

key = [
    ("Customers", len(customers)),
    ("Source loans", len(loans_source)),
    ("Source total exposure", round(loans_source["Exposure_Amount"].sum(), 2)),
    ("Source total outstanding balance", round(loans_source["Outstanding_Balance"].sum(), 2)),
    ("Source overdue loans", int((loans_source["Payment_Status"] == "Overdue").sum())),
    ("Source defaulted loans", int(loans_source["Default_Flag"].sum())),
    ("Source default rate (%)", round(loans_source["Default_Flag"].mean() * 100, 2)),
    ("Payment rows", len(payments)),
    ("Reporting rows (raw, incl. duplicates)", len(reporting)),
    ("Exact duplicate rows planted", 20),
    ("Reporting rows after removing duplicates", len(reporting_dedup)),
    ("Loans in source only (missing from reporting)", len(source_ids - reporting_ids)),
    ("Loans in reporting only", len(reporting_ids - source_ids)),
    ("Loans in both (matched on Loan_ID)", len(source_ids & reporting_ids)),
    ("Missing Credit_Rating in reporting (planted)", 25),
    ("Negative balances in reporting (planted)", 15),
    ("Product_Type inconsistent names (planted)", 30),
    ("Credit rating mismatches (planted)", 8),
    ("Balance breaks of 1.00 or more (15 material + 15 negative)", 30),
    ("Rounding differences under 1.00 (planted)", 5),
    ("Reporting total outstanding after removing duplicates", round(reporting_dedup["Outstanding_Balance"].sum(), 2)),
]
answer_key = pd.DataFrame(key, columns=["Item", "Value"])
answer_key.to_csv("data/raw/answer_key.csv", index=False)

print("DONE. Files saved in data/raw/\n")
for item, value in key:
    print(f"{item:<62} {value:>20,.2f}" if isinstance(value, float) else f"{item:<62} {value:>20,}")
print("\nPayment status mix (source):")
print(loans_source["Payment_Status"].value_counts())
