from pathlib import Path
import sqlite3

con = sqlite3.connect("data/db/bluestock_mf.db")

SOURCE = {
    "dim_fund": "01_fund_master.csv",
    "dim_date": "Generated calendar table (2022-2026)",
    "fact_nav": "02_nav_history.csv (daily_return_pct computed)",
    "fact_transactions": "08_investor_transactions.csv",
    "fact_performance": "07_scheme_performance.csv",
    "fact_aum": "03_aum_by_fund_house.csv",
    "fact_portfolio": "09_portfolio_holdings.csv",
    "fact_sip_industry": "04_monthly_sip_inflows.csv",
    "fact_category_inflows": "05_category_inflows.csv",
    "fact_folio_count": "06_industry_folio_count.csv",
    "fact_benchmark": "10_benchmark_indices.csv",
}

DESC = {
    "amfi_code": "AMFI unique scheme code",
    "fund_house": "Asset management company (AMC) name",
    "scheme_name": "Full scheme name including plan and option",
    "category": "Fund category (Equity or Debt in dim_fund)",
    "sub_category": "Sub-category such as Large Cap, Small Cap, Liquid, Gilt",
    "plan": "Regular or Direct plan",
    "launch_date": "Scheme launch date (YYYY-MM-DD)",
    "benchmark": "Official benchmark index of the scheme",
    "expense_ratio_pct": "Annual expense ratio in percent",
    "exit_load_pct": "Exit load in percent (0 means none)",
    "min_sip_amount": "Minimum SIP amount in rupees",
    "min_lumpsum_amount": "Minimum lump sum amount in rupees",
    "fund_manager": "Primary fund manager",
    "risk_category": "SEBI risk level: Low, Moderate, Moderately High, High, Very High",
    "sebi_category_code": "Internal SEBI category code (for example EC01 = Large Cap)",
    "date": "Calendar date (YYYY-MM-DD)",
    "year": "Calendar year",
    "month": "Month (number in dim_date; YYYY-MM text in the monthly tables)",
    "month_name": "Short month name",
    "quarter": "Calendar quarter (1-4)",
    "day_of_week": "Short weekday name",
    "is_weekday": "1 for Monday-Friday, 0 for weekend",
    "nav": "Net asset value per unit in rupees",
    "daily_return_pct": "Day-over-day NAV change in percent (computed)",
    "tx_id": "Unique transaction id (generated during cleaning)",
    "investor_id": "Investor identifier",
    "transaction_date": "Date of the transaction",
    "transaction_type": "SIP, Lumpsum or Redemption",
    "amount_inr": "Transaction amount in rupees",
    "state": "Investor state",
    "city": "Investor city",
    "city_tier": "T30 (top 30 cities) or B30 (beyond top 30)",
    "age_group": "Investor age band",
    "gender": "Investor gender",
    "annual_income_lakh": "Annual income in lakh rupees",
    "payment_mode": "UPI, Net Banking, Mandate or Cheque",
    "kyc_status": "Verified or Pending",
    "return_1yr_pct": "1-year absolute return in percent",
    "return_3yr_pct": "3-year annualised return (CAGR) in percent",
    "return_5yr_pct": "5-year annualised return (CAGR) in percent",
    "benchmark_3yr_pct": "Benchmark 3-year return in percent",
    "alpha": "Return above the benchmark",
    "beta": "Sensitivity to the market (1.0 = same as market)",
    "sharpe_ratio": "Return per unit of total risk (higher is better)",
    "sortino_ratio": "Return per unit of downside risk",
    "std_dev_ann_pct": "Annualised standard deviation of returns in percent",
    "max_drawdown_pct": "Worst peak-to-trough fall in percent (negative)",
    "aum_crore": "Assets under management in rupees crore",
    "aum_lakh_crore": "Assets under management in rupees lakh crore",
    "num_schemes": "Number of schemes of the fund house",
    "morningstar_rating": "1-5 star rating (simulated, based on Sharpe)",
    "risk_grade": "Risk grade label of the scheme",
    "flag_negative_sharpe": "1 if Sharpe ratio is below zero (added in cleaning)",
    "flag_expense_out_of_range": "1 if expense ratio is outside 0.1-2.5 percent (added in cleaning)",
    "holding_id": "Auto-generated row id",
    "stock_symbol": "Exchange ticker of the stock",
    "stock_name": "Company name",
    "sector": "Sector of the stock",
    "weight_pct": "Weight of the stock in the portfolio in percent",
    "market_value_cr": "Market value of the holding in rupees crore",
    "current_price_inr": "Stock price in rupees",
    "portfolio_date": "Date of the portfolio snapshot",
    "sip_inflow_crore": "Total SIP inflow in rupees crore",
    "active_sip_accounts_crore": "Active SIP accounts in crore",
    "new_sip_accounts_lakh": "New SIP registrations in lakh",
    "sip_aum_lakh_crore": "SIP assets under management in rupees lakh crore",
    "yoy_growth_pct": "Year-on-year growth in percent (empty for the first 12 months)",
    "month_start": "First day of the month (YYYY-MM-DD)",
    "net_inflow_crore": "Net inflow of the category in rupees crore",
    "total_folios_crore": "Total folios in crore",
    "equity_folios_crore": "Equity folios in crore",
    "debt_folios_crore": "Debt folios in crore",
    "hybrid_folios_crore": "Hybrid folios in crore",
    "others_folios_crore": "Other folios in crore",
    "index_name": "Benchmark index name",
    "close_value": "Daily closing value of the index",
}
OVERRIDE = {
    "fact_category_inflows.category": "Fund category such as Large Cap, Mid Cap, Small Cap, ELSS",
    "fact_sip_industry.month": "Month (YYYY-MM)",
}

out = ["# Data Dictionary", "",
       "Database: `data/db/bluestock_mf.db` (SQLite). Generated by `make_data_dictionary.py`.", ""]

tables = [r[0] for r in con.execute(
    "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")]

for t in tables:
    n = con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
    out += [f"## {t}", f"- Source: {SOURCE.get(t, 'unknown')}", f"- Rows: {n:,}", "",
            "| Column | Type | Key | Description |", "|---|---|---|---|"]
    fks = {r[3] for r in con.execute(f"PRAGMA foreign_key_list({t})")}
    for cid, name, ctype, notnull, default, pk in con.execute(f"PRAGMA table_info({t})"):
        key = "PK" if pk else ("FK" if name in fks else "")
        desc = OVERRIDE.get(f"{t}.{name}", DESC.get(name, "TODO: describe"))
        out.append(f"| {name} | {ctype} | {key} | {desc} |")
    out.append("")

out += ["## Notes",
        "- NAV, transactions and performance data are simulated for education; do not treat them as real prices.",
        "- `Index` (UTI Nifty 50 Index Fund) and `Index/ETF` (Nippon Nifty 50 BeES) are kept as separate sub-categories.",
        "- Units: `_crore` = rupees crore, `_lakh_crore` = rupees lakh crore, `_pct` = percent."]

Path("data_dictionary.md").write_text("\n".join(out), encoding="utf-8")
print("Saved data_dictionary.md with", len(tables), "tables")
con.close()