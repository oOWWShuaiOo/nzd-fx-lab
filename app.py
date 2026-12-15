import numpy as np
import pandas as pd
import statsmodels.api as sm
import streamlit as st

st.set_page_config(page_title="NZD FX Lab", layout="wide")


@st.cache_data
def load_daily():
    return pd.read_csv("data/processed/master.csv", parse_dates=["date"])


@st.cache_data
def load_monthly():
    return pd.read_csv("data/processed/monthly.csv", parse_dates=["month"])


@st.cache_data
def drivers_regression(pair):
    m = load_monthly()
    chg = pd.DataFrame({"y": m[pair].pct_change() * 100})
    chg["rate"] = m["rate_gap"].diff() if pair == "NZD/AUD" else m["ocr"].diff()
    chg["dairy"] = m["dairy"].pct_change() * 100
    chg["iron"] = m["iron_ore"].pct_change() * 100
    chg = chg.dropna()

    X = sm.add_constant(chg[["rate", "dairy", "iron"]])
    model = sm.OLS(chg["y"], X).fit(cov_type="HAC", cov_kwds={"maxlags": 4})
    return model.params, model.pvalues, model.rsquared, int(model.nobs)


# ---------- Conversion plans: which days you convert, and what share each time ----------
def plan_all_at_once(year):
    return [(year.iloc[0], 1.0)]


def plan_monthly(year):
    firsts = year.groupby(year["date"].dt.to_period("M")).head(1)
    return [(day, 1 / len(firsts)) for _, day in firsts.iterrows()]


def plan_above_average(year):
    months = list(year.groupby(year["date"].dt.to_period("M")))
    plan = []
    for month, days in months:
        good = days[days["rate"] > days["avg_3m"]]
        day = good.iloc[0] if len(good) > 0 else days.iloc[-1]
        plan.append((day, 1 / len(months)))
    return plan


def plan_target(year, target_pct):
    target = year["rate"].iloc[0] * (1 + target_pct / 100)
    hit = year[year["rate"] >= target]
    day = hit.iloc[0] if len(hit) > 0 else year.iloc[-1]
    return [(day, 1.0)]


@st.cache_data
def conversion_plans(target_pct):
    fx = load_daily()[["date", "NZD/AUD", "ocr", "cash_rate"]].rename(columns={"NZD/AUD": "rate"})
    fx["avg_3m"] = fx["rate"].rolling(63).mean()
    fx = fx.dropna().reset_index(drop=True)

    rows = []
    starts = pd.date_range("2005-05-01", "2025-12-01", freq="MS")
    for period, start in enumerate(starts):
        year = fx[(fx["date"] >= start) & (fx["date"] < start + pd.DateOffset(years=1))]
        first, last = year["date"].iloc[0], year["date"].iloc[-1]
        plans = {
            "All at once": plan_all_at_once(year),
            "Monthly": plan_monthly(year),
            "Above 3-month average": plan_above_average(year),
            f"Target +{target_pct}%": plan_target(year, target_pct),
        }
        for name, plan in plans.items():
            for day, share in plan:
                before = year[year["date"] <= day["date"]]
                after = year[year["date"] >= day["date"]]
                rows.append({
                    "period": period,
                    "strategy": name,
                    "share": share,
                    "rate": day["rate"],
                    "nz_interest": before["ocr"].mean() / 100 * (day["date"] - first).days / 365,
                    "au_interest": after["cash_rate"].mean() / 100 * (last - day["date"]).days / 365,
                })
    return pd.DataFrame(rows)


def backtest(amount, target_pct, pct_fee, fixed_fee, interest):
    p = conversion_plans(target_pct)
    nzd = amount * p["share"]
    if interest:
        nzd = nzd * (1 + p["nz_interest"])
    aud = (nzd - fixed_fee) * p["rate"] * (1 - pct_fee / 100)
    if interest:
        aud = aud * (1 + p["au_interest"])
    order = ["All at once", "Monthly", "Above 3-month average", f"Target +{target_pct}%"]
    return aud.groupby([p["period"], p["strategy"]]).sum().unstack()[order].rename_axis(columns=None)


