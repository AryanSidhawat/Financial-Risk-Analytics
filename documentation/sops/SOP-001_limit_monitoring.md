# SOP-001: Daily Limit Monitoring and Exception Handling
(Educational example. Synthetic data. Not an official procedure.)

## Purpose
Make sure risk limits are checked every day, breaches are recorded, and each one is followed up until it is resolved.

## Inputs
- config/risk_limits.csv (limit, warning level, owner)
- Latest credit, market and liquidity results
- Data-quality and reconciliation reports

## Steps
1. Run the data checks (duplicates, missing values, invalid values) and the source-to-reporting reconciliation.
2. Record every data-quality failure and reconciliation break as an issue.
3. Calculate the actual value for each limit.
4. Compare each actual value with its limit and warning level. Mark it OK, Warning or Breach.
5. Set severity: Breach more than 10% over the limit = High; other breaches = Medium; Warnings = Low.
6. Add each exception to the issue log with an owner, a target date and a suspected root cause.
7. Escalate High severity items to the owner and their manager on the day they are found.
8. Update the issue status (Open, In Progress, Resolved) and record the resolution date.
9. Produce the exception report and control summary for the daily pack.

## Quality assurance
- A second person re-calculates at least two limit values independently and compares.
- Check that totals agree with the previous report and explain any large movement.

## Evidence (audit trail)
Keep the limit file, the exception report, the issue log and the reconciliation outputs for each reporting date.
