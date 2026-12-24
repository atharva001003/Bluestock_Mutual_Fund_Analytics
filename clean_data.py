from pathlib import Path
import pandas as pd

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", None)

RAW = Path("data/raw")
OUT = Path("data/processed")
OUT.mkdir(parents=True, exist_ok=True)

report = []


def load(name):
    """Read a raw CSV and strip stray spaces from text columns."""
    df = pd.read_csv(RAW / name)
    for c in df.columns:
        if pd.api.types.is_string_dtype(df[c]):
            df[c] = df[c].str.strip()
    return df


def save(df, name, rows_in):
    df.to_csv(OUT / name, index=False)
    report.append({"output_file": name, "rows_in": rows_in, "rows_out": len(df)})
    print("Saved", name, df.shape)


def clean_daily_series(df, key_cols, value_col, label):
    """Dates -> datetime, remove duplicates, sort, fill weekday gaps, validate > 0."""
    rows_in = len(df)
    df["date"] = pd.to_datetime(df["date"])
    df = df.drop_duplicates(subset=key_cols + ["date"])
    bad = (df[value_col] <= 0).sum()
    print(label, "| values <= 0:", bad, "| missing:", df[value_col].isnull().sum())
    df = df[df[value_col] > 0]

    key = key_cols[0]
    all_days = pd.bdate_range(df["date"].min(), df["date"].max())
    wide = df.pivot(index="date", columns=key, values=value_col)
    print(label, "| weekdays in range:", len(all_days), "| dates in data:", len(wide))
    wide = wide.reindex(all_days).ffill()
    out = wide.reset_index(names="date").melt(
        id_vars="date", var_name=key, value_name=value_col
    )
    out = out.dropna().sort_values([key, "date"]).reset_index(drop=True)
    return out, rows_in


# ---------- TASK 1: NAV history ----------
nav = load("02_nav_history.csv")
nav_clean, n = clean_daily_series(nav, ["amfi_code"], "nav", "NAV")
save(nav_clean, "clean_nav.csv", n)
print(nav_clean[nav_clean["amfi_code"] == 125497].head(2))   # compare with the PDF's Rs. 892 claim

# ---------- Benchmark indices (same logic) ----------
bm = load("10_benchmark_indices.csv")
bm_clean, n = clean_daily_series(bm, ["index_name"], "close_value", "Benchmarks")
save(bm_clean, "clean_benchmarks.csv", n)

# ---------- TASK 2: Investor transactions ----------
tx = load("08_investor_transaction.csv")
n = len(tx)
print("\nTransaction types before:", sorted(tx["transaction_type"].unique()))
type_map = {"sip": "SIP", "lumpsum": "Lumpsum", "lump sum": "Lumpsum", "redemption": "Redemption"}
tx["transaction_type"] = tx["transaction_type"].str.lower().map(type_map)
print("Unmapped types (will be dropped):", tx["transaction_type"].isnull().sum())
tx = tx.dropna(subset=["transaction_type"])
print("Transaction types after:", sorted(tx["transaction_type"].unique()))

tx["transaction_date"] = pd.to_datetime(tx["transaction_date"], errors="coerce")
print("Unparseable dates:", tx["transaction_date"].isnull().sum())
tx = tx.dropna(subset=["transaction_date"])

print("Amounts <= 0:", (tx["amount_inr"] <= 0).sum())
tx = tx[tx["amount_inr"] > 0]

print("KYC values:", tx["kyc_status"].value_counts().to_dict())
tx = tx.drop_duplicates()
tx = tx.sort_values(["transaction_date", "investor_id"]).reset_index(drop=True)
tx.insert(0, "tx_id", range(1, len(tx) + 1))      # primary key for the database
save(tx, "clean_transactions.csv", n)

# ---------- TASK 3: Scheme performance ----------
perf = load("07_scheme_performance.csv")
n = len(perf)
text_cols = ["scheme_name", "fund_house", "category", "plan", "risk_grade"]
for c in perf.columns:
    if c not in text_cols:
        perf[c] = pd.to_numeric(perf[c], errors="coerce")
print("\nNon-numeric values turned into NaN:", int(perf.isnull().sum().sum()))
perf["flag_negative_sharpe"] = perf["sharpe_ratio"] < 0
perf["flag_expense_out_of_range"] = ~perf["expense_ratio_pct"].between(0.1, 2.5)
print("Negative Sharpe:", int(perf["flag_negative_sharpe"].sum()),
      "| Expense ratio outside 0.1-2.5:", int(perf["flag_expense_out_of_range"].sum()))
print(perf[perf["flag_negative_sharpe"] | perf["flag_expense_out_of_range"]]
      [["amfi_code", "scheme_name", "sharpe_ratio", "expense_ratio_pct"]])
save(perf, "clean_performance.csv", n)

# ---------- Fund master ----------
fm = load("01_Fund_master.csv")
n = len(fm)
fm["launch_date"] = pd.to_datetime(fm["launch_date"])
print("\nIndex vs Index/ETF funds:")
print(fm[fm["sub_category"].isin(["Index", "Index/ETF"])][["amfi_code", "scheme_name", "sub_category"]])
save(fm, "clean_fund_master.csv", n)

# ---------- Remaining files ----------
aum = load("03_aum_by_fund_house.csv")
n = len(aum)
aum["date"] = pd.to_datetime(aum["date"])
save(aum.drop_duplicates().sort_values(["fund_house", "date"]), "clean_aum.csv", n)

sip = load("04_monthly_sip_inflows.csv")
n = len(sip)
sip["month_start"] = pd.to_datetime(sip["month"] + "-01")
save(sip.drop_duplicates().sort_values("month_start"), "clean_sip_inflows.csv", n)

cat = load("05_category_inflows.csv")
n = len(cat)
cat["month_start"] = pd.to_datetime(cat["month"] + "-01")
save(cat.drop_duplicates(), "clean_category_inflows.csv", n)

folio = load("06_industry_folio_count.csv")
n = len(folio)
folio["month_start"] = pd.to_datetime(folio["month"] + "-01")
save(folio.drop_duplicates(), "clean_folio_count.csv", n)

hold = load("09_portfolio_holdings.csv")
n = len(hold)
hold["portfolio_date"] = pd.to_datetime(hold["portfolio_date"])
save(hold.drop_duplicates(), "clean_holdings.csv", n)

print("\n" + "=" * 60)
print("CLEANING REPORT")
print(pd.DataFrame(report).to_string(index=False))