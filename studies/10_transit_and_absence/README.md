# Study 10 — Does transit access change the results?

## Summary

| | |
|---|---|
| **Question** | The main analysis named transit as one possible reason some districts have more chronic absence than poverty predicts. Does adding transit access change the main results, or explain those districts? |
| **Data** | Subway access by neighborhood (share of residents within ¼ mile of a station entrance, NYC Health Department, 2018); share of workers commuting by transit (ACS 2019-23); subway lines and bus routes listed near each school (2021 DOE middle and high school directories); the 2024-25 school outcomes from the main build |
| **Method** | Refit the three main school-level models with both neighborhood transit measures added, then again with borough effects; test school-level access separately for middle grades (456 schools) and high schools (412); recompute each district's unexplained gap; combine transit with Study 1's school-bus data for the Rockaways. Weighted by students, errors clustered by community district |
| **Result** | **The main results hold.** Neighborhood housing distress still adds nothing once school poverty is controlled (+0.7 pts, p = 0.64). The temporary-housing effect stays: **+4.0 pts** of chronic absence per 10 points (95% CI 1.3 to 6.7), vs +3.4 before. No transit measure predicts absence once poverty is controlled (all p > 0.4), including in high schools. The five largest district gaps average **9.6 points** with or without transit, and the Rockaways' stays at **about +12**. |
| **Takeaway** | Being close to a subway or bus isn't what separates high-absence districts from the rest. That rules out one explanation and points back to students' own housing instability. How long or reliable the trip is remains untested. |

![Main results before and after adding transit, and district gaps](transit_and_absence.png)

## Details

**Main models, before and after** (points of K-8 chronic absence, 95% CI):

| Predictor | Original | Transit added | Transit + borough effects |
|---|---|---|---|
| Housing distress alone (per 1 SD) | +5.1 (3.9 to 6.4) | +6.1 (3.7 to 8.6) | +7.1 (4.1 to 10.2) |
| Housing distress, given school poverty (per 1 SD) | −0.4 (−2.6 to 1.8) | +0.7 (−2.1 to 3.4) | +0.9 (−2.2 to 4.0) |
| Students in temporary housing, given school poverty (per 10 pts) | **+3.4** (0.4 to 6.4) | **+4.0** (1.3 to 6.7) | **+3.2** (0.9 to 5.4) |

The original column matches the main analysis except for one school (P.S./I.S. 217,
Roosevelt Island), whose location falls outside the neighborhood boundaries.

**Transit on its own, given poverty** (points of chronic absence):

| Measure | Effect | 95% CI | p |
|---|---|---|---|
| Residents near a subway, per 10 pts (K-8) | +0.1 | −0.6 to 0.8 | 0.74 |
| Workers commuting by transit, per 10 pts (K-8) | −0.6 | −2.6 to 1.3 | 0.53 |
| Subway lines near school, per doubling (middle grades) | −0.4 | −2.2 to 1.3 | 0.64 |
| Bus routes near school, per doubling (middle grades) | +0.8 | −1.9 to 3.5 | 0.58 |
| Subway lines near school, per doubling (high school) | +0.4 | −0.9 to 1.8 | 0.54 |
| Bus routes near school, per doubling (high school) | 0.0 | −1.9 to 1.9 | 1.00 |

High schools are the sharper test because their students commute citywide. Nothing shows up there either.

**The Rockaways.** Transit there really is thinner: 39% of residents live near a subway,
against 52% in the median district, and 32% of workers commute by transit against 46%.
But 14 districts have less subway access, and six of them have no gap at all. Study 1 measured the gap at +10.7 points
given poverty and disability. Adding school-bus disruptions gives +10.4, and adding transit
access too gives +10.3.

**High-absence districts aren't short on transit as a group.** Bedford-Stuyvesant (67% of
residents near a subway), Brownsville (62%) and East Harlem (61%) are all above the
median district. Across all 59 districts, subway access and the unexplained gap are unrelated
(Spearman ρ = 0.08, p = 0.57).

## Caveats

- **Access, not service.** These measures say how close transit is, not how long the trip
  takes, how often it runs or how reliable it is. Travel time from home to school is the
  test that would settle it, and I didn't find it in the city's open data.
- **"No effect found" has limits.** The intervals rule out large effects, not small ones. A
  doubling of nearby subway lines could still move middle-grade absence by up to about
  2 points either way.
- **Neighborhood and school measures differ.** Subway access describes residents of 42 broad
  neighborhoods in 2018. The directories describe the school's surroundings in 2021 and
  leave out most elementary schools.
- MTA station and ridership files (data.ny.gov) weren't reachable from the build
  environment. Station-level distance and delay data would be a good next version.

## Files

- `run.py`: builds the transit measures, refits the models, writes results and chart
- `results.json`: all numbers above
- `district_transit.csv`: transit access and unexplained absence for every district

```bash
python build.py                                       # once, from the repo root
python studies/01_bus_delays_absence/run.py           # school-bus data used for the Rockaways
python studies/10_transit_and_absence/run.py
```