@st.cache_data
def simulate(n_paths=10_000, n_days=252):
    rate = load_daily()["NZD/AUD"]
    changes = rate.pct_change().dropna()
    changes = changes - changes.mean()
    start_rate = rate.iloc[-1]

    rng = np.random.default_rng(42)
    picks = rng.choice(changes.values, size=(n_paths, n_days))
    paths = start_rate * np.cumprod(1 + picks, axis=1)
    full = np.column_stack([np.full(n_paths, start_rate), paths])

    monthly_sim = full[:, np.arange(0, n_days, 21)].mean(axis=1)
    wait_sim = full[:, -1]
    return start_rate, monthly_sim, wait_sim


def dollars(table):
    return table.apply(lambda col: col.map(lambda x: f"A${x:,.0f}"))


# ---------- Page ----------
df = load_daily()

st.title("NZD FX Lab")
st.write("What moves the Kiwi dollar, and when should you convert it?")

tab1, tab2, tab3 = st.tabs(["Explore the rates", "Conversion calculator", "What moves NZD?"])

with tab1:
    latest = df.iloc[-1]
    col1, col2, col3 = st.columns(3)
    col1.metric("NZD/AUD", f"{latest['NZD/AUD']:.4f}")
    col2.metric("NZD/SGD", f"{latest['NZD/SGD']:.4f}")
    col3.metric("NZ minus Australia cash rate", f"{latest['rate_gap']:.2f} pts")
    st.caption(f"Latest data: {latest['date']:%d %b %Y}")

    currency = st.radio("Currency", ["NZD/AUD", "NZD/SGD"], horizontal=True)
    start, end = st.slider("Years", 2005, 2026, (2005, 2026))

    view = df[(df["date"].dt.year >= start) & (df["date"].dt.year <= end)]
    st.line_chart(view, x="date", y=currency)

with tab2:
    st.subheader("You need to convert NZD to AUD within the next 12 months. What could you end up with?")
    amount = st.number_input("Amount to convert (NZ$)", min_value=1_000, max_value=10_000_000, value=100_000, step=5_000)
    target_pct = st.slider("For the target rate strategy: wait for a rate this much better than day 1 (%)", 1, 10, 2)

    fee_options = {
        "Money app (about 0.5% + NZ$2 per transfer)": (0.5, 2),
        "Bank (about 2.5% + NZ$15 per transfer)": (2.5, 15),
        "No fees": (0, 0),
        "My own fees": None,
    }
    col1, col2 = st.columns(2)
    provider = col1.radio("How you convert", list(fee_options))
    if fee_options[provider] is None:
        pct_fee = col1.number_input("Fee or margin (%)", min_value=0.0, max_value=10.0, value=1.0, step=0.1)
        fixed_fee = col1.number_input("Flat fee per transfer (NZ$)", min_value=0, max_value=200, value=5, step=1)
    else:
        pct_fee, fixed_fee = fee_options[provider]
    interest = col2.checkbox("Include interest while the money waits", value=True)
    col2.caption("NZD earns the NZ cash rate (OCR) until it's converted, and AUD earns the Australian cash rate after that. "
                 "Savings accounts usually pay a bit less.")

    st.markdown("#### What would have happened in the past?")
    res = backtest(amount, target_pct, pct_fee, fixed_fee, interest)
    summary = dollars(pd.DataFrame({
        "Average": res.mean(),
        "Worst": res.min(),
        "Best": res.max(),
    }))
    summary["Beats all at once"] = (res.gt(res["All at once"], axis=0).mean() * 100).map(lambda x: f"{x:.0f}%")
    summary.loc["All at once", "Beats all at once"] = "–"
    st.table(summary)
    st.caption("Each strategy tested on every 12-month period starting each month from May 2005 to December 2025 (248 periods). "
               "Amounts are the AUD you'd have at the end of the 12 months.")

    st.markdown("#### What could happen over the next 12 months?")
    start_rate, monthly_sim, wait_sim = simulate()
    pcts = [5, 50, 95]
    keep = 1 - pct_fee / 100
    mc = pd.DataFrame({
        "Convert today": [(amount - fixed_fee) * start_rate * keep] * 3,
        "Monthly over the year": np.percentile(monthly_sim, pcts) * (amount - 12 * fixed_fee) * keep,
        "Wait 12 months": np.percentile(wait_sim, pcts) * (amount - fixed_fee) * keep,
    }, index=["Bad year (5th percentile)", "Middle", "Good year (95th percentile)"])
    st.table(dollars(mc))
    st.caption(f"10,000 simulated years built from real daily moves since 2005, starting from today's rate of {start_rate:.4f}. "
               "Includes your fees but not interest, because the simulation doesn't model future interest rates. "
               "This shows a range of outcomes, not a forecast.")
    st.image("figures/monte_carlo_fan.png")

    st.info("Takeaway: all the strategies end up about the same on average. What changes is the risk. Converting monthly roughly halves "
            "the range between a bad and a good year compared with waiting. Where you convert matters even more: on NZ$100,000, "
            "bank fees cost about A$2,200 to A$2,400 a year, compared with about A$450 with a money app.")

    with st.expander("Is there a better day, month or time to convert?"):
        st.markdown(
            "- **Day of the week:** no. The gap between the best and worst day is worth about A$14 on NZ$100,000 (p = 0.86).\n"
            "- **Month of the year:** no reliable pattern (p = 0.38).\n"
            "- **Around rate decisions:** the direction isn't predictable, but NZD/AUD swings about 75% more than normal "
            "around RBNZ decisions. If you want a predictable rate, convert before the announcement."
        )

