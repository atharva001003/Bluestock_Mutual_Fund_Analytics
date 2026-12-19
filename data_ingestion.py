import glob
import os
import pandas as pd

# Show all columns when printing tables
pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)

RAW_FOLDER = "data/raw"

# Step 1: find all CSV files in the raw folder
files = sorted(glob.glob(os.path.join(RAW_FOLDER, "[0-9][0-9]_*.csv")))
print("Files found:", len(files))

if len(files) == 0:
    print("No CSV files found. Put your files in data/raw and check they end in .csv")
    raise SystemExit

summary = []  # one row per file, printed at the end

# Step 2: read and inspect each file
for path in files:
    name = os.path.basename(path)
    print("=" * 70)
    print("FILE:", name)

    try:
        df = pd.read_csv(path)
    except UnicodeDecodeError:
        # some files are saved with a different text encoding
        df = pd.read_csv(path, encoding="latin-1")
    except Exception as e:
        print("Could not read this file:", e)
        summary.append({"file": name, "rows": None, "columns": None,
                        "missing": None, "duplicates": None, "note": "READ ERROR"})
        continue

    missing = int(df.isnull().sum().sum())
    duplicates = int(df.duplicated().sum())

    print("Shape:", df.shape)
    print()
    print("Data types:")
    print(df.dtypes)
    print()
    print("First 5 rows:")
    print(df.head())
    print()
    print("Missing values per column:")
    print(df.isnull().sum()[df.isnull().sum() > 0])
    print("Total missing:", missing)
    print("Duplicate rows:", duplicates)

    # Simple anomaly hints
    notes = []
    text_date_cols = [c for c in df.columns
                      if "date" in c.lower() and df[c].dtype != "datetime64[ns]"]
    if text_date_cols:
        notes.append("date stored as text: " + ", ".join(text_date_cols))
    for c in df.select_dtypes(include="number").columns:
        if (df[c] < 0).any():
            notes.append("negative values in " + c)
    if missing > 0:
        notes.append("has missing values")
    if duplicates > 0:
        notes.append("has duplicate rows")

    if notes:
        print("Anomalies to note:", "; ".join(notes))

    summary.append({"file": name, "rows": df.shape[0], "columns": df.shape[1],
                    "missing": missing, "duplicates": duplicates,
                    "note": "; ".join(notes)})

# Step 3: summary table of all files
print()
print("=" * 70)
print("SUMMARY OF ALL FILES")
print(pd.DataFrame(summary).to_string(index=False))