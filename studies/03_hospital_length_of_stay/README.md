# Study 3 — Hospital length of stay in NYC

## Summary

| | |
|---|---|
| **Question** | How long do patients stay in NYC hospitals, which hospitals run consistently longer or shorter than their case mix predicts, and do stays differ by race, ethnicity or payer for the same condition and severity? |
| **Data** | NYS SPARCS de-identified inpatient discharges, **2024** (Health Data NY): 2,196,737 stays statewide, 996,124 in New York City hospitals, **898,983** after excluding newborns |
| **Method** | (1) Predict length of stay with gradient boosting vs. the standard benchmark (median stay for the same APR-DRG × severity), plus a classifier for "extended stays" (above the 75th percentile for the case type). (2) **Hospital benchmarking:** observed ÷ expected days, against 48 general hospitals, flagging only hospitals outside normal hospital-to-hospital variation. (3) **Equity:** observed ÷ expected days by race, ethnicity and payer, citywide and within the same hospital |
| **Result** | The same kind of patient stays very different lengths of time depending on the hospital: from **24% shorter** than expected (both NYU Langone general hospitals) to **32% longer** (Kings County). The 11 **public hospitals** run **15% longer** than expected as a group, other general hospitals **3% shorter**, and four of the five longest are public. No general hospital falls outside normal variation. **Black patients' stays run 6.2% longer** than their case mix predicts, but **2.8%** longer than other patients at the same hospital, so over half of that gap is about *which* hospital they're treated in. |
| **Takeaway** | Where a patient is treated moves length of stay more than race or payer does. The useful question for the public system is what keeps patients in bed after they could leave, such as waiting for a safe place to go. This data can't answer that, but it shows where to look. |

![Hospital length of stay vs benchmark](results/hospital_funnel.png)

## Details

**Hospitals** (general hospitals only; observed ÷ expected days):

| Longest | O/E | | Shortest | O/E |
|---|---|---|---|---|
| Kings County (public) | 1.32 | | NYU Langone Hospital-Brooklyn | 0.76 |
| University Hospital of Brooklyn (state) | 1.31 | | NYU Langone Hospitals | 0.76 |
| South Brooklyn Health (public) | 1.30 | | Lenox Hill | 0.78 |
| Bellevue (public) | 1.29 | | Mount Sinai Beth Israel | 0.83 |
| Elmhurst (public) | 1.24 | | Cohen Children's | 0.84 |

Not every public hospital runs long: Lincoln (0.92) and Queens Hospital (0.95) are below expected.

**Equity** (observed ÷ expected days, 1.00 = as case mix predicts):

| Group | Citywide | Compared with others at the same hospital |
|---|---|---|
| Black patients | 1.062 | 1.028 |
| White patients | 0.966 | 0.991 |
| Other race | 0.990 | 0.986 |
| Hispanic patients | 0.976 | 0.980 |
| Medicaid | 1.035 | 1.019 |
| Medicare | 1.022 | 1.018 |
| Private insurance | 0.908 | 0.924 |

**Prediction.** Stays average 6.3 days with a median of 3. The model's average error is 3.22
days, vs 3.43 for the simple benchmark (6% better), and it ranks extended stays with an AUC
of 0.72. The model predicts log days, so it underpredicts the longest stays. It's a modest
gain, and case type and severity do most of the work.

## Run it

1. Go to [health.data.ny.gov](https://health.data.ny.gov) and search **"Hospital Inpatient Discharges (SPARCS De-Identified)"**.
2. Open the most recent year and choose **Export → CSV** (2.2 million rows and just under 1 GB for 2024).
3. From the repo root:

```bash
pip install -r requirements.txt
python studies/03_hospital_length_of_stay/run.py --data path/to/Hospital_Inpatient_Discharges.csv
```

Outputs go to `studies/03_hospital_length_of_stay/results/`: `results.json`,
`hospital_oe.csv` (every NYC hospital's observed/expected ratio and limits) and
`hospital_funnel.png`. The raw file isn't committed.

Column names are matched flexibly across SPARCS years (e.g. CCS vs. CCSR diagnosis
codes). If a required column is missing, the script stops and lists what it found.

## Two methodology bugs the synthetic test caught

The synthetic data (`make_synthetic.py`) has **known** effects, so it shows whether the
method is right, not just whether the code runs:

1. **Median vs. mean for "expected."** Using the median length of stay for each case
   type as "expected" made *every* hospital and *every* racial group look ~15% long,
   because stays are right-skewed (mean > median). Observed/expected ratios now use
   the mean; the median is kept only as the prediction baseline, where it's the right
   choice.
2. **Multiple comparisons.** Testing 43 hospitals at 95% falsely flagged 7 normal ones.
   Hospital benchmarking now uses 99.8% funnel limits, the usual standard when many
   providers are compared at once, and flags only the 3 planted hospitals.

`tests/test_studies.py` reruns this check on every push.

## Two more problems only the real data showed

3. **Chance-only limits flag everyone.** With thousands of stays per hospital, sampling error is
   tiny, and 43 of 48 general hospitals differed from average "beyond chance". The limits now
   include ordinary hospital-to-hospital variation (an overdispersion-adjusted funnel,
   Spiegelhalter 2005; `src/benchmark.py`). Ten specialty sites, such as Calvary (long-stay
   cancer care), are scored but kept out of the benchmark. This change was made after seeing the
   first real run, and the planted-outlier test still passes.
4. **Too many case types for the model.** The real file has over 300 case types and the model accepts
   255 categories per feature, so case type and diagnosis are now encoded by their average stay in the training data.

## Caveats

- **APR-DRG and severity are assigned at discharge**, so this describes stays rather
  than predicting them at admission. An admission-time model would use the admitting
  diagnosis instead.
- **Observed/expected doesn't measure quality.** A long stay can mean sicker patients
  than the codes capture, or slow discharge because patients have nowhere safe to go,
  which links back to the housing findings in this repo.
- **De-identification** removes some detail (e.g. 3-digit ZIPs, top-coded stays at 120+ days).

## Files

- `run.py`: loads SPARCS, models, benchmarks hospitals, runs the equity checks, draws the funnel plot
- `make_synthetic.py`: SPARCS-shaped test data with planted effects