with tab3:
    st.subheader("What drives the Kiwi dollar?")
    pair = st.radio("Currency pair", ["NZD/AUD", "NZD/SGD"], horizontal=True)

    params, pvals, r2, n = drivers_regression(pair)
    rate_label = "NZ minus Australia cash rate +0.25 pts" if pair == "NZD/AUD" else "NZ cash rate (OCR) +0.25 pts"
    scale = {"rate": 0.25, "dairy": 10, "iron": 10}
    table = pd.DataFrame({
        "Driver": [rate_label, "Dairy prices +10%", "Iron ore prices +10%"],
        f"Effect on {pair}": [f"{params[k] * scale[k]:+.2f}%" for k in scale],
        "p-value": ["< 0.001" if pvals[k] < 0.001 else f"{pvals[k]:.3f}" for k in scale],
        "Real effect? (p < 0.05)": ["Yes" if pvals[k] < 0.05 else "No" for k in scale],
    }).set_index("Driver")
    st.table(table)
    st.caption(f"Regression of monthly % changes ({n} months, robust Newey-West standard errors). "
               f"Together the drivers explain {r2:.0%} of monthly moves in {pair}.")

    st.markdown(
        "- **Iron ore** is Australia's biggest export. When it rises, AUD strengthens, so NZD/AUD falls. It has no real effect on NZD/SGD.\n"
        "- **Dairy** is NZ's biggest export. When it rises, NZD strengthens, and the effect is about 3 times stronger against SGD.\n"
        "- **Interest rates** point the expected way but are borderline month to month, probably because markets price in rate changes early."
    )

    st.markdown("#### See it over time")
    names = {
        "Iron ore price (US$ per tonne)": "iron_ore",
        "Dairy price index": "dairy",
        "NZ minus Australia cash rate (pts)": "rate_gap",
    }
    choice = st.selectbox("Compare with", list(names))
    m = load_monthly().rename(columns={names[choice]: choice})
    st.line_chart(m, x="month", y=pair, height=250)
    st.line_chart(m, x="month", y=choice, height=250)
