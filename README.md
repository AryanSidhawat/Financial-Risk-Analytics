# Integrated Financial Risk Analytics, Monitoring & Reporting System

An educational project that simulates a simplified risk reporting and
monitoring workflow, using synthetic data, Python (Pandas, NumPy,
Matplotlib) and Power BI.

> All data is synthetic. This is a learning project. It does not
> replicate any bank's internal systems or risk models, and it is not
> regulatory compliance.

## What it covers
- Data validation and reconciliation (source vs reporting)
- Credit risk: exposure, default rate, ECL = PD x LGD x EAD
- Market risk: returns, volatility, historical VaR, drawdown
- Liquidity risk: daily position, maturity ladder, simplified LCR
- Controls: limit monitoring, issue log, SOP-001
- Power BI dashboard (4 pages)

## Dashboard
![Executive](documentation/images/page1_executive.png)
![Executive](documentation/images/page2_credit.png)
![Executive](documentation/images/page3_market_liquidity.png)

## Key results
- Total exposure 5.84bn, outstanding 3.30bn, default rate 5.25%
- 3 limit breaches, 4 warnings, 16 issues logged (11 open, 2 resolved)

## Project structure
Financial-Risk-Analytics/
│
├── config/
│
├── data/
│   ├── processed/
│   └── raw/
│
├── documentation/
│
├── notebooks/
│
├── powerbi/
│
├── reports/
│
├── scripts/
│
├── sql/
│   └── risk_analysis_queries.sql
│
├── .gitignore
├── README.md
└── requirements.txt

## How to run
1. Install Python 3.x
2. `pip install -r requirements.txt`
3. Open the notebooks in `notebooks/` in order, 02 to 07

## Assumptions and limitations
- Synthetic data; simplified ECL, VaR and LCR
- Not an accounting, regulatory or institutional model
- [add your own, from your assumptions.csv]
