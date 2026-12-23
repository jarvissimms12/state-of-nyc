# Study 9 — Children's seizures and their environment

> **How this study is designed, and why.** No public dataset follows an individual
> child's seizures to their apartment, wall paint or school; that's protected health
> information. So this study works in two parts. **Part A (real data, done)** maps
> children's environmental exposure to lead (the best-documented environmental cause
> of seizures) alongside building age, lead-paint hazards and school outcomes for all
> 42 NYC health neighborhoods. **Part B (real data, done)** measures pediatric seizure hospitalizations by borough from the state's
> SPARCS discharge file. Both parts describe neighborhood patterns, **not causes for
> any individual child**.
>
> **Medical context.** At very high blood levels, lead causes lead encephalopathy, which
> can include seizures. At the much lower levels seen in NYC children today it's
> linked mainly to learning, attention and behavior problems. Most childhood seizures
> have other causes, such as fevers (febrile seizures), epilepsy, infections and head
> injuries. Anyone worried about a specific child should talk to a pediatrician.

## Summary

| | |
|---|---|
| **Question** | Where are NYC children most exposed to lead (old paint, old buildings, lead hazards), how does that line up with their schools, and where are pediatric seizure hospitalizations highest? |
| **Data** | Part A: elevated blood lead in children under 6, 2005–2025 (NYC Health Department); **3.7 million homes** in PLUTO tax lots by year built; **20,442 HPD lead-paint hazard violations** in FY2025 (peeling or deteriorated lead paint); poverty (ACS 2019-23); K-8 chronic absence 2024-25 and students-with-disabilities share. Everything is placed in the 42 Health Department neighborhoods by coordinates. Part B: 48,904 hospital stays by NYC children ages 0–17 in 2024 (SPARCS) |
| **Method** | Neighborhood correlations and a joint model of child lead rates on old housing, lead-paint violations and poverty. Part B: seizure-related stays (diagnosis group mentioning seizure, epilepsy or convulsion) by borough of residence, with length of stay, severity, payer and race/ethnicity |
| **Result (Part A)** | Childhood lead poisoning fell **more than 90%**: from 120 per 1,000 children tested in 2005 (**37,344 children**) to 10.1 in 2025 (**2,229 children**), though most of that drop came before 2019. Averaged over 2023–2025, rates are highest in **Greenpoint (24.1 per 1,000)**, Borough Park (18.2), Port Richmond (17.0), Southwest Queens (16.3) and East New York (15.0), and lowest in Bayside–Little Neck (2.2). Neighborhoods with more lead-paint violations per older home (ρ = 0.48, p = 0.001), more pre-1950 housing (ρ = 0.42) and more poverty (ρ = 0.44) have higher rates, and **they also have more chronically absent K-8 students (ρ = 0.52, p < 0.001)**. Building age alone predicts little: Bayside is 71% pre-1960 homes and has the city's lowest rate. |
| **Result (Part B)** | NYC children had **3,168 hospital stays for epilepsy or convulsions** in 2024, **6.5%** of all their stays. The share is highest on Staten Island (8.4%) and lowest in the Bronx (5.5%), and it **doesn't follow lead exposure** at the borough level. Fewer than half (**44%**) came through the emergency department, vs 74% of other pediatric stays, and 41% were elective admissions. |
| **Takeaway** | Old buildings matter where their paint is **failing**, which is what HPD's lead-hazard violations capture. Because 63% of NYC homes are in pre-1960 buildings, building age by itself isn't a useful screen. The highest-lead neighborhoods are also where schools struggle most with attendance, which fits lead's known effects on learning but can't separate lead from poverty at this scale. |

![Childhood lead trend and lead vs old housing](lead_exposure.png)

## Part A details

**Highest childhood lead rates, 2023–2025 average** (children under 6 with blood lead 5+ µg/dL per
1,000 tested):

| Neighborhood | Rate | Children tested per year | Homes pre-1960 | Lead-paint violations per 1,000 older homes | Poverty |
|---|---|---|---|---|---|
| Greenpoint | **24.1** | 3,700 | 54% | 1.7 | 17% |
| Borough Park | 18.2 | 12,400 | 80% | 10.1 | 22% |
| Port Richmond | 17.0 | 2,100 | 54% | 3.7 | 17% |
| Southwest Queens | 16.3 | 8,800 | 79% | 3.8 | 11% |
| East New York | 15.0 | 7,400 | 60% | 6.5 | 23% |
| West Queens | 14.4 | 14,700 | 65% | 7.6 | 14% |

