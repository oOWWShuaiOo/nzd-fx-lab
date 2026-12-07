import pandas as pd

# 1. Daily FX + interest rates -> monthly averages
daily = pd.read_csv("data/processed/master.csv", parse_dates=["date"])
monthly = daily.set_index("date").resample("MS").mean().reset_index()
monthly = monthly.rename(columns={"date": "month"})

# 2. Dairy prices (FAO)
fao = pd.read_csv("data/raw/fao_food_prices.csv", skiprows=2)
fao["month"] = pd.to_datetime(fao["Date"], format="%Y-%m", errors="coerce")
fao = fao.dropna(subset=["month"])
fao = fao[["month", "Dairy"]].rename(columns={"Dairy": "dairy"})
fao["dairy"] = pd.to_numeric(fao["dairy"], errors="coerce")

# 3. Iron ore prices (World Bank)
xl = pd.ExcelFile("data/raw/wb_commodities_monthly.xlsx")
sheet = [s for s in xl.sheet_names if "Monthly" in s][0]
wb = pd.read_excel(xl, sheet_name=sheet, header=4)
iron_col = [c for c in wb.columns if "iron ore" in str(c).lower()][0]
wb = wb.rename(columns={wb.columns[0]: "month_code", iron_col: "iron_ore"})
wb = wb[["month_code", "iron_ore"]].dropna()
wb = wb[wb["month_code"].astype(str).str.contains("M")]
wb["month"] = pd.to_datetime(wb["month_code"].astype(str).str.replace("M", "-"), format="%Y-%m")
wb["iron_ore"] = pd.to_numeric(wb["iron_ore"], errors="coerce")
wb = wb[["month", "iron_ore"]]

# 4. Join everything on month
df = monthly.merge(fao, on="month").merge(wb, on="month")

print("Sheet used:", sheet, "| iron ore column:", iron_col)
print(df[["month", "NZD/AUD", "rate_gap", "dairy", "iron_ore"]].head())
print("Months:", len(df), "from", df["month"].min().date(), "to", df["month"].max().date())
print("Missing values:\n", df.isna().sum())

df.to_csv("data/processed/monthly.csv", index=False)



