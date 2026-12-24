from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine, event

PROC = Path("data/processed")
DB_PATH = Path("data/db/bluestock_mf.db")
DB_PATH.parent.mkdir(parents=True, exist_ok=True)
if DB_PATH.exists():
    DB_PATH.unlink()          # start fresh so the script can be re-run safely

engine = create_engine(f"sqlite:///{DB_PATH.as_posix()}")


@event.listens_for(engine, "connect")
def enable_foreign_keys(dbapi_con, record):
    dbapi_con.execute("PRAGMA foreign_keys=ON")   # SQLite ignores FKs unless this is on


# 1. Create the empty tables from schema.sql
raw_con = engine.raw_connection()
raw_con.executescript(Path("sql/schema.sql").read_text())
raw_con.commit()
raw_con.close()

checks = []


def as_text_date(s):
    return pd.to_datetime(s).dt.strftime("%Y-%m-%d")


def load_table(table, df):
    """Append a DataFrame to a table, then verify the row count."""
    df.to_sql(table, engine, if_exists="append", index=False, chunksize=5000)
    n_db = pd.read_sql(f"SELECT COUNT(*) AS n FROM {table}", engine)["n"][0]
    status = "OK" if n_db == len(df) else "MISMATCH"
    checks.append({"table": table, "rows_in_csv": len(df), "rows_in_db": n_db, "status": status})


# 2. Dimensions first (facts point to them)
fm = pd.read_csv(PROC / "clean_fund_master.csv")
fm["launch_date"] = as_text_date(fm["launch_date"])
load_table("dim_fund", fm)

days = pd.date_range("2022-01-01", "2026-12-31")
dim_date = pd.DataFrame({
    "date": days.strftime("%Y-%m-%d"),
    "year": days.year,
    "month": days.month,
    "month_name": days.strftime("%b"),
    "quarter": days.quarter,
    "day_of_week": days.strftime("%a"),
    "is_weekday": (days.dayofweek < 5).astype(int),
})
load_table("dim_date", dim_date)

# 3. Facts
nav = pd.read_csv(PROC / "clean_nav.csv", parse_dates=["date"])
nav = nav.sort_values(["amfi_code", "date"])
nav["daily_return_pct"] = nav.groupby("amfi_code")["nav"].pct_change() * 100
nav["date"] = nav["date"].dt.strftime("%Y-%m-%d")
load_table("fact_nav", nav)

tx = pd.read_csv(PROC / "clean_transactions.csv")
tx["transaction_date"] = as_text_date(tx["transaction_date"])
load_table("fact_transactions", tx)

perf = pd.read_csv(PROC / "clean_performance.csv")
perf = perf.drop(columns=["scheme_name", "fund_house", "category", "plan"])  # already in dim_fund
perf["flag_negative_sharpe"] = perf["flag_negative_sharpe"].astype(int)
perf["flag_expense_out_of_range"] = perf["flag_expense_out_of_range"].astype(int)
load_table("fact_performance", perf)

aum = pd.read_csv(PROC / "clean_aum.csv")
aum["date"] = as_text_date(aum["date"])
load_table("fact_aum", aum)

hold = pd.read_csv(PROC / "clean_holdings.csv")
hold["portfolio_date"] = as_text_date(hold["portfolio_date"])
load_table("fact_portfolio", hold)

for table, file in [("fact_sip_industry", "clean_sip_inflows.csv"),
                    ("fact_category_inflows", "clean_category_inflows.csv"),
                    ("fact_folio_count", "clean_folio_count.csv")]:
    d = pd.read_csv(PROC / file)
    d["month_start"] = as_text_date(d["month_start"])
    load_table(table, d)

bm = pd.read_csv(PROC / "clean_benchmarks.csv")
bm["date"] = as_text_date(bm["date"])
load_table("fact_benchmark", bm)

# 4. Report
print(pd.DataFrame(checks).to_string(index=False))
print("\nForeign key violations:", len(pd.read_sql("PRAGMA foreign_key_check", engine)))

print("\nNAV of code 125497 in Oct 2024 (the PDF says about 892):")
print(pd.read_sql(
    "SELECT date, nav FROM fact_nav WHERE amfi_code = 125497 AND date BETWEEN '2024-10-01' AND '2024-10-04'",
    engine))