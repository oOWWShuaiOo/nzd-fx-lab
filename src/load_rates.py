import pandas as pd

def load_decisions(path, rate_name, dayfirst):
    df = pd.read_csv(path)
    df = df.iloc[:, :2]                      # keep the first two columns: date and rate
    df.columns = ["date", rate_name]         # give them simple names
    df = df.dropna()                         # drop any blank rows
    df["date"] = pd.to_datetime(df["date"], dayfirst=dayfirst)
    df[rate_name] = pd.to_numeric(df[rate_name].astype(str).str.replace("%", ""), errors="coerce")
    return df.sort_values("date")            # oldest decision first

ocr = load_decisions("data/raw/ocr_decisions.csv", "ocr", dayfirst=True)         # dates like "28 October 2026"
rba = load_decisions("data/raw/rba_decisions.csv", "cash_rate", dayfirst=False)  # dates like 2026-11-04

fx = pd.read_csv("data/processed/fx_daily.csv", parse_dates=["date"])

# For each FX day, find the most recent decision on or before that day
master = pd.merge_asof(fx, ocr, on="date")
master = pd.merge_asof(master, rba, on="date")
master["rate_gap"] = master["ocr"] - master["cash_rate"]

# Sanity checks
print("OCR decisions:", len(ocr), "from", ocr["date"].min().date(), "to", ocr["date"].max().date())
print("RBA decisions:", len(rba), "from", rba["date"].min().date(), "to", rba["date"].max().date())
print("Missing rates:\n", master[["ocr", "cash_rate"]].isna().sum())
print(master[master["date"] == "2011-03-07"])
print(master.tail(3))

master.to_csv("data/processed/master.csv", index=False)