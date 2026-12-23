# State of NYC: Housing, Schools & City Jobs by Community District

[![tests](https://github.com/jarvissimms12/state-of-nyc/actions/workflows/tests.yml/badge.svg)](https://github.com/jarvissimms12/state-of-nyc/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/python-3.12-blue)
![SQL](https://img.shields.io/badge/SQL-SQLite-lightgrey)
[![Streamlit](https://img.shields.io/badge/dashboard-live-FF4B4B)](https://state-of-nyc-7bzfujnuyxjxzj794sulse.streamlit.app/)
![Data](https://img.shields.io/badge/data-NYC%20Open%20Data-green)

How housing conditions, public schools and city-government hiring line up across
NYC's 59 community districts, built from public data. Every
district measure covers the same twelve months: **fiscal year 2025 (July 2024 – June 2025),
which is also the 2024-25 school year.**

### [Open the live dashboard](https://state-of-nyc-7bzfujnuyxjxzj794sulse.streamlit.app/)

**Author:** Jarvis Simms · MS Data Science, NYIT · [LinkedIn](https://www.linkedin.com/in/jarvis-simms-846062136/) · [GitHub](https://github.com/jarvissimms12)

## Summary

| | |
|---|---|
| **Question** | Do NYC's worst housing conditions line up with school chronic absence and with where the city is hiring? |
| **Data** | FY2025 NYC Open Data for all 59 community districts: <!--live:heat_total-->294,478<!--/live--> heat/hot-water complaints, <!--live:hpd_total-->898,620<!--/live--> HPD violations, <!--live:evictions_total-->17,132<!--/live--> evictions, PLUTO housing units; 2024-25 School Quality Reports for 1,680 schools; <!--live:jobs_open-->1,484<!--/live--> live Jobs NYC postings; FY2025 citywide payroll; 2.2M New York State hospital discharges (SPARCS 2024) for the hospital studies |
| **Method** | Server-side SoQL aggregation → SQLite → housing distress index (z-scored log rates) → school-level weighted regressions with district-clustered errors → Streamlit dashboard; 10 follow-up studies; 65 tests; monthly auto-refresh |
| **Result** | The 10 most-distressed districts hold 14% of homes but **43%** of Class C violations. District housing distress tracks K-8 chronic absence (ρ = 0.65), but once school poverty is controlled it adds nothing (p = 0.71). A school's share of students in temporary housing does: **+3.4 pts** of chronic absence per 10 pts (p = 0.03). City job postings run **<!--live:rate_manhattan-->6.8<!--/live--> per 10k homes** in Manhattan vs **<!--live:rate_bronx-->2.5<!--/live-->** in the Bronx. |
| **Takeaway** | The housing–school link runs through students' own housing instability, not neighborhood building conditions, and city hiring is concentrated away from the districts under the most strain. |

| | |
|---|---|
| ![Housing distress index map](docs/map_housing_distress.png) | ![Chronic absence map](docs/map_chronic_absence.png) |

## Key findings

**1. Housing distress is concentrated, and it's in the Bronx.** The 10 most-distressed
districts hold **14%** of the city's homes but **43%** of its Class C ("immediately
hazardous") HPD violations. Seven of the ten are in the Bronx, and **75%** of Bronx
homes sit in the city's top quartile for housing distress. Per 1,000 homes, the
Bronx logged **180** heat/hot-water complaints and **198** Class C violations in
FY2025, against **18** and **25** on Staten Island.

**2. Those districts have more chronically absent students.** Across districts,
the housing distress index and K-8 chronic absence move together (Spearman
ρ = **0.65**). Citywide, **30.0%** of K-8 students were chronically absent
(missed 10%+ of school days) in 2024-25; in East Tremont/Belmont (Bronx CD 6) it
was **39.8%**.

![Housing vs. chronic absence](docs/housing_vs_absence.png)

**3. But the link runs through students, not buildings.** School-level models
(1,287 elementary and middle schools, standard errors clustered by district):

| Predictor of a school's chronic absence | Effect | 95% CI | p |
|---|---|---|---|
| Neighborhood housing distress, alone (per 1 SD) | +5.2 pts | +3.9 to +6.4 | <0.001 |
| Neighborhood housing distress, *controlling for school Economic Need Index* | −0.4 pts | −2.6 to +1.8 | 0.71 |
| School's share of students in temporary housing (per 10 pts), *controlling for ENI* | **+3.4 pts** | +0.4 to +6.4 | 0.03 |

Once a school's poverty level is known, the condition of the surrounding buildings
predicts nothing more. What still predicts absence is how many of the school's
**own students are homeless or doubled up** (2020-21 count, 1,044 schools). For
policy, that points toward students in temporary housing more than toward
neighborhood code enforcement.

**4. Some districts have far more absence than poverty explains.** Compared with what
their schools' economic need predicts, K-8 chronic absence runs **+12 points** high
in the Rockaways (Queens CD 14), **+11** in Bedford-Stuyvesant (Brooklyn CD 3),
**+9** in Jamaica/St. Albans (Queens CD 12) and **+8** in East Harlem and Brownsville.
Something beyond poverty is at work there. Follow-up studies tested three candidates, and
none explains the pattern: [school buses](studies/01_bus_delays_absence/),
[shelter placements](studies/04_shelter_and_schools/) and
[transit access](studies/10_transit_and_absence/).

**5. City hiring isn't where the housing strain is.** Of <!--live:jobs_open-->1,484<!--/live--> open Jobs NYC
postings (snapshot <!--live:jobs_date-->Dec 22, 2026<!--/live-->; **<!--live:jobs_resolved-->90.8%<!--/live-->** resolved to a work borough), Manhattan
has **<!--live:rate_manhattan-->6.8<!--/live--> postings per 10,000 homes** and Queens <!--live:rate_queens-->5.0<!--/live-->, against **<!--live:rate_bronx-->2.5<!--/live--> in the Bronx**
and <!--live:rate_brooklyn-->0.7<!--/live--> in Brooklyn. The median posted salary is **<!--live:salary_bronx-->$85,000<!--/live-->** in the Bronx
and **<!--live:salary_manhattan-->$84,868<!--/live-->** in Manhattan.

![Boroughs: housing distress and city job postings](docs/boroughs_housing_jobs.png)

**Data-quality finding:** the Citywide Payroll dataset codes **100% of the
~96,000 DOE teachers and ~25,000 paraprofessionals** to Manhattan. Its
"work location borough" reflects administrative coding, not where people work,
so this project uses payroll only for headcount and pay, never for geography.

## Follow-up studies

Each study picks up a question the main analysis left open. Every one has its own README with a summary, method, results and caveats.

| Study | Question | Result |
|---|---|---|
| [1. School bus disruptions](studies/01_bus_delays_absence/) | Do bus breakdowns and delays explain the Rockaways' unexplained absence? | Bus disruption is linked to absence citywide (25th→75th percentile ≈ **+4 pts**, p < 0.001), and the Rockaways get **75% more** morning incidents per student with **66-minute** average delays (vs 44). But buses explain only **0.3 of the Rockaways' 10.7-point** gap. |
| [2. Absence early warning](studies/02_absence_early_warning/) | Can we flag schools whose chronic absence will rise next year? | Levels are very persistent (model error 3.83 pts vs 3.93 for "same as last year"), but the top 10% riskiest schools rose 5+ pts at **17.2%, 2.2× the base rate** on a held-out year. K-8 chronic absence: 18.5% (2015-16) → **35.2%** peak (2021-22) → 30.0% (2024-25). |
| [3. Hospital length of stay](studies/03_hospital_length_of_stay/) | Which NYC hospitals run long or short for their case mix, and do stays differ by race or payer? | **899k NYC stays, 2024.** For the same case mix, stays run from **24% shorter** (NYU Langone) to **32% longer** (Kings County) than expected; public hospitals **+15%** as a group. Black patients' stays run 6.2% longer, but 2.8% within the same hospital, so over half the gap is about where they're treated. |
| [4. Shelter and schools](studies/04_shelter_and_schools/) | How has the shelter population changed, and do districts hosting families show more unexplained absence? | DHS census **~58k (2019) → 89,558 peak (Dec 2023) → <!--live:shelter_now-->82,262<!--/live--> now**; families-with-children shelter population **+57%** since FY2019. Jamaica and Brownsville host the most families **and** have absence well above prediction, but across all districts the link is weak (ρ = 0.15). |
| [5. City job postings](studies/05_city_job_postings/) | How long do city government jobs stay open? | Posting dates say a median of **<!--live:s5_posted-->22<!--/live--> days**, but **<!--live:s5_reposted-->28%<!--/live--> of postings are re-posts**. Using job-ID order, the median job has been open **<!--live:s5_pipeline-->43<!--/live-->+ days** and <!--live:s5_90plus-->18%<!--/live--> **90+ days**; <!--live:s5_top_agency-->Department for the Aging<!--/live--> **<!--live:s5_top_days-->84.5<!--/live-->+**. Monthly snapshots now build real time-to-fill. |
| [6. 311 response equity](studies/06_311_response_equity/) | Do poorer neighborhoods wait longer for the same fix? | Citywide **+7.6% longer per 10 pts of poverty** (p = 0.006), but it's a **borough** gap (Manhattan fast, Bronx slow) that vanishes within boroughs. Clearest for DEP water complaints and DOT street conditions; none for HPD housing complaints. 1.28M requests. |
| [7. Asthma and housing](studies/07_asthma_and_housing/) | Why do some neighborhoods send far more children to the ER for asthma? | Child asthma ER rates vary **21-fold** (20 → 438 per 10k). HPD **mold, roach and rodent violations** track them closely (ρ = 0.74): **+86% per SD** in a joint model, where poverty adds nothing and PM2.5 adds +25%. Asthma also tracks chronic absence. |
| [8. Hospital charges vs costs](studies/08_hospital_charges_costs/) | How much do NYC hospitals mark up, and who spends more for the same patients? | Hospitals billed **$3.31 per $1 of cost** in 2024, from 0.6 to 5.8 by hospital. Public hospitals mark up less (**1.9 vs 3.6**) but report costs 16% above benchmark. Two extreme cost figures look like reporting differences, not inefficiency. |
| [9. Children's seizures and environment](studies/09_child_seizures_environment/) | Where are children most exposed to lead (the main environmental cause of seizures), and how does it line up with schools? | Child lead poisoning fell **more than 90%** since 2005 (37,344 → 2,229 children), mostly before 2019. Highest in **Greenpoint**, Borough Park and Port Richmond (2023–25 average). It tracks lead-paint violations (ρ = 0.48) and **K-8 chronic absence (ρ = 0.52)**. Seizures were **6.5%** of NYC children's hospital stays in 2024, with no borough link to lead. |
| [10. Transit access](studies/10_transit_and_absence/) | Does transit access change the main results or explain the high-absence districts? | **No.** Finding 3 holds with transit added: temporary housing still predicts absence (**+4.0 pts** per 10 pts, 95% CI 1.3–6.7) and neighborhood housing still doesn't. No transit measure predicts absence once poverty is controlled, even in high schools, and the Rockaways' gap stays at **+12 points**. |

## Interactive dashboard

**Live:** https://state-of-nyc-7bzfujnuyxjxzj794sulse.streamlit.app/

Or run it locally:

```bash
streamlit run app.py
```

Choropleth map with eight selectable measures, the housing–schools models, city
job postings filterable by borough, and a profile page for every district with
its schools. The app reads only files committed to this repo, so the
live version updates with each monthly refresh.

## Pipeline

```
NYC Open Data (SODA API)
  │   heavy aggregation runs server-side with SoQL GROUP BY:
  │   the 11M-row HPD violations and tens-of-millions-row 311 datasets are never downloaded
  ▼
etl/housing.py     311 heat complaints, HPD violations, evictions, PLUTO units   → by district
etl/schools.py     School Quality Reports 2024-25, ENI, temporary housing        → by school & district
etl/jobs.py        Jobs NYC postings (geocoded to borough), FY2025 payroll
etl/geography.py   district boundaries + names
  ▼
build.py           joins → data/processed/*.csv, state_of_nyc.db (SQLite), data_quality.json
  ▼
analysis/run_analysis.py   index, correlations, weighted models, figures → docs/
  ▼
app.py             Streamlit dashboard
```

```bash
pip install -r requirements.txt
python build.py                      # ~5-10 min, all public APIs, no key needed
python analysis/run_analysis.py      # models + figures
pytest -q                            # 65 offline tests
streamlit run app.py
```

Studies 3, 8 and 9B need the SPARCS file, a one-time manual download
([how to get it](studies/03_hospital_length_of_stay/README.md#run-it)), so the monthly refresh doesn't rerun them.

A GitHub Actions workflow (`refresh.yml`) re-pulls every source on the 2nd of each
month, reruns the analysis and tests, updates the live numbers in these READMEs
(`tools/sync_readmes.py`), and commits any changes. An optional
`SODA_APP_TOKEN` repository secret raises API rate limits.

## Decisions that change the answer

- **The chronic absence field is inverted.** In the School Quality Reports,
  `chronic_absent_*` is labeled "Percentage of Students with >90% Attendance". It is
  the share *not* chronically absent. Read as-is, the citywide rate would be 70%,
  not 30%. A test pins this down.
- **K-8, not all grades, for neighborhood comparisons.** High school students
  commute citywide, so a high school's location says little about where its students live.
- **Per residential unit, not per person.** Building conditions scale with homes;
  population would penalize districts with large households.
- **Log rates, then z-scores** for the index, so one skewed measure can't dominate
  (heat complaints range from 6 to 275 per 1,000 homes).
- **Job postings are geocoded conservatively.** Borough or neighborhood names come first,
  then an exact PLUTO tax-lot match (ties broken by building size), then a street name
  that exists in only one borough, then the Queens hyphenated-address rule.
  "100 Gold Street" exists in Brooklyn (8,000 sq ft) and Manhattan (656,000 sq ft,
  the city-owned office building HPD works from), so the Manhattan lot wins. The <!--live:jobs_unplaced-->137<!--/live--> postings these rules can't place are reported, not guessed.

Full sources, definitions and limitations: [docs/METHODS.md](docs/METHODS.md).
All counts dropped or unmatched at each step: [`data/processed/data_quality.json`](data/processed/data_quality.json).

## Limitations

Association, not causation; districts average ~60,000 homes. School Economic Need
Index (2021-22) and temporary-housing counts (2020-21) are the latest school-level
releases on NYC Open Data, so they lag the outcome year. Small temporary-housing
counts are suppressed. 311 complaints measure reporting as well as conditions. Job
postings cover city government only, as a point-in-time snapshot.

## How this fits with my other projects

| Repo | Role |
|---|---|
| **state-of-nyc** (this repo) | Citywide, district-level hub: housing ↔ schools ↔ jobs |
| [nyc-heat-anomalies](https://github.com/jarvissimms12/nyc-heat-anomalies) | Building-level drill-down: which buildings' heat complaints jumped far above their own history (empirical Bayes + FDR) |
| [nyc-talent-acquisition-analytics](https://github.com/jarvissimms12/nyc-talent-acquisition-analytics) | R/Shiny time-to-fill and EEO reporting workflow (simulated requisition data) |

Next steps: join the heat-anomalies building flags to this district profile; add
HPD litigation and ownership changes (ACRIS); replace the lagged school measures
when DOE publishes newer school-level files.

## Repository layout

```
state-of-nyc/
├── build.py                  # run all ETL, write processed tables
├── app.py                    # Streamlit dashboard
├── src/                      # config, SODA client, geography helpers
├── etl/                      # housing, schools, jobs, geography
├── analysis/run_analysis.py  # index, models, figures
├── studies/                  # follow-up studies 1-10, each with README, run.py, results
├── data/processed/           # committed outputs (CSV, GeoJSON, JSON)
├── docs/                     # figures, results.json, METHODS.md
├── tools/sync_readmes.py     # fills live numbers in the READMEs from results
├── tests/                    # offline tests
├── legacy/                   # first version of this repo (borough-level 311 pull)
└── .github/workflows/        # tests on push; monthly data refresh
```
