"""Study 10 — Does transit access change the housing and absence results?

The main analysis found (a) neighborhood housing distress stops predicting K-8
chronic absence once school poverty is controlled, (b) a school's share of
students in temporary housing still does, and (c) some districts, the Rockaways
most of all, have far more absence than poverty predicts. This study adds
transit access to those models and checks whether any of the three changes.

Transit measures (all public, no key):
  subway_access   % of residents within 1/4 mile of a subway entrance, by UHF42
                  neighborhood (NYC Health Department portal, measure 1227, 2018)
  transit_commute % of workers who commute by public transit, by community
                  district (measure 1306, ACS 2019-23)
  subway_lines    number of distinct subway lines the DOE school directory lists
  bus_routes      near each school, and the same for bus routes (2021 middle and
                  high school directories; elementary schools aren't covered)

    python studies/10_transit_and_absence/run.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import shapely  # noqa: E402
import statsmodels.formula.api as smf  # noqa: E402
from scipy import stats  # noqa: E402
from shapely.geometry import shape  # noqa: E402

from src import ehdp, soda  # noqa: E402
from src.config import PROCESSED  # noqa: E402

DIRECTORIES = {"8b6c-7uty": "dbn", "f6s7-vytj": "schooldbn"}      # 2021 high school, middle school
BLUE, ORANGE, INK, INK_2, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e5e5e5"


LINE = re.compile(r"(?<![A-Z0-9])(SIR|[1-7]|[A-GJLMNQRSWZ])(?![A-Z0-9])")


def parse_subway(text) -> set[str]:
    """'F to East Broadway; J, M, Z to Delancey St-Essex St' -> {F, J, M, Z}.

    Only the part before ' to ' names lines; after it is the station. Some
    entries are typed 'A/C/E to ...', '1 train to ...' or just 'M, N, W'."""
    if not isinstance(text, str) or text.strip().upper() in ("", "N/A", "NA", "NONE"):
        return set()
    return {m for part in text.split(";")
            for m in LINE.findall(re.split(r"\s+to\s+", part, flags=re.I)[0].upper())}


def parse_bus(text) -> set[str]:
    """'M15, M15-SBS, M9' -> {M15, M9}. Select Bus Service counts with its local route."""
    if not isinstance(text, str):
        return set()
    routes = (re.sub(r"[- ]SBS$", "", t.strip(" :").upper()) for t in text.split(","))
    return {r for r in routes if re.fullmatch(r"[A-Z]{1,4}\d+[A-Z]?", r)}


def directory_access() -> pd.DataFrame:
    """Subway lines and bus routes per school. Schools with neither field filled
    in are dropped (unknown), but a school with buses and no subway has zero lines."""
    frames = []
    for dataset, key in DIRECTORIES.items():
        frames.append(soda.query(dataset, f"SELECT {key} AS dbn, subway, bus LIMIT 5000"))
    d = pd.concat(frames, ignore_index=True)
    d["sub"], d["routes"] = d["subway"].map(parse_subway), d["bus"].map(parse_bus)
    d = d[(d["sub"].map(len) + d["routes"].map(len)) > 0]
    g = d.groupby("dbn")
    union = lambda s: len(set().union(*s))
    return pd.DataFrame({"subway_lines": g["sub"].agg(union), "bus_routes": g["routes"].agg(union)}).reset_index()


def assign_uhf(schools: pd.DataFrame) -> np.ndarray:
    out = np.zeros(len(schools), dtype=int)
    lon, lat = schools["longitude"].to_numpy(float), schools["latitude"].to_numpy(float)
    ok = np.isfinite(lon) & np.isfinite(lat)
    for f in ehdp.uhf42_geojson()["features"]:
        code = int(f["properties"]["GEOCODE"])
        if code:
            out[ok & shapely.contains_xy(shape(f["geometry"]), np.where(ok, lon, 0), np.where(ok, lat, 0))] = code
    return out


def load() -> tuple[pd.DataFrame, pd.DataFrame]:
    schools = pd.read_csv(PROCESSED / "schools.csv")
    cd = pd.read_csv(PROCESSED / "cd_profile.csv")
    schools["uhf"] = assign_uhf(schools)
    sub = ehdp.latest(1227, "UHF42").set_index("geo_id")["value"]
    commute = ehdp.by_community_district(1306).set_index("cd")["value"]
    schools["subway_access"] = schools["uhf"].map(sub)
    schools["transit_commute"] = schools["cd"].map(commute)
    schools = schools.merge(directory_access(), on="dbn", how="left")
    schools = schools.merge(cd[["cd", "district", "cd_name", "borough", "housing_distress_index"]], on="cd", how="inner")
    bus = pd.read_csv(ROOT / "studies" / "01_bus_delays_absence" / "schools_with_bus_incidents.csv",
                      usecols=["dbn", "am_incidents", "swd_share"])
    schools = schools.merge(bus, on="dbn", how="left")
    schools["eni_10"] = schools["eni_2122"] * 10
    schools["sth_10"] = schools["sth_students"] / schools["sth_total_students"] * 10
    schools["subway_10"] = schools["subway_access"] / 10             # per 10 points
    schools["commute_10"] = schools["transit_commute"] / 10
    schools["log_lines"] = np.log2(1 + schools["subway_lines"])      # per doubling of (1 + lines)
    schools["log_routes"] = np.log2(1 + schools["bus_routes"])
    return schools, cd


def fit(formula: str, d: pd.DataFrame, weight: str):
    return smf.wls(formula, d, weights=d[weight]).fit(cov_type="cluster", cov_kwds={"groups": d["cd"].astype(int)})


def term(m, name: str) -> dict:
    lo, hi = m.conf_int().loc[name]
    return {"coef": round(float(m.params[name]), 4), "ci95": [round(float(lo), 4), round(float(hi), 4)],
            "p": round(float(m.pvalues[name]), 4), "n": int(m.nobs), "r2": round(float(m.rsquared), 3)}


def main() -> dict:
    schools, cd = load()
    k8 = schools.dropna(subset=["chronic_absence_ems", "eni_2122", "subway_access", "transit_commute"])
    k8 = k8[k8["n_chronic_ems"] > 0].copy()
    y, H, W = "chronic_absence_ems ~ ", "housing_distress_index", "n_chronic_ems"

    # --- 1. The main models, with and without transit
    sth = k8.dropna(subset=["sth_10"])
    transit = " + subway_10 + commute_10"
    pairs = {
        "housing_alone": (f"{H}", k8, H),
        "housing_given_poverty": (f"{H} + eni_10", k8, H),
        "temporary_housing_given_poverty": ("eni_10 + sth_10", sth, "sth_10"),
    }
    main_models = {name: {"without_transit": term(fit(y + rhs, d, W), t),
                          "with_transit": term(fit(y + rhs + transit, d, W), t),
                          "with_transit_and_borough": term(fit(y + rhs + transit + " + C(borough)", d, W), t)}
                   for name, (rhs, d, t) in pairs.items()}

    # --- 2. Transit itself, given poverty
    own = {
        "subway_access_per_10pts": term(fit(y + "eni_10 + subway_10", k8, W), "subway_10"),
        "subway_access_per_10pts_borough": term(fit(y + "eni_10 + subway_10 + C(borough)", k8, W), "subway_10"),
        "transit_commute_per_10pts": term(fit(y + "eni_10 + commute_10", k8, W), "commute_10"),
        "transit_commute_per_10pts_borough": term(fit(y + "eni_10 + commute_10 + C(borough)", k8, W), "commute_10"),
    }
    ms = k8.dropna(subset=["subway_lines"])
    hs = schools.dropna(subset=["chronic_absence_hs", "eni_2122", "subway_lines"])
    hs = hs[hs["n_chronic_hs"] > 0].copy()
    school_level = {}
    for name, d, out, w in (("middle_grades", ms, "chronic_absence_ems", W),
                            ("high_schools", hs, "chronic_absence_hs", "n_chronic_hs")):
        for tag, extra in (("", ""), ("_borough", " + C(borough)")):
            m = fit(f"{out} ~ eni_10 + log_lines + log_routes{extra}", d, w)
            school_level[name + tag] = {"subway_lines_per_doubling": term(m, "log_lines"),
                                        "bus_routes_per_doubling": term(m, "log_routes")}
        school_level[name]["share_with_no_subway"] = round(float((d["subway_lines"] == 0).mean()), 3)
        school_level[name]["median_lines"] = float(d["subway_lines"].median())

    # --- 3. Do the unexplained district gaps shrink?
    agg = k8.groupby("cd").apply(lambda g: pd.Series({
        "subway_access": np.average(g["subway_access"], weights=g[W]),
        "transit_commute": g["transit_commute"].iloc[0]}), include_groups=False).reset_index()
    dist = cd.merge(agg, on="cd")
    base = smf.ols("chronic_absence_ems ~ eni_2122", dist).fit()
    plus = smf.ols("chronic_absence_ems ~ eni_2122 + subway_access + transit_commute", dist).fit()
    dist["gap_poverty"], dist["gap_poverty_transit"] = base.resid, plus.resid
    cols = ["cd", "district", "cd_name", "borough", "eni_2122", "chronic_absence_ems", "subway_access",
            "transit_commute", "gap_poverty", "gap_poverty_transit"]
    dist = dist[cols].sort_values("gap_poverty", ascending=False)
    rho = {f"{a}_vs_{b}": [round(float(v), 3) for v in stats.spearmanr(dist[a], dist[b])]
           for a in ("subway_access", "transit_commute") for b in ("gap_poverty", "eni_2122")}

    # --- 4. The Rockaways, with every transport measure at once (extends Study 1)
    r = k8.dropna(subset=["swd_share", "am_incidents"]).copy()
    r["rockaways"] = (r["cd"] == 414).astype(int)
    r["swd_10"] = r["swd_share"] * 10
    r["log_am"] = np.log1p(r["am_incidents"] / r[W] * 100)
    rock = {"poverty_and_disability": term(fit(y + "eni_10 + swd_10 + rockaways", r, W), "rockaways"),
            "plus_school_bus": term(fit(y + "eni_10 + swd_10 + log_am + rockaways", r, W), "rockaways"),
            "plus_school_bus_and_transit": term(fit(y + "eni_10 + swd_10 + log_am" + transit + " + rockaways", r, W), "rockaways")}
    rk = dist[dist["cd"] == 414].iloc[0]

    results = {
        "n_schools_k8": int(len(k8)), "n_schools_middle": int(len(ms)), "n_schools_high": int(len(hs)),
        "main_models": main_models, "transit_given_poverty": own, "school_level": school_level,
        "district_spearman": rho,
        "district_r2": {"poverty": round(base.rsquared, 3), "poverty_and_transit": round(plus.rsquared, 3)},
        "mean_gap_top5": {"poverty": round(float(dist.head(5)["gap_poverty"].mean()), 4),
                              "poverty_and_transit": round(float(dist.head(5)["gap_poverty_transit"].mean()), 4)},
        "district_gaps_top8": dist.head(8).round(4).to_dict(orient="records"),
        "rockaways": {"subway_access": round(float(rk["subway_access"]), 1),
                      "transit_commute": round(float(rk["transit_commute"]), 1),
                      "city_median_subway_access": round(float(dist["subway_access"].median()), 1),
                      "city_median_transit_commute": round(float(dist["transit_commute"].median()), 1),
                      "gap_models": rock},
    }
    (HERE / "results.json").write_text(json.dumps(results, indent=2, default=float))
    dist.round(4).to_csv(HERE / "district_transit.csv", index=False)
    chart(dist, main_models)
    print(json.dumps(results, indent=1, default=float))
    return results


def chart(dist: pd.DataFrame, models: dict) -> None:
    fig, (a, b) = plt.subplots(1, 2, figsize=(12.5, 5), gridspec_kw={"width_ratios": [1.05, 1], "wspace": 0.42})
    labels = {"housing_alone": "Housing distress alone\n(per 1 SD)",
              "housing_given_poverty": "Housing distress, given\nschool poverty (per 1 SD)",
              "temporary_housing_given_poverty": "Students in temporary housing,\ngiven school poverty (per 10 pts)"}
    for i, key in enumerate(labels):
        for off, tag, color, lab in ((0.13, "without_transit", BLUE, "Original model"),
                                     (-0.13, "with_transit", ORANGE, "Transit added")):
            t = models[key][tag]
            yy = 2 - i + off
            a.plot([v * 100 for v in t["ci95"]], [yy, yy], color=color, lw=2.2)
            a.plot(t["coef"] * 100, yy, "o", color=color, ms=7, label=lab if i == 0 else None)
            a.text(t["ci95"][1] * 100 + 0.25, yy, f"{t['coef'] * 100:+.1f}", va="center", fontsize=8.5, color=INK)
    a.axvline(0, color=INK_2, lw=1)
    a.set_yticks([2, 1, 0], labels.values(), fontsize=9)
    a.set_ylim(-0.6, 2.6)
    a.set_xlabel("Points of K-8 chronic absence (95% CI)")
    a.set_title("Main results, before and after adding transit", loc="left", fontweight="bold", fontsize=11)
    a.legend(frameon=False, fontsize=8.5, loc="lower right")

    top = dist.head(8).iloc[::-1]
    yy = np.arange(len(top))
    b.hlines(yy, top["gap_poverty"] * 100, top["gap_poverty_transit"] * 100, color="#c9c9c9", lw=2)
    b.plot(top["gap_poverty"] * 100, yy, "o", color=BLUE, ms=7, label="Given poverty")
    b.plot(top["gap_poverty_transit"] * 100, yy, "o", color=ORANGE, ms=7, label="Given poverty + transit")
    b.set_yticks(yy, [n.split(",")[0] for n in top["cd_name"]], fontsize=9)
    b.set_xlim(0, None)
    b.set_xlabel("Points of absence above expected")
    b.set_title("Districts with the most unexplained absence", loc="left", fontweight="bold", fontsize=11)
    b.legend(frameon=False, fontsize=8.5, loc="center left")
    for ax in (a, b):
        ax.grid(axis="x", color=GRID); ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    fig.savefig(HERE / "transit_and_absence.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
