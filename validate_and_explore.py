import pandas as pd

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)

master = pd.read_csv("data/raw/01_Fund_master.csv")
nav = pd.read_csv("data/raw/02_nav_history.csv")
aum = pd.read_csv("data/raw/03_aum_by_fund_house.csv")
perf = pd.read_csv("data/raw/07_scheme_performance.csv")
txn = pd.read_csv("data/raw/08_investor_transaction.csv")
hold = pd.read_csv("data/raw/09_portfolio_holdings.csv")

# ---------- PART 1: explore fund master ----------
print("=" * 70)
print("PART 1: EXPLORE FUND MASTER")
for col in ["fund_house", "category", "sub_category", "plan", "risk_category"]:
    print()
    print(col, "->", master[col].nunique(), "unique values")
    print(sorted(master[col].unique()))

print()
print("Unique AMFI codes:", master["amfi_code"].nunique(), "out of", len(master), "rows")
print("Code lengths:", sorted(master["amfi_code"].astype(str).str.len().unique()))

# ---------- PART 2: validate AMFI codes ----------
print()
print("=" * 70)
print("PART 2: VALIDATE AMFI CODES")
master_codes = set(master["amfi_code"])

def check(name, df):
    codes = set(df["amfi_code"])
    missing_in_file = sorted(master_codes - codes)
    not_in_master = sorted(codes - master_codes)
    print()
    print(name)
    print("  Master codes missing from this file:", len(missing_in_file), missing_in_file[:10])
    print("  Codes here that are not in master:", len(not_in_master), not_in_master[:10])

check("02_nav_history", nav)
check("07_scheme_performance", perf)
check("08_investor_transaction", txn)
check("09_portfolio_holdings", hold)

# ---------- PART 3: extra checks ----------
print()
print("=" * 70)
print("PART 3: EXTRA CHECKS")

print()
print("NAV rows per fund:")
print(nav.groupby("amfi_code").size().describe())
print("NAV date range:", nav["date"].min(), "to", nav["date"].max())
print("NAV minimum value:", nav["nav"].min())

print()
print("Fund houses in master:", sorted(master["fund_house"].unique()))
print("Fund houses in AUM file:", sorted(aum["fund_house"].unique()))
print("In AUM but not in master:", sorted(set(aum["fund_house"]) - set(master["fund_house"])))

print()
print("Holdings weight sum per fund (should be near 100):")
print(hold.groupby("amfi_code")["weight_pct"].sum().describe())