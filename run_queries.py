from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", None)

engine = create_engine("sqlite:///data/db/bluestock_mf.db")
sql_text = Path("sql/queries.sql").read_text()

lines_out = []
for chunk in sql_text.split(";"):
    chunk = chunk.strip()
    if not chunk:
        continue
    title = chunk.splitlines()[0].lstrip("- ").strip()
    df = pd.read_sql(chunk, engine)
    block = f"{title}\nRows returned: {len(df)}\n{df.head(15).to_string(index=False)}\n"
    print("=" * 70)
    print(block)
    lines_out.append("=" * 70 + "\n" + block)

Path("sql/queries_results.txt").write_text("\n".join(lines_out), encoding="utf-8")
print("Saved sql/queries_results.txt")