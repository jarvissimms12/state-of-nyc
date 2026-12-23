"""Offline tests for the follow-up studies (no network)."""
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
STUDIES = ROOT / "studies"


def load(path):
    spec = importlib.util.spec_from_file_location(path.stem + "_mod", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---- Study 1: bus school codes -> DBN keys
@pytest.mark.parametrize("code,key", [("15879", ("15", "879")), ("15K879", ("15", "879")),
                                      ("C522", None), ("", None), ("0768", None)])
def test_bus_school_key(code, key):
    bus = load(STUDIES / "01_bus_delays_absence" / "run.py")
    assert bus.school_key(code) == key


def test_bus_incident_serving_two_schools_counts_for_both():
    bus = load(STUDIES / "01_bus_delays_absence" / "run.py")
    inc = pd.DataFrame({"busbreakdown_id": [1], "schools_serviced": ["28402,28600"]})
    rows = bus.explode_schools(inc)
    assert sorted(rows["key"]) == [("28", "402"), ("28", "600")]


# ---- Study 2: no look-ahead, disrupted years excluded
def test_early_warning_excludes_pandemic_transitions():
    ew = load(STUDIES / "02_absence_early_warning" / "run.py")
    rows = pd.DataFrame({"year": [2017, 2018, 2019, 2020, 2021, 2022],
                         "rate_next": [0.2] * 6})
    kept = ew.usable(rows, range(2015, 2024))["year"].tolist()
    assert kept == [2017, 2021, 2022]          # 2018->19, 2019->20, 2020->21 dropped


def test_precision_at_top_fraction():
    ew = load(STUDIES / "02_absence_early_warning" / "run.py")
    import numpy as np
    y = np.array([1, 0, 0, 0, 0, 0, 0, 0, 0, 1])
    s = np.arange(10, dtype=float)              # highest score = last item (a positive)
    assert ew.precision_at(y, s, 0.10) == 1.0


# ---- Study 3: pipeline recovers planted hospital effects on synthetic SPARCS data
def test_hospital_pipeline_finds_planted_outliers(tmp_path):
    d = STUDIES / "03_hospital_length_of_stay"
    csv = tmp_path / "syn.csv"
    subprocess.run([sys.executable, str(d / "make_synthetic.py"), str(csv), "60000"], check=True)
    los = load(d / "run.py")
    res = los.main(str(csv), str(tmp_path / "out"))
    h = pd.read_csv(tmp_path / "out" / "hospital_oe.csv")
    flagged = dict(zip(h.loc[h["flag"] != "as expected", "facility_id"], h.loc[h["flag"] != "as expected", "flag"]))
    assert flagged.get("H_LONG_1") == "longer than expected"
    assert flagged.get("H_LONG_2") == "longer than expected"
    assert flagged.get("H_SHORT") == "shorter than expected"
    assert len(flagged) <= 4                    # at most one false flag among 40 normal hospitals
    race = res["equity"]["race"]["risk_adjusted_oe"]
    assert all(abs(r["oe_ratio"] - 1) < 0.05 for r in race)   # no effect was planted


# ---- committed study outputs are internally consistent
@pytest.mark.parametrize("study,key", [("01_bus_delays_absence", "n_schools_model"),
                                       ("02_absence_early_warning", "rows"),
                                       ("04_shelter_and_schools", "daily_range")])
def test_study_results_exist(study, key):
    p = STUDIES / study / "results.json"
    if not p.exists():
        pytest.skip("run the study first")
    assert key in json.loads(p.read_text())


# ---- Studies 8 and 9 (SPARCS modules): recover planted effects on synthetic data
@pytest.fixture(scope="module")
def synthetic_sparcs(tmp_path_factory):
    d = tmp_path_factory.mktemp("sparcs")
    csv = d / "syn.csv"
    subprocess.run([sys.executable, str(STUDIES / "03_hospital_length_of_stay" / "make_synthetic.py"),
                    str(csv), "80000"], check=True)
    return csv


def test_charges_costs_finds_planted_markup_and_cost_outlier(synthetic_sparcs, tmp_path):
    mod = load(STUDIES / "08_hospital_charges_costs" / "run.py")
    mod.main(str(synthetic_sparcs), str(tmp_path))
    h = pd.read_csv(tmp_path / "hospital_charges_costs.csv").set_index("facility_id")
    assert h["markup"].idxmax() == "H_MARKUP"
    assert h.loc["H_MARKUP", "markup"] / h["markup"].median() > 1.8          # planted 2x
    assert h.loc["H_COSTLY", "cost_flag"] == "above"                          # planted +40% cost
    normal = h[~h.index.str.startswith("H_")]
    assert (normal["cost_flag"] != "within").sum() <= 2                       # few false flags


def test_pediatric_seizure_module_recovers_bronx_effect(synthetic_sparcs, tmp_path):
    mod = load(STUDIES / "09_child_seizures_environment" / "seizures_sparcs.py")
    res = mod.main(str(synthetic_sparcs), str(tmp_path))
    share = {r["borough"]: r["seizure_share_of_pediatric_stays"] for r in res["by_borough"]}
    assert share["Bronx"] > 1.6 * max(v for b, v in share.items() if b != "Bronx")   # planted 2x
    assert "110" not in mod.ZIP3_BOROUGH                                       # Nassau excluded


def test_neighborhood_point_assignment():
    mod = load(STUDIES / "09_child_seizures_environment" / "run.py")
    from shapely.geometry import box
    import numpy as np
    polys = [(1, box(0, 0, 1, 1)), (2, box(1, 0, 2, 1))]
    got = mod.assign(np.array([0.5, 1.5, 5.0, np.nan]), np.array([0.5, 0.5, 5.0, 0.5]), polys)
    assert got.tolist() == [1, 2, 0, 0]


def test_job_id_existence_bound():
    mod = load(STUDIES / "05_city_job_postings" / "run.py")
    df = pd.DataFrame({
        "job_id": ["100", "200", "150"],
        "posting_date": pd.to_datetime(["2026-03-10", "2026-03-15", "2026-11-20"]),
        "process_date": pd.to_datetime(["2026-11-24"] * 3),
    })
    bound = mod.created_by_bound(df)
    # job 150 is re-dated Nov 20, but job 200 was posted in March, so 150 existed by end of March
    assert bound.iloc[2] <= pd.Timestamp("2026-03-31")


# ---- Study 10: transit access parsing
transit = importlib.import_module("studies.10_transit_and_absence.run")


@pytest.mark.parametrize("text,lines", [
    ("F to East Broadway; J, M, Z to Delancey St-Essex St", {"F", "J", "M", "Z"}),
    ("A/C/E to 14th St; 1 train to 18th St", {"A", "C", "E", "1"}),
    ("SIR to Annadale", {"SIR"}),
    ("7 to 74 St; E to Roosevelt Ave", {"7", "E"}),       # station numbers are not lines
    ("R, W, 1, 4, 5", {"R", "W", "1", "4", "5"}),
    ("N/A", set()), (None, set()),
])
def test_parse_subway_lines(text, lines):
    assert transit.parse_subway(text) == lines


def test_parse_bus_routes_merges_select_bus_service():
    assert transit.parse_bus("M15, M15-SBS, M60 SBS, BxM1, N/A") == {"M15", "M60", "BXM1"}


def test_transit_study_reproduces_main_models_before_adding_transit():
    main = json.loads((STUDIES.parent / "docs" / "results.json").read_text())["school_models"]
    study = json.loads((STUDIES / "10_transit_and_absence" / "results.json").read_text())["main_models"]
    assert study["housing_given_poverty"]["without_transit"]["coef"] == pytest.approx(
        main["housing_plus_eni"]["housing_coef_per_sd"], abs=0.002)
    assert study["temporary_housing_given_poverty"]["without_transit"]["coef"] == pytest.approx(
        main["temporary_housing"]["sth_coef_per_10pts"], abs=0.002)


# ---- Real SPARCS files: things the synthetic data didn't have
def test_seizure_module_reads_2024_file_format(synthetic_sparcs, tmp_path):
    """The 2024 release renamed the ZIP column and writes ages as 0-17, not 0 to 17."""
    df = pd.read_csv(synthetic_sparcs, dtype=str).rename(columns={"Zip Code - 3 digits": "Zip Code"})
    df["Age Group"] = df["Age Group"].str.replace(" to ", "-")
    df.to_csv(tmp_path / "new.csv", index=False)
    mod = load(STUDIES / "09_child_seizures_environment" / "seizures_sparcs.py")
    old = mod.main(str(synthetic_sparcs), str(tmp_path / "a"))
    new = mod.main(str(tmp_path / "new.csv"), str(tmp_path / "b"))
    assert new["nyc_pediatric_seizure_stays"] == old["nyc_pediatric_seizure_stays"] > 0


def test_length_of_stay_encoder_handles_more_than_255_codes():
    los = load(STUDIES / "03_hospital_length_of_stay" / "run.py")
    n = 4000
    train = pd.DataFrame({c: "x" for c in los.FEATURES}, index=range(n))
    train["drg"] = [str(i % 400) for i in range(n)]
    train["los"] = 3
    X = los.encode(train, los.fit_encoder(train))
    assert X["drg"].notna().all() and X.shape == (n, len(los.FEATURES))


def test_funnel_limits_widen_with_real_hospital_variation():
    import numpy as np
    from src.benchmark import between_sd, flag
    from scipy.stats import norm
    ordinary = norm.ppf((np.arange(40) + 0.5) / 40, 1, 0.15)          # 40 hospitals that vary normally
    t = pd.DataFrame({"ratio": np.r_[ordinary, 2.2], "se": 0.01})
    tau = between_sd(t["ratio"], t["se"])
    out = flag(t, tau)
    assert 0.10 < tau < 0.20
    assert out["beyond_chance"].mean() > 0.7                 # chance-only limits flag nearly everyone
    assert out["flag"].tolist()[-1] == "above" and (out["flag"] != "within").sum() == 1


def test_dashboard_hides_relative_images_and_markers():
    """Study summaries render inside the app, where README-relative images are broken links."""
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=90).run()
    assert not at.exception
    text = "\n".join(m.value for m in at.markdown)
    assert "![" not in text and "<!--live" not in text
