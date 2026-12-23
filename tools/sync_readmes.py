"""Keep the READMEs' live numbers in step with the results files.

Job postings and the shelter census change with every monthly refresh. Those
numbers sit between markers in the READMEs:

    <!--live:NAME-->value<!--/live-->

and this script fills them from the committed results. Fixed FY2025 findings
are plain text and are never touched.

    python tools/sync_readmes.py           # update the READMEs
    python tools/sync_readmes.py --check   # exit 1 if any README is stale
"""
from __future__ import annotations

import json
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STUDY4 = ROOT / "studies" / "04_shelter_and_schools"
STUDY5 = ROOT / "studies" / "05_city_job_postings"
READMES = [ROOT / "README.md", STUDY4 / "README.md", STUDY5 / "README.md"]
MARKER = re.compile(r"<!--live:([a-z0-9_]+)-->(.*?)<!--/live-->", re.S)

AGENCY_NAMES = {
    "ADMIN FOR CHILDREN'S SVCS": "Admin. for Children's Services",
    "DEPARTMENT FOR THE AGING": "Department for the Aging",
    "DEPT. OF HOMELESS SERVICES": "Homeless Services",
    "OFFICE OF THE MAYOR": "Office of the Mayor",
    "DISTRICT ATTORNEY-MANHATTAN": "Manhattan District Attorney",
    "HRA/DEPT OF SOCIAL SERVICES": "HRA / Social Services",
    "DEPT OF HEALTH/MENTAL HYGIENE": "Health & Mental Hygiene",
    "NYC HOUSING AUTHORITY": "NYC Housing Authority",
    "DEPARTMENT OF CORRECTION": "Correction",
    "POLICE DEPARTMENT": "Police",
    "DEPT OF PARKS & RECREATION": "Parks",
    "OFFICE OF MANAGEMENT & BUDGET": "Management & Budget",
    "DEPARTMENT OF FINANCE": "Finance",
}


def _day(iso: str) -> str:
    d = date.fromisoformat(iso[:10])
    return f"{d:%b} {d.day}, {d.year}"


def _month(iso: str) -> str:
    return f"{date.fromisoformat(iso[:10]):%b %Y}"


def _num(x: float) -> str:
    """41.0 -> '41', 32.5 -> '32.5'."""
    return f"{x:g}"


def _agency(name: str) -> str:
    return AGENCY_NAMES.get(name, name.title())


def live_values() -> dict[str, str]:
    main = json.loads((ROOT / "docs" / "results.json").read_text())
    s4 = json.loads((STUDY4 / "results.json").read_text())
    s5 = json.loads((STUDY5 / "results.json").read_text())
    jobs = main["jobs"]
    boro = {b["borough"]: b for b in main["boroughs"]}
    latest = s4["census_points"]["latest"]
    longest = s5["by_agency_longest"]
    top = longest[0]

    v = {
        "jobs_open": f"{jobs['unique_jobs']:,}",
        "jobs_date": _day(jobs["snapshot_date"]),
        "jobs_resolved": f"{jobs['resolved_share']:.1%}",
        "jobs_unplaced": f"{jobs['unique_jobs'] - jobs['resolved_jobs']:,}",
        "shelter_now": f"{latest['total']:,}",
        "shelter_children": f"{latest['children']:,}",
        "shelter_date": _day(latest["date"]),
        "shelter_daily_end": _month(s4["daily_range"][1]),
        "shelter_monthly_end": _month(s4["district_census_range"][1]),
        "s5_open": f"{s5['open_postings']:,}",
        "s5_positions": f"{s5['open_positions']:,}",
        "s5_date": _day(s5["snapshot_date"]),
        "s5_posted": _num(s5["median_days_since_posted"]),
        "s5_reposted": f"{s5['share_reposted']:.0%}",
        "s5_pipeline": _num(s5["median_days_in_pipeline_min"]),
        "s5_90plus": f"{s5['share_in_pipeline_90plus']:.0%}",
        "s5_top_agency": _agency(top["agency"]),
        "s5_top_days": _num(top["median_days_in_pipeline_min"]),
        "s5_top_reposted": f"{top['share_reposted']:.0%}",
        "s5_snapshots": str(s5["snapshots_available"]),
        "s5_closed": f"{s5['closed_postings_from_history']:,}",
    }
    housing = main["data_quality"]["housing"]
    for key in ("heat_total", "hpd_total", "evictions_total"):
        v[key] = f"{housing[key]:,}"
    for name, b in boro.items():
        key = name.lower().replace(" ", "_")
        v[f"rate_{key}"] = f"{b['postings_per_10k_units']:.1f}"
        v[f"salary_{key}"] = f"${b['median_salary']:,.0f}"

    rows = ["", "| Agency | Open postings | Median days since posted | Median days in pipeline (at least) | Re-posted |",
            "|---|---|---|---|---|"]
    rows += [f"| {_agency(a['agency'])} | {a['postings']} | {_num(a['median_days_since_posted'])} | "
             f"**{_num(a['median_days_in_pipeline_min'])}** | {a['share_reposted']:.0%} |" for a in longest[:7]]
    v["s5_agency_table"] = "\n".join(rows) + "\n"

    fast = sorted(s5["by_agency_shortest"], key=lambda a: a["median_days_in_pipeline_min"])
    v["s5_fastest"] = ", ".join(f"{_agency(a['agency'])} ({_num(a['median_days_in_pipeline_min'])})" for a in fast)
    cats = {c["category"]: c for c in s5["by_category"]}
    for key, cat in (("social", "Social Services"), ("health", "Health"),
                     ("finance", "Finance"), ("tech", "Technology")):
        v[f"s5_cat_{key}"] = _num(cats[cat]["median_days_in_pipeline_min"])
    v["s5_social_180"] = f"{cats['Social Services']['share_in_pipeline_180plus']:.0%}"
    bands = {b["salary_band"]: b for b in s5["by_salary_band"]}
    v["s5_low_pay"] = _num(bands["<$60k"]["median_days_in_pipeline_min"])
    v["s5_high_pay"] = _num(bands["$130k+"]["median_days_in_pipeline_min"])
    return v


def render(text: str, values: dict[str, str]) -> str:
    """Fill every marker. An unknown name raises KeyError rather than going stale."""
    return MARKER.sub(lambda m: f"<!--live:{m[1]}-->{values[m[1]]}<!--/live-->", text)


def main(check: bool = False) -> int:
    values, stale = live_values(), []
    for path in READMES:
        old = path.read_text(encoding="utf-8")
        new = render(old, values)
        if new != old:
            stale.append(str(path.relative_to(ROOT)))
            if not check:
                path.write_text(new, encoding="utf-8")
    print(("Stale: " if check else "Updated: ") + (", ".join(stale) or "none"))
    return int(check and bool(stale))


if __name__ == "__main__":
    sys.exit(main(check="--check" in sys.argv))
