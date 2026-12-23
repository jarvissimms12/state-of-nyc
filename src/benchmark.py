"""Hospital benchmarking shared by Studies 3 and 8.

A plain funnel plot asks "is this hospital different from average by more than
chance?" With 10,000+ stays per hospital, chance is tiny and almost every real
hospital fails, so the flag says nothing. Real hospitals also differ for
ordinary reasons (staffing, layout, accounting, unmeasured case mix). The
usual fix is an overdispersion-adjusted funnel (Spiegelhalter 2005): estimate how much
hospitals normally vary, add that to the sampling error, and flag only those
outside the wider limits.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

Z = 3.09            # 99.8% limits
GENERAL_MIN = 0.5   # a general hospital treats at least half of the city's case types

# The 11 acute-care hospitals of NYC Health + Hospitals, the city's public system,
# by SPARCS permanent facility ID
PUBLIC = {"001438": "Bellevue", "001626": "Elmhurst", "001445": "Harlem", "001165": "Jacobi",
          "001301": "Kings County", "001172": "Lincoln", "001454": "Metropolitan",
          "001186": "North Central Bronx", "001633": "Queens Hospital", "001294": "South Brooklyn Health",
          "001692": "Woodhull"}


def short_name(name: str) -> str:
    """Chart label: 'NYU LANGONE HOSPITAL-BROOKLYN' -> 'NYU Langone Hospital-Brooklyn'."""
    out = name.title().replace("Nyu", "NYU").replace("Bronxcare", "BronxCare").replace(" Of ", " of ")
    return out.replace(" - Downtown Campus", "").replace(" Hospital Center", " Hospital").replace(" Medical Center", " Med Ctr")


def general_hospitals(df: pd.DataFrame, by: str = "facility_id", case: str = "drg") -> set:
    """Hospitals treating a broad range of case types. Specialty sites (orthopedic,
    eye and ear, hospice, long-term acute, single-service units) aren't fair peers."""
    breadth = df.groupby(by)[case].nunique() / df[case].nunique()
    return set(breadth[breadth >= GENERAL_MIN].index)


def ratio_table(df: pd.DataFrame, value: str, expected: str, by: str, min_n: int = 200) -> pd.DataFrame:
    """Observed / expected totals per group, with the sampling error of the ratio."""
    d = df.assign(_diff=df[value] - df[expected])
    g = d.groupby(by)
    t = pd.DataFrame({"stays": g.size(), "observed": g[value].sum(), "expected": g[expected].sum(),
                      "sd": g["_diff"].std(ddof=1)})
    t = t[t["stays"] >= min_n].copy()
    t["ratio"] = t["observed"] / t["expected"]
    t["se"] = t["sd"] * np.sqrt(t["stays"]) / t["expected"]
    return t


def between_sd(ratio: pd.Series, se: pd.Series) -> float:
    """Typical hospital-to-hospital SD beyond chance. Uses the median absolute
    deviation, so a few extreme hospitals can't widen the limits and hide themselves."""
    mad = 1.4826 * float(np.median(np.abs(ratio - np.median(ratio))))
    return float(np.sqrt(max(mad ** 2 - float(np.median(se)) ** 2, 0.0)))


def flag(t: pd.DataFrame, tau: float, z: float = Z) -> pd.DataFrame:
    """'above'/'below' only when outside limits that include normal variation."""
    half = z * np.sqrt(t["se"] ** 2 + tau ** 2)
    t = t.assign(ci_low=t["ratio"] - z * t["se"], ci_high=t["ratio"] + z * t["se"])
    t["beyond_chance"] = (t["ci_low"] > 1) | (t["ci_high"] < 1)
    t["flag"] = np.where(t["ratio"] - half > 1, "above", np.where(t["ratio"] + half < 1, "below", "within"))
    return t


def benchmark_two_pass(df: pd.DataFrame, value: str, cell: str = "cell", by: str = "facility_id",
                       min_n: int = 200) -> tuple[pd.Series, pd.DataFrame, dict]:
    """Expected value per stay from its case type's average at general hospitals.

    Pass 1 finds outlier hospitals; pass 2 rebuilds the averages without them, so
    a few extreme hospitals don't drag the city average toward themselves."""
    general = general_hospitals(df, by)
    peers = df[df[by].isin(general)]

    def expected(ref: pd.DataFrame) -> pd.Series:
        overall = df.groupby(cell)[value].mean()
        return df[cell].map(ref.groupby(cell)[value].mean()).fillna(df[cell].map(overall))

    def score(exp: pd.Series) -> tuple[pd.DataFrame, float]:
        t = ratio_table(df.assign(_e=exp), value, "_e", by, min_n)
        g = t[t.index.isin(general)]
        tau = between_sd(g["ratio"], g["se"])
        return flag(t, tau), tau

    first, _ = score(expected(peers))
    outliers = set(first.index[(first["flag"] != "within") & first.index.isin(general)])
    exp = expected(peers[~peers[by].isin(outliers)])
    table, tau = score(exp)
    table["specialty"] = ~table.index.isin(general)
    info = {"general_hospitals": int((~table["specialty"]).sum()), "specialty_hospitals": int(table["specialty"].sum()),
            "excluded_from_benchmark": len(outliers), "typical_between_hospital_sd": round(tau, 3)}
    return exp, table, info
