#!/usr/bin/env python3
"""Reproduce every figure and table in the petervijeh.com AI jobs write-up."""

import json
import os
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
OUT = os.path.join(ROOT, "output")
os.makedirs(OUT, exist_ok=True)


def parse_dollar(series: pd.Series) -> pd.Series:
    return (
        series.astype(str)
        .str.replace("$", "", regex=False)
        .str.replace(",", "", regex=False)
        .astype(float)
    )


def main() -> None:
    summary: dict = {}

    # 1. Indeed aggregate & sector postings (total postings, SA)
    agg = pd.read_csv(os.path.join(DATA, "indeed_aggregate_us.csv"))
    agg = agg[agg["variable"] == "total postings"].copy()
    agg["date"] = pd.to_datetime(agg["date"])
    agg = agg.sort_values("date")
    latest_agg = agg.iloc[-1]
    may22_agg = agg[agg["date"] >= "2022-05-01"].iloc[0]
    nov22_agg = agg[agg["date"] >= "2022-11-30"].iloc[0]
    summary["indeed_aggregate"] = {
        "latest_date": str(latest_agg["date"].date()),
        "feb2020": 100.0,
        "may2022": round(float(may22_agg["indeed_job_postings_index_SA"]), 1),
        "nov2022": round(float(nov22_agg["indeed_job_postings_index_SA"]), 1),
        "latest": round(float(latest_agg["indeed_job_postings_index_SA"]), 1),
        "pct_vs_nov2022": round(
            (float(latest_agg["indeed_job_postings_index_SA"]) / float(nov22_agg["indeed_job_postings_index_SA"]) - 1) * 100,
            1,
        ),
    }

    sec = pd.read_csv(os.path.join(DATA, "indeed_sectors_us.csv"))
    sec = sec[sec["variable"] == "total postings"].copy()
    sec["date"] = pd.to_datetime(sec["date"])
    latest_sec_dt = sec["date"].max()
    rows = []
    for name, grp in sec.groupby("display_name"):
        grp = grp.sort_values("date")
        def val_at(dt: str) -> float:
            return float(grp[grp["date"] >= dt].iloc[0]["indeed_job_postings_index"])
        v_may22 = val_at("2022-05-01")
        v_nov22 = val_at("2022-11-30")
        v_nov24 = val_at("2024-11-30")
        v_now = float(grp[grp["date"] == latest_sec_dt].iloc[0]["indeed_job_postings_index"])
        rows.append({
            "sector": name,
            "may2022": round(v_may22, 1),
            "nov2022": round(v_nov22, 1),
            "nov2024": round(v_nov24, 1),
            "latest": round(v_now, 1),
            "pre_chatgpt_pct": round((v_nov22 / v_may22 - 1) * 100, 1),
            "post_chatgpt_pct": round((v_now / v_nov22 - 1) * 100, 1),
            "last_2y_pct": round((v_now / v_nov24 - 1) * 100, 1),
        })
    df_ind = pd.DataFrame(rows).sort_values("latest")
    df_ind.to_csv(os.path.join(OUT, "indeed_sectors_summary.csv"), index=False)
    summary["indeed_sectors_latest_date"] = str(latest_sec_dt.date())
    summary["indeed_bottom_6"] = df_ind.head(6).to_dict(orient="records")
    summary["indeed_top_6"] = df_ind.tail(6).iloc[::-1].to_dict(orient="records")

    # 2. Revelio national + SOC-2D matched with Anthropic Dec 2026 observed_exposure
    emp_nat = pd.read_csv(os.path.join(DATA, "revelio/employment_national.csv"))
    e22 = float(emp_nat[emp_nat["month"] == "2022-11"]["employment_sa"].iloc[0])
    e26 = float(emp_nat[emp_nat["month"] == "2026-11"]["employment_sa"].iloc[0])
    hire_nat = pd.read_csv(os.path.join(DATA, "revelio/hiring_and_attrition_total_us.csv"))
    h22 = hire_nat[hire_nat["month"] == "2022-11"].iloc[0]
    h26 = hire_nat[hire_nat["month"] == "2026-11"].iloc[0]
    summary["revelio_national"] = {
        "emp_nov2022": int(round(e22)),
        "emp_nov2026": int(round(e26)),
        "emp_diff": int(round(e26 - e22)),
        "emp_pct": round((e26 / e22 - 1) * 100, 2),
        "hiring_rate_nov2022_pct": round(float(h22["rl_hiring_rate"]) * 100, 1),
        "hiring_rate_nov2026_pct": round(float(h26["rl_hiring_rate"]) * 100, 1),
        "attrition_rate_nov2022_pct": round(float(h22["rl_attrition_rate"]) * 100, 1),
        "attrition_rate_nov2026_pct": round(float(h26["rl_attrition_rate"]) * 100, 1),
    }

    anth = pd.read_csv(os.path.join(DATA, "anthropic_job_exposure_2026_12.csv"))
    anth["soc2d"] = anth["occ_code"].str[:2].astype(int)
    anth_2d = anth.groupby("soc2d").agg(
        n_occupations=("occ_code", "count"),
        mean_exposure=("observed_exposure", "mean"),
    )

    emp_soc = pd.read_csv(os.path.join(DATA, "revelio/employment_soc.csv"))
    post_soc = pd.read_csv(os.path.join(DATA, "revelio/postings_by_occupation.csv"))
    hire_soc = pd.read_csv(os.path.join(DATA, "revelio/hiring_and_attrition_by_occupation.csv"))
    sal_soc = pd.read_csv(os.path.join(DATA, "revelio/salaries_soc.csv"))
    sal_soc["salary_sa_num"] = parse_dollar(sal_soc["salary_sa"])

    for df in (emp_soc, post_soc, hire_soc, sal_soc):
        df["soc2d"] = df["soc2d_code"].astype(str).str[:2].astype(int)

    def soc_pair(df: pd.DataFrame, col: str, m0: str = "2022-11", m1: str = "2026-11") -> pd.DataFrame:
        d0 = df[df["month"] == m0].set_index("soc2d")[[col, "soc2d_name"]]
        d1 = df[df["month"] == m1].set_index("soc2d")[[col]]
        return d0.join(d1, lsuffix="_0", rsuffix="_1")

    e = soc_pair(emp_soc, "employment_sa")
    e2y = soc_pair(emp_soc, "employment_sa", "2024-11", "2026-11")
    p = soc_pair(post_soc, "active_postings_sa")
    h = soc_pair(hire_soc, "rl_hiring_rate")
    s = soc_pair(sal_soc, "salary_sa_num")

    merged = anth_2d.join(
        pd.DataFrame({
            "soc2d_name": e["soc2d_name"],
            "emp_nov2022": e["employment_sa_0"],
            "emp_nov2026": e["employment_sa_1"],
            "emp_diff": e["employment_sa_1"] - e["employment_sa_0"],
            "emp_pct": (e["employment_sa_1"] / e["employment_sa_0"] - 1) * 100,
            "emp_2y_pct": (e2y["employment_sa_1"] / e2y["employment_sa_0"] - 1) * 100,
            "post_nov2022": p["active_postings_sa_0"],
            "post_nov2026": p["active_postings_sa_1"],
            "post_pct": (p["active_postings_sa_1"] / p["active_postings_sa_0"] - 1) * 100,
            "hire_pp": (h["rl_hiring_rate_1"] - h["rl_hiring_rate_0"]) * 100,
            "sal_pct": (s["salary_sa_num_1"] / s["salary_sa_num_0"] - 1) * 100,
        })
    ).dropna(subset=["emp_pct"]).sort_values("mean_exposure", ascending=False)
    merged.round(3).to_csv(os.path.join(OUT, "revelio_anthropic_soc2d.csv"))

    top6 = merged.head(6)
    bot6 = merged.tail(6)
    summary["anthropic_x_revelio"] = {
        "n_soc_groups": int(len(merged)),
        "corr_emp_pearson": round(float(merged["mean_exposure"].corr(merged["emp_pct"])), 3),
        "corr_emp_spearman": round(float(merged["mean_exposure"].corr(merged["emp_pct"], method="spearman")), 3),
        "corr_post_pearson": round(float(merged["mean_exposure"].corr(merged["post_pct"])), 3),
        "corr_sal_spearman": round(float(merged["mean_exposure"].corr(merged["sal_pct"], method="spearman")), 3),
        "top6_emp_diff": int(round(float(top6["emp_diff"].sum()))),
        "top6_emp_pct": round((float(top6["emp_nov2026"].sum()) / float(top6["emp_nov2022"].sum()) - 1) * 100, 2),
        "top6_post_pct": round((float(top6["post_nov2026"].sum()) / float(top6["post_nov2022"].sum()) - 1) * 100, 2),
        "top6_mean_sal_pct": round(float(top6["sal_pct"].mean()), 2),
        "bot6_emp_diff": int(round(float(bot6["emp_diff"].sum()))),
        "bot6_emp_pct": round((float(bot6["emp_nov2026"].sum()) / float(bot6["emp_nov2022"].sum()) - 1) * 100, 2),
        "bot6_post_pct": round((float(bot6["post_nov2026"].sum()) / float(bot6["post_nov2022"].sum()) - 1) * 100, 2),
        "bot6_mean_sal_pct": round(float(bot6["sal_pct"].mean()), 2),
    }

    # 3. WARN layoffs (Jan-Nov apples-to-apples)
    warn = pd.read_csv(os.path.join(DATA, "revelio/total_layoffs.csv"))
    warn["year"] = warn["month"].str[:4].astype(int)
    warn["m"] = warn["month"].str[5:7].astype(int)
    w_jannov = warn[warn["m"] <= 11].groupby("year")["num_employees_notified"].sum().astype(int).to_dict()
    summary["warn_jan_nov_notified"] = w_jannov
    summary["warn_2026_vs_2025_pct"] = round((w_jannov[2026] / w_jannov[2025] - 1) * 100, 1)

    # 4. NY Fed recent college graduates
    ny = pd.read_csv(os.path.join(DATA, "nyfed_unemployment.csv"))
    ny["Date"] = pd.to_datetime(ny["Date"])
    ny_nov22 = ny[ny["Date"] == "2022-11-01"].iloc[0]
    ny_last = ny.iloc[-1]
    ny_peak = ny[ny["Date"] >= "2022-01-01"].sort_values("Recent graduates").iloc[-1]
    summary["nyfed"] = {
        "latest_date": str(ny_last["Date"].date()),
        "nov2022_recent_grads": round(float(ny_nov22["Recent graduates"]), 2),
        "nov2022_all_workers": round(float(ny_nov22["All workers"]), 2),
        "nov2022_gap_pp": round(float(ny_nov22["Recent graduates"] - ny_nov22["All workers"]), 2),
        "peak_date": str(ny_peak["Date"].date()),
        "peak_recent_grads": round(float(ny_peak["Recent graduates"]), 2),
        "latest_recent_grads": round(float(ny_last["Recent graduates"]), 2),
        "latest_all_workers": round(float(ny_last["All workers"]), 2),
        "latest_gap_pp": round(float(ny_last["Recent graduates"] - ny_last["All workers"]), 2),
    }

    # 5. AI Layoffs Register
    al = pd.read_csv(os.path.join(DATA, "ai_layoffs_register.csv"))
    cuts = al[al["Kind"] == "cut"].copy()
    cuts["Year"] = pd.to_datetime(cuts["Date"], errors="coerce").dt.year
    by_attr = cuts.groupby("Attribution")["Roles counted"].agg(["count", "sum"]).to_dict(orient="index")
    by_year = cuts.groupby("Year")["Roles counted"].sum().astype(int).to_dict()
    summary["ai_layoffs_register"] = {
        "total_cuts": int(len(cuts)),
        "total_counted_roles": int(cuts["Roles counted"].sum()),
        "explicit_counted_cuts": int(by_attr["explicit"]["count"]),
        "explicit_counted_roles": int(by_attr["explicit"]["sum"]),
        "mixed_counted_cuts": int(by_attr["mixed"]["count"]),
        "mixed_counted_roles": int(by_attr["mixed"]["sum"]),
        "by_year_roles": {int(k): int(v) for k, v in by_year.items()},
    }

    with open(os.path.join(OUT, "summary.json"), "w") as f:
        json.dump(summary, f, indent=2)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
