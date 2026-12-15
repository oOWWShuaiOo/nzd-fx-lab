# NZD FX Lab: what moves the Kiwi dollar, and when should you convert it?

**Try the app:** https://nzd-fx-lab.streamlit.app/

**Read the write-up:** [2-page PDF](docs/nzd-fx-lab-writeup.pdf)

A small project to work out what moves the NZD, and the best time and way to convert it to get the most value.

I'm studying overseas long term, so I regularly convert NZD to AUD, and I've also converted NZD to SGD. This project asks two questions:
1. What drives NZD/AUD and NZD/SGD?
2. Is there a "best time" to convert?

**Main findings**
- Iron ore (Australia's biggest export) is the strongest driver of NZD/AUD: when it rises, NZD/AUD falls. Dairy (NZ's biggest export) pushes NZD up.
- No timing trick reliably gets you a better rate: not the day of the week, the month, or waiting for a target rate.
- How you convert changes the risk, not the average. Converting monthly roughly halves the range of outcomes compared with waiting a year.
- Where you convert matters more than when. Bank fees cost about A$2,200 to A$2,400 a year on NZ$100,000, compared with about A$450 with a money app. That's bigger than the gap between any two strategies.

![NZD chart](figures/fx_and_rate_gap.png)

## Data
| Source | What it gives | File |
|---|---|---|
| RBNZ table B1 | Daily NZD exchange rates, 2005 to now | `data/raw/b1_*.xlsx` |
| RBNZ OCR announcements | Every NZ cash rate decision since 2004 | `data/raw/ocr_decisions.csv` |
| RBA cash rate target | Every Australian cash rate decision since 2003 | `data/raw/rba_decisions.csv` |
| FAO Food Price Index | Monthly world dairy price index | `data/raw/fao_food_prices.csv` |
| World Bank Pink Sheet | Monthly iron ore price (US$ per tonne) | `data/raw/wb_commodities_monthly.xlsx` |
| RBA table F1 | Daily cash rate target since 2011, used to check my RBA table | `data/raw/rba_f1_daily.xlsx` |

## How to run
```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python src/load_fx.py
python src/load_rates.py
python src/build_monthly.py
```
Then open the notebooks in order: `00_data_checks` (checks my RBA table), `01_explore` (charts), `02_drivers` (regressions), `03_backtest` (conversion strategies), `04_timing` (day, month and rate decisions), `05_monte_carlo` (simulation), `06_costs` (fees, interest and other targets).

To run the app on your own computer: `streamlit run app.py`

## Early findings
From the chart we can see three main moves:
1. **2008, the global financial crisis.** NZD/SGD crashed from about 1.20 to about 0.77. In a crisis, investors dump riskier currencies such as the NZD and buy safer ones such as the SGD. The RBNZ also cut rates harder than the RBA, so the rate gap turned negative.
2. **March 2011, the low point.** NZD/AUD hit its lowest level (0.7266), most likely because of the Christchurch earthquakes, which were followed by an emergency rate cut, while Australia's rates were much higher during its mining boom.
3. **April 2015, near parity.** NZD/AUD reached 0.994. NZ rates were well above Australia's, and the iron ore price had collapsed. This hurt the AUD a lot, because Australia's exports depend so much on iron ore.

Something else to note: NZD/SGD is now at its lowest level since 2005, at about 0.70. So converting NZD to SGD gets you less now than at any point in the last 20 years. But as Part 2 below shows, that doesn't mean waiting will reliably get you a better rate.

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

**NZD/SGD comparison:** iron ore has no real effect on NZD/SGD (p = 0.32), which supports the idea that it only moves NZD/AUD through AUD. Dairy's effect is about 3 times stronger against SGD (a 10% rise goes with NZD/SGD about 1.7% higher), because SGD isn't a commodity currency.

## When should you convert?
Scenario: you have NZ$100,000 to convert to AUD within the next 12 months.

**Backtest (248 rolling 12-month periods, 2005–2026)**

| Strategy | Average AUD | Worst | Best | Beats all at once |
|---|---|---|---|---|
| All at once | 88,612 | 73,540 | 98,130 | – |
| Monthly | 88,428 | 76,585 | 94,995 | 46% |
| Above 3-month average | 88,414 | 76,666 | 95,130 | 48% |
| Target +2% | 89,205 | 75,170 | 99,300 | 78% |

- All four averages are within 1% of each other. Converting monthly narrows the range rather than raising the average.
- A +2% target wins 78% of the time, but it wins small (about A$2,000) and loses big (about A$4,400 on average, and A$11,690 at worst in 2007–08).

**Adding fees and interest**

The table above assumes converting is free and money earns nothing while it waits. So I re-ran it with a money app's fees (about 0.5% + NZ$2 per transfer) and interest (NZD earns the OCR until it's converted, and AUD earns the RBA cash rate after that):

| Strategy | Average AUD | Worst | Best | Beats all at once |
|---|---|---|---|---|
| All at once | 90,871 | 76,479 | 100,177 | – |
| Monthly | 90,771 | 79,089 | 96,683 | 48% |
| Above 3-month average | 90,759 | 79,184 | 96,787 | 50% |
| Target +2% | 91,560 | 77,537 | 100,944 | 80% |

- The order doesn't change. Interest adds about A$2,700 to every strategy but moves the gaps by only about A$100.
- **Where you convert matters more than when.** With bank fees (about 2.5% + NZ$15 per transfer), every strategy loses A$2,200 to A$2,400 a year, compared with about A$450 with an app.
- **Other targets:** +1%, +3% and +5% also gain a little on average (A$368 to A$738), so +2% wasn't a lucky pick. But they all share the same worst case (−A$11,957). If exchange rates moved completely at random, a target rule shouldn't win on average, so the small gain may not last.

**Timing patterns**
- Day of the week: no difference (about A$14 on NZ$100k, p = 0.86).
- Month of the year: no reliable pattern (p = 0.38).
- Rate decisions: the direction afterwards isn't predictable, but NZD/AUD swings about 75% more than normal around RBNZ decisions (p < 0.001). Holding NZD through an RBNZ decision is a bigger gamble.

**Monte Carlo: what if I wait?**

![Monte Carlo fan chart](figures/monte_carlo_fan.png)

10,000 simulated years built from real daily moves (a bootstrap), starting from today's rate of 0.8138:

| AUD for NZ$100k | Convert today | Monthly | Wait 12 months |
|---|---|---|---|
| Bad year (5th percentile) | 81,380 | 76,424 | 72,329 |
| Middle | 81,380 | 81,301 | 81,084 |
| Good year (95th percentile) | 81,380 | 86,462 | 90,690 |

Same average, different risk: converting monthly roughly halves the range of waiting a year. A block bootstrap (re-using whole months of history) gives almost the same results.

**Caveats:** the backtest periods overlap (so it's really about 21 independent years). The fees are rough guesses, and interest uses the cash rates, which are a bit higher than what savings accounts pay. I typed the rate decisions in by hand. My RBA table matches the RBA's own daily file on every one of 3,958 days since 2011, but the OCR table isn't checked yet.

## Next steps
- Check my OCR table against the RBNZ's daily OCR file
- Run the conversion backtest for NZD/SGD too
