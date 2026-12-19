import time
import requests
import pandas as pd

# 125497 is the task's first code; the other five are the "key schemes"
SCHEMES = {
    125497: "HDFC Top 100 Direct (as named in task)",
    119551: "SBI Bluechip",
    120503: "ICICI Bluechip",
    118632: "Nippon Large Cap",
    119092: "Axis Bluechip",
    120841: "Kotak Bluechip",
}

master = pd.read_csv("data/raw/01_Fund_master.csv")
master_names = dict(zip(master["amfi_code"], master["scheme_name"]))


def fetch_nav(code):
    """Fetch NAV history for one scheme code. Returns (meta, DataFrame)."""
    url = f"https://api.mfapi.in/mf/{code}"
    response = requests.get(url, timeout=30)
    response.raise_for_status()   # raises an error if status is not 200
    js = response.json()
    df = pd.DataFrame(js["data"])
    df["scheme_code"] = code
    df["scheme_name"] = js["meta"]["scheme_name"]
    return js["meta"], df


results = []

for code, expected in SCHEMES.items():
    print("=" * 70)
    print("Code:", code, "| Expected:", expected)
    try:
        meta, df = fetch_nav(code)
        api_name = meta["scheme_name"]
        print("API says :", api_name)
        print("Master   :", master_names.get(code, "NOT IN FUND MASTER"))
        print("Rows:", len(df), "| Latest:", df.iloc[0]["date"], df.iloc[0]["nav"])

        df.to_csv(f"data/raw/live_nav_{code}.csv", index=False)
        print("Saved: data/raw/live_nav_%d.csv" % code)
        results.append({"code": code, "api_name": api_name,
                        "master_name": master_names.get(code), "rows": len(df),
                        "status": "OK"})
    except Exception as e:
        print("FAILED:", e)
        results.append({"code": code, "api_name": None,
                        "master_name": master_names.get(code), "rows": None,
                        "status": "FAILED: " + str(e)})
    time.sleep(1)   # be polite to the free API

print()
print("=" * 70)
print("SUMMARY")
pd.set_option("display.width", 220)
pd.set_option("display.max_colwidth", 50)
print(pd.DataFrame(results).to_string(index=False))