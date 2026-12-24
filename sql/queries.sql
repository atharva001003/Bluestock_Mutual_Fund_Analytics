-- Q1: Top 5 funds by AUM (crore)
SELECT f.scheme_name, f.fund_house, p.aum_crore
FROM fact_performance p
JOIN dim_fund f ON f.amfi_code = p.amfi_code
ORDER BY p.aum_crore DESC
LIMIT 5;

-- Q2: Average NAV per month for SBI Bluechip Regular (119551)
SELECT substr(date, 1, 7) AS month, ROUND(AVG(nav), 2) AS avg_nav
FROM fact_nav
WHERE amfi_code = 119551
GROUP BY substr(date, 1, 7)
ORDER BY month;

-- Q3: SIP inflow year-on-year growth (compares each month with the same month a year earlier)
SELECT a.month,
       a.sip_inflow_crore AS inflow_now,
       b.sip_inflow_crore AS inflow_year_ago,
       ROUND((a.sip_inflow_crore - b.sip_inflow_crore) * 100.0 / b.sip_inflow_crore, 2) AS yoy_growth_pct
FROM fact_sip_industry a
JOIN fact_sip_industry b ON b.month_start = date(a.month_start, '-12 months')
ORDER BY a.month;

-- Q4: Transactions by state (count and total amount)
SELECT state,
       COUNT(*) AS transactions,
       SUM(amount_inr) AS total_amount_inr
FROM fact_transactions
GROUP BY state
ORDER BY total_amount_inr DESC;

-- Q5: Funds with expense ratio below 1 percent
SELECT amfi_code, scheme_name, plan, expense_ratio_pct
FROM dim_fund
WHERE expense_ratio_pct < 1
ORDER BY expense_ratio_pct;

-- Q6: Average 3-year return and Sharpe ratio by sub-category
SELECT f.sub_category,
       COUNT(*) AS funds,
       ROUND(AVG(p.return_3yr_pct), 2) AS avg_return_3yr_pct,
       ROUND(AVG(p.sharpe_ratio), 2) AS avg_sharpe
FROM fact_performance p
JOIN dim_fund f ON f.amfi_code = p.amfi_code
GROUP BY f.sub_category
ORDER BY avg_return_3yr_pct DESC;

-- Q7: Top 5 funds by Sharpe ratio
SELECT f.scheme_name, f.risk_category, p.sharpe_ratio, p.return_3yr_pct
FROM fact_performance p
JOIN dim_fund f ON f.amfi_code = p.amfi_code
ORDER BY p.sharpe_ratio DESC
LIMIT 5;

-- Q8: Monthly transaction volume by type
SELECT substr(transaction_date, 1, 7) AS month,
       transaction_type,
       COUNT(*) AS transactions,
       SUM(amount_inr) AS total_amount_inr
FROM fact_transactions
GROUP BY substr(transaction_date, 1, 7), transaction_type
ORDER BY month, transaction_type;

-- Q9: T30 vs B30 cities, share of total transaction amount
SELECT city_tier,
       COUNT(*) AS transactions,
       SUM(amount_inr) AS total_amount_inr,
       ROUND(100.0 * SUM(amount_inr) / (SELECT SUM(amount_inr) FROM fact_transactions), 2) AS share_pct
FROM fact_transactions
GROUP BY city_tier;

-- Q10: Fund house AUM in the latest quarter available
SELECT fund_house, aum_crore, num_schemes, date
FROM fact_aum
WHERE date = (SELECT MAX(date) FROM fact_aum)
ORDER BY aum_crore DESC;