**Why a three-year average.** The first version of this study used 2024 alone. When the 2025 data came
out, Greenpoint fell from 29.5 to 17.4 and the ranking reshuffled, because each neighborhood
has only a few dozen cases a year. The averaged rates are steadier, and the links with violations,
poverty and absence hold in every year from 2021 to 2025.

Greenpoint stands out: it has the highest rate with relatively few lead-paint
violations. The Health Department has documented non-paint lead sources in NYC
(some imported spices, cosmetics, ceramics and health remedies; see NYC Open Data
`da9u-wz3r`). A gap like this is where those, or unreported paint hazards, would be
worth investigating.

**Joint model** (42 neighborhoods, robust errors): pre-1960 share, poverty and
lead-paint violations together explain only 13% of the variation, and none is
individually significant. They overlap heavily, and 42 neighborhoods is a small sample.
The individual correlations above are the more informative result.

**Lead-hazard violations.** HPD order numbers 616, 617 and 624: paint that tested
positive for lead or is presumed lead (pre-1960 buildings, under NYC Local Law 1) and is
peeling or on a deteriorated surface. Paperwork violations (618, 619, 622, 623) are
excluded.

## Part B — pediatric seizure hospitalizations

| Borough | Seizure stays | Share of children's stays (95% CI) | Average days | Lead rate, 2024 (per 1,000 tested) |
|---|---|---|---|---|
| Staten Island | 228 | **8.4%** (7.4–9.4) | 2.1 | 9.2 |
| Manhattan | 502 | 7.2% (6.6–7.9) | 2.0 | 5.9 |
| Brooklyn | 925 | 6.7% (6.3–7.2) | 2.2 | 12.0 |
| Queens | 783 | 6.4% (5.9–6.8) | 2.1 | 10.0 |
| Bronx | 730 | **5.5%** (5.1–5.9) | 2.6 | 10.0 |

**Read the share carefully.** It's a share of hospital stays, not of children. A borough where
children are hospitalized more often for other reasons, such as asthma (Study 7), will show a
lower seizure share even with the same number of seizures. So the Bronx's low figure doesn't
mean fewer children there have seizures.

**No sign of a lead link, and none expected here.** Brooklyn has the highest lead rate and a middling
seizure share; Manhattan has the lowest lead rate and the second-highest share. Five boroughs
can't test the question, and lead at today's levels isn't a common cause of seizures.

**Many stays look planned.** 41% were elective admissions. That would fit scheduled monitoring
of children already known to have epilepsy, but the file doesn't give the reason for a stay.

### Run it

`seizures_sparcs.py` uses the same SPARCS file as Studies 3 and 8:

```bash
python studies/09_child_seizures_environment/seizures_sparcs.py --data path/to/Hospital_Inpatient_Discharges.csv
```

It keeps NYC children (ages 0–17, newborn admissions excluded, residence from the
3-digit ZIP), flags stays whose principal diagnosis group mentions seizure, epilepsy
or convulsion, and reports for each borough: seizure stays, their share of all
pediatric stays, length of stay, ER admission share, Medicaid share, and the borough's
child lead rate from Part A, plus breakdowns by race, ethnicity and payer. Results
go to `results_sparcs/`.

**Verified on synthetic data** where Bronx children were given twice the seizure share:
the module reports 8.0% in the Bronx vs about 4% elsewhere, and correctly excludes
ZIP prefix 110 (mostly Nassau County). `tests/test_studies.py` reruns this check.

The 2024 file renamed the ZIP column and changed the age labels (`0-17`, not `0 to 17`);
both formats are now handled and tested. Groups with under 11 seizure stays aren't reported.

**Limits of the public file.** No patient ID, so repeat admissions of one child
can't be linked; location is only the 3-digit ZIP (about a borough); and the diagnosis
group doesn't say what caused a seizure. Borough-level patterns are as far as public
data can go. Anything finer needs SPARCS limited or identifiable data, which requires
an approved research application to the state.

## Files

- `run.py`: Part A (real data): lead, housing, violations, schools by neighborhood; chart
- `seizures_sparcs.py`: Part B: pediatric seizure stays by borough from SPARCS
- `results.json`, `neighborhood_lead_profile.csv`

```bash
python build.py                                            # once, from the repo root
python studies/09_child_seizures_environment/run.py
```
