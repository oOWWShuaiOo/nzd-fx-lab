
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

## How to run
```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python src/load_fx.py
python src/load_rates.py
```
Then open `notebooks/01_explore.ipynb`.

## Early findings
From the chart we can see three main moves:
1. 2008, the global financial crisis. NZD/SGD crashes from about 1.2o to about 0.77. This shows the in a crisis, investors dump the riskier currencies such as NZD and buys safer ones such as the SGD. The RBNZ also cut rates harder than the RBA, so the gap turned negative.
2. March 2011, the low point. This is likely caused by the Christchurch earthquakes, which was followed with a emergency rate cut, with Australia's rates much higher during its mining boom.
3. April 2015, near parity. NZ rates were well above Australias and the iron ore price had collapsed. This hurt the AUD significantly becuase Australian exports depend so much on it. 

Something else to note is the NZD to SGD is at the lowest its been in 21 years at 0.70. This means its currently the worst time to convert the currency.


## Next steps
- Regress NZD/AUD on the rate gap, dairy prices and iron ore prices
- Backtest conversion strategies (all at once, monthly, wait for a better rate)

