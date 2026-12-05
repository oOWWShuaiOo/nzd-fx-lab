import pandas as pd
import pandas as pd

def load_b1(path):
    # Excel row 4 ("Unit") has names like NZD/AUD, so use it as the header
    df = pd.read_excel(path, header=3)
    df = df.iloc[1:]                         # drop the "Series Id" row
    df = df.rename(columns={"Unit": "date"})
    df = df[["date", "NZD/AUD", "NZD/SGD", "NZD/USD", "NZD/CNY"]]
    df["date"] = pd.to_datetime(df["date"], dayfirst=True)
    for col in ["NZD/AUD", "NZD/SGD", "NZD/USD", "NZD/CNY"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    return df

files = ["data/raw/b1_hist.xlsx", "data/raw/b1_current.xlsx"]  # match the names from ls
fx = pd.concat([load_b1(f) for f in files])
fx = fx.drop_duplicates(subset="date").sort_values("date").reset_index(drop=True)
fx = fx[fx["date"] >= "2005-01-01"]

print(fx.head())
print("Date range:", fx["date"].min(), "to", fx["date"].max())
print("Rows:", len(fx))
print("Missing values:\n", fx.isna().sum())
print("NZD/AUD min/max:", fx["NZD/AUD"].min(), fx["NZD/AUD"].max())

fx.to_csv("data/processed/fx_daily.csv", index=False)