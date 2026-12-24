# Day 1 - Data Quality Summary

## Files loaded
All 10 CSV files loaded successfully with pandas. No duplicate rows in any file.

## Findings
- Date columns are stored as text (object) in files 01, 02, 03, 08, 09 and 10. To be converted to datetime on Day 2.
- File 04: 12 missing values in yoy_growth_pct. Expected, because year-on-year growth is not available for the first 12 months.
- File 07: max_drawdown_pct is negative by definition. Not an error.
- File 03: aum_lakh_crore and aum_crore carry the same information in different units.
- Column naming is inconsistent across files (risk_category vs risk_grade, transaction_date vs date).
- Files have different time coverage and frequency (05 starts in 2024-04, 06 is quarterly).

## AMFI code validation
- 40 unique 6-digit AMFI codes in fund_master.
- All 40 codes exist in nav_history (1,150 rows each, 2022-01-03 to 2026-05-29).
- All 40 codes exist in scheme_performance; all transaction codes exist in fund_master.
- 6 funds have no rows in portfolio_holdings (likely debt/liquid/gilt funds, which hold no stocks).
- Fund house names are consistent between fund_master and aum_by_fund_house.
- sub_category has both "Index" and "Index/ETF", to be standardised on Day 2.
- Portfolio weights sum to about 100% for all funds that have holdings.

## To fix on Day 2
Convert dates, standardise column names, align fund house names, handle any orphan fund codes.

## Live NAV (mfapi.in)
- API returns NAV newest-first; date is text (dd-mm-yyyy) and nav is text.
- All 6 requested scheme codes returned data (3,230 to 3,702 rows each), saved as data/raw/live_nav_<code>.csv.
- Code-to-fund mismatch: only 118632 (Nippon India Large Cap) refers to the same fund family as fund_master (API: Direct plan; master: Regular plan).
- The other 5 codes return different funds (125497 -> SBI Small Cap Direct, 119551 -> Aditya Birla Banking & PSU Debt, 120503 -> Axis ELSS, 119092 -> HDFC Money Market, 120841 -> Quant Mid Cap).
- Conclusion: fund_master/nav_history codes are practice-dataset codes, not reliable real AMFI codes. Analysis will use nav_history.csv. Raised with PM.

## NAV anchor check (code 125497)
- nav_history shows ~746-756 in Oct 2024; the project PDF states ~892.45 for HDFC Top 100 (125497).
- The live API returns ~214 for the same code (SBI Small Cap). All three disagree.
- Conclusion: nav_history is simulated; use it only for relative analysis, not as real prices.