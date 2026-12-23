"""Study 8 — What NYC hospitals charge vs what care costs them.

Data: NYS SPARCS de-identified inpatient discharges (Health Data NY), the
same file as Study 3. Every row has Total Charges (the hospital's list price,
what it bills) and Total Costs (SPARCS's estimate of what the stay cost the
hospital to provide, from charges and each hospital's cost reports).

    python studies/08_hospital_charges_costs/run.py --data Hospital_Inpatient_Discharges.csv

For hospitals in the New York City health service area (newborns excluded):
  1. Markup: total charges / total costs, per hospital.
  2. Case-mix-adjusted cost index: a hospital's costs / what the same mix of
     APR-DRG x severity would cost at the citywide average. 1.0 = average;
     1.2 = 20% more expensive for the same kinds of patients. 99.8% funnel
     limits, as in Study 3, so a hospital is flagged only when the gap isn't noise.
     The benchmark is built in two passes so outlier hospitals don't distort it.
  3. The same adjusted index for charges, and markup by payer.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))

import matplotlib
import matplotlib.ticker
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from src.benchmark import PUBLIC, benchmark_two_pass, ratio_table, short_name  # noqa: E402

BLUE, RED, GRAY, INK, INK_2, GRID = "#257de0", "#ec4647", "#9c9c9c", "#191919", "#666666", "#e5e5e5"
COLUMNS = {
    "service_area": ["hospital_service_area", "health_service_area"],
    "facility_id": ["permanent_facility_id", "facility_id"], "facility": ["facility_name"],
    "admission_type": ["type_of_admission"], "drg": ["apr_drg_code"], "drg_desc": ["apr_drg_description"],
    "severity": ["apr_severity_of_illness_code"], "payer": ["payment_typology_1"],
    "los": ["length_of_stay"], "charges": ["total_charges"], "costs": ["total_costs"],
}


def norm(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", name.strip().lower()).strip("_")


def money(s: pd.Series) -> pd.Series:
    return pd.to_numeric(s.astype(str).str.replace(r"[$,\s]", "", regex=True), errors="coerce")


def load(path: str) -> pd.DataFrame:
    header = pd.read_csv(path, nrows=0).columns
    lookup = {norm(c): c for c in header}
    pick = {}
    for canon, options in COLUMNS.items():
        hit = next((lookup[o] for o in options if o in lookup), None)
        if hit:
            pick[hit] = canon
    missing = {"service_area", "facility_id", "drg", "severity", "charges", "costs"} - set(pick.values())
    if missing:
        raise SystemExit(f"Missing SPARCS columns: {sorted(missing)}. Found: {list(header)}")
    df = pd.read_csv(path, usecols=list(pick), dtype=str, low_memory=False).rename(columns=pick)
    for c in set(COLUMNS) - set(df.columns):
        df[c] = "Unknown"
    df["charges"], df["costs"] = money(df["charges"]), money(df["costs"])
    return df


def main(data: str, out: str | None = None) -> dict:
    out_dir = Path(out) if out else HERE / "results"
    out_dir.mkdir(parents=True, exist_ok=True)
    df = load(data)
    q = {"rows_in_file": int(len(df))}
    df = df[df["service_area"].str.strip().str.lower() == "new york city"]
    df = df[~df["admission_type"].str.contains("newborn", case=False, na=False)]
    df = df[(df["charges"] > 0) & (df["costs"] > 0)].copy()
    q["nyc_stays_with_charges_and_costs"] = int(len(df))
    df["cell"] = df["drg"].astype(str) + "|" + df["severity"].astype(str)
    cell_n = df.groupby("cell")["costs"].transform("size")
    df = df[cell_n >= 20].copy()
    q["stays_in_cells_with_20plus"] = int(len(df))
    # Benchmark against general hospitals, minus outliers (see src/benchmark.py)
    df["expected_cost"], cost_ix, q["cost_benchmark"] = benchmark_two_pass(df, "costs")
    _, charge_ix, q["charge_benchmark"] = benchmark_two_pass(df, "charges")

    names = df.groupby("facility_id")["facility"].agg(lambda s: s.mode().iat[0])
    hosp = df.groupby("facility_id").agg(stays=("costs", "size"), charges=("charges", "sum"), costs=("costs", "sum"))
    hosp = hosp[hosp["stays"] >= 200]
    hosp["markup"] = hosp["charges"] / hosp["costs"]
    keep = {"ratio": "cost_index", "ci_low": "cost_lo", "ci_high": "cost_hi", "beyond_chance": "cost_beyond_chance",
            "flag": "cost_flag", "specialty": "specialty"}
    hosp = hosp.join(cost_ix[list(keep)].rename(columns=keep))
    hosp = hosp.join(charge_ix[["ratio", "flag"]].rename(columns={"ratio": "charge_index", "flag": "charge_flag"}))
    hosp["facility"] = names
    hosp = hosp.sort_values("markup", ascending=False)
    hosp.round(4).to_csv(out_dir / "hospital_charges_costs.csv")
    gen = hosp[~hosp["specialty"]]

    payer = df.groupby("payer").agg(stays=("costs", "size"), charges=("charges", "sum"), costs=("costs", "sum"))
    payer = payer[payer["stays"] >= 500]
    payer["markup"] = payer["charges"] / payer["costs"]
    payer_cost = ratio_table(df, "costs", "expected_cost", "payer", 500)["ratio"]
    payer["cost_index"] = payer_cost

    pub = gen.index.isin(PUBLIC)
    group = lambda g: {"hospitals": int(len(g)), "markup": round(float(g["charges"].sum() / g["costs"].sum()), 2),
                       "cost_index": round(float(g["costs"].sum() / (g["costs"] / g["cost_index"]).sum()), 3)}
    within = gen["cost_flag"] == "within"
    results = {
        "data_quality": q,
        "public_vs_other": {"public": group(gen[pub]), "other_general": group(gen[~pub]),
                            "other_general_without_flagged": group(gen[~pub & within])} if pub.any() else {},
        "hospitals": int(len(hosp)),
        "citywide_markup": round(float(df["charges"].sum() / df["costs"].sum()), 3),
        "markup_range": [round(float(gen["markup"].min()), 2), round(float(gen["markup"].max()), 2)],
        "markup_quartiles": gen["markup"].quantile([0.25, 0.5, 0.75]).round(2).tolist(),
        "general_cost_flags": gen["cost_flag"].value_counts().to_dict(),
        "general_cost_beyond_chance_alone": int(gen["cost_beyond_chance"].sum()),
        "cost_index_quartiles": gen["cost_index"].quantile([0.25, 0.5, 0.75]).round(3).tolist(),
        "charges_below_costs": gen.loc[gen["markup"] < 1, "facility"].tolist(),
        "highest_markup": gen.head(8)[["facility", "stays", "markup", "cost_index", "charge_index"]].round(3).reset_index().to_dict(orient="records"),
        "lowest_markup": gen.tail(6)[["facility", "stays", "markup", "cost_index", "charge_index"]].round(3).reset_index().to_dict(orient="records"),
        "costliest_for_case_mix": gen.sort_values("cost_index", ascending=False).head(8)[
            ["facility", "stays", "cost_index", "cost_lo", "cost_hi", "cost_flag", "markup"]].round(3).reset_index().to_dict(orient="records"),
        "by_payer": payer.round(3).reset_index().to_dict(orient="records"),
    }
    (out_dir / "results.json").write_text(json.dumps(results, indent=2, default=float))

    hosp = gen
    fig, ax = plt.subplots(figsize=(9, 5.6))
    color = np.where(hosp["cost_flag"] != "within", RED, np.where(hosp.index.isin(PUBLIC), BLUE, GRAY))
    ax.scatter(hosp["cost_index"], hosp["markup"], s=np.clip(hosp["stays"] / 150, 15, 200), c=color,
               edgecolor="white", linewidth=1.2, alpha=0.9, zorder=3)
    notable = pd.concat([hosp.head(4), hosp.tail(1), hosp[hosp["cost_flag"] != "within"]]).drop_duplicates()
    for _, r in notable.iterrows():
        ax.annotate(short_name(str(r["facility"]))[:34], (r["cost_index"], r["markup"]), xytext=(5, 3),
                    textcoords="offset points", fontsize=7.5, color=INK)
    ax.axvline(1, color=INK_2, linewidth=1)
    ax.axhline(results["citywide_markup"], color=INK_2, linewidth=1, linestyle="--")
    ax.set_xlabel("Cost index: costs vs. general-hospital average for the same case mix (1.0 = average)")
    ax.set_ylabel("Markup: total charges ÷ total costs")
    ax.set_title("NYC general hospitals: what care costs vs. what they charge", loc="left", fontweight="bold")
    for lbl, c in (("Outside normal variation", RED), ("Public (NYC Health + Hospitals)", BLUE), ("Other general hospitals", GRAY)):
        ax.scatter([], [], color=c, label=lbl, s=40)
    ax.legend(frameon=False, fontsize=8, loc="upper left", bbox_to_anchor=(1.01, 1))
    ax.spines["top"].set_visible(False); ax.spines["right"].set_visible(False)
    ax.grid(color=GRID); ax.set_axisbelow(True)
    fig.savefig(out_dir / "charges_vs_costs.png", dpi=150, bbox_inches="tight"); plt.close(fig)
    print(json.dumps({k: results[k] for k in ("data_quality", "hospitals", "citywide_markup", "markup_range",
                                             "general_cost_flags")}, indent=2, default=float))
    return results


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    main(a.data, a.out)
