
A small project to help determine what moves NZD and what are the best times or methods for conversion to maximise value.
# NZD FX Lab: what moves the Kiwi dollar, and when should you convert it?

For purposes of converting NZD to AUD and SGD for purposes of oversies long term studies.

This project asks two questions:
1. What drives NZD/AUD and NZD/SGD?
2. Is there a "best time" to convert?

![NZD chart](figures/fx_and_rate_gap.png)

## Data
| Source | What it gives | File |
|---|---|---|
| RBNZ table B1 | Daily NZD exchange rates, 2005 to now | `data/raw/b1_*.xlsx` |
| RBNZ OCR announcements | Every NZ cash rate decision since 2004 | `data/raw/ocr_decisions.csv` |
| RBA cash rate target | Every Australian cash rate decision since 2003 | `data/raw/rba_decisions.csv` |

| FAO Food Price Index | Monthly world dairy price index | `data/raw/fao_food_prices.csv` |
| World Bank Pink Sheet | Monthly iron ore price (US$ per tonne) | `data/raw/wb_commodities_monthly.xlsx` |

## How to run
```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python src/load_fx.py
python src/load_rates.py
python src/build_monthly.py
```
Then open `notebooks/01_explore.ipynb` (charts) and `notebooks/02_drivers.ipynb` (regression).

python src/build_monthly.py

## Early findings
From the chart we can see three main moves:
1. 2008, the global financial crisis. NZD/SGD crashes from about 1.2o to about 0.77. This shows the in a crisis, investors dump the riskier currencies such as NZD and buys safer ones such as the SGD. The RBNZ also cut rates harder than the RBA, so the gap turned negative.
2. March 2011, the low point. This is likely caused by the Christchurch earthquakes, which was followed with a emergency rate cut, with Australia's rates much higher during its mining boom.
3. April 2015, near parity. NZ rates were well above Australias and the iron ore price had collapsed. This hurt the AUD significantly becuase Australian exports depend so much on it. 

Something else to note is the NZD to SGD is at the lowest its been in 21 years at 0.70. This means its currently the worst time to convert the currency.

## What moves NZD/AUD?
I regressed the monthly % change in NZD/AUD on monthly changes in the NZ–Australia rate gap, dairy prices and iron ore prices (262 months, 2005–2026, robust Newey-West standard errors). I used changes rather than levels to avoid a spurious regression.

| Driver | Effect on NZD/AUD | p-value |
|---|---|---|
| Iron ore +10% | about -0.44% | < 0.001 |
| Dairy +10% | about +0.55% | 0.046 |
| Rate gap +0.25 pts | about +0.4% | 0.056 |

- **Iron ore is the strongest driver.** When Australia's main export gets more expensive, AUD strengthens and NZD/AUD falls.
- **Dairy works the other way.** Higher prices for NZ's main export push NZD up.
- **The rate gap points the right way but is borderline month to month**, likely because markets price in rate changes before they happen.
- Together these explain about 8% of monthly moves. The rest comes from global market mood, the US dollar and news.
- **Stable over time:** all three effects have the same direction and similar sizes before and after 2015.

## Next steps
- Check whether the same drivers explain NZD/SGD
- Backtest conversion strategies: all at once, monthly, wait until above the 3-month average, target rate
- Monte Carlo simulation of future NZD/AUD paths to show the range and risk of waiting vs converting now
- Streamlit app to explore it all



