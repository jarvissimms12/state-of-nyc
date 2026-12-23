# Study 8 — What NYC hospitals charge vs. what care costs them

## Summary

| | |
|---|---|
| **Question** | How much do NYC hospitals mark up their list prices over the cost of care, and which hospitals spend more than their patient mix explains? |
| **Data** | NYS SPARCS de-identified inpatient discharges: every stay has **Total Charges** (the hospital's billed list price) and **Total Costs** (SPARCS's estimate of what providing the stay cost, from each hospital's cost reports). Filtered to the New York City health service area, newborns excluded. |
| **Method** | (1) **Markup** = total charges ÷ total costs, per hospital and per payer. (2) **Case-mix-adjusted cost index**: a hospital's costs ÷ what the same APR-DRG × severity mix costs at general hospitals, flagged only outside normal hospital-to-hospital variation. (3) The same index for charges. The benchmark is built in **two passes** so outlier hospitals don't distort it. |
| **Result** | In 2024, NYC hospitals billed **$3.31 for every $1.00** of estimated cost. Among 48 general hospitals the markup runs from **0.6 to 5.8**, and the highest are Mount Sinai Brooklyn (5.8), LIJ Forest Hills (5.6) and LIJ Medical Center (5.3). The 11 **public hospitals** mark up far less (**1.94 vs 3.62**) but report costs **16% above** the benchmark for the same case mix, vs about 1% above for the others. Two hospitals fall outside normal variation on cost, University Hospital of Brooklyn (2.5× the benchmark) and BronxCare (2.2×), and both look like **reporting differences worth checking** before reading them as inefficiency. |
| **Takeaway** | Charges are list prices that few patients pay, so markup mostly tells you about a hospital's price list, and high markup doesn't mean high cost: the two move in opposite directions here (ρ = −0.44). The cost index is the efficiency signal, but only as good as each hospital's cost report. |

![Markup vs cost index](results/charges_vs_costs.png)

## Details

**898,983** NYC stays in 2024 after excluding newborns; 897,662 are in case types with at least
20 stays and are used in the index.

**BronxCare's charges are below its costs** (markup 0.6). A list price under cost is implausible
for a whole hospital, so its cost figures, and the 2.2 index built on them, should be treated as
unreliable. University Hospital of Brooklyn also combines a very low markup (1.2) with a very
high index. Both were left out when building the benchmark.

**By payer.** Markup is similar for private insurance (3.5) and Medicare (3.5) and lower for
Medicaid (3.0). These are simple totals, so they also reflect which hospitals each group uses. Costs for the same case mix run 10% above benchmark for Medicaid stays, 2% for Medicare and
about even for private insurance.

## Run it

```bash
python studies/08_hospital_charges_costs/run.py --data path/to/Hospital_Inpatient_Discharges.csv
```

Outputs in `results/`: `results.json`, `hospital_charges_costs.csv` (each hospital's
markup, cost index with limits, charge index) and `charges_vs_costs.png`.

## A methodology bug the synthetic test caught first

With a one-pass benchmark, the planted expensive hospitals (about a tenth of all stays) pulled
the citywide average cost up, so **5 normal hospitals** were flagged as cheaper than
expected (index 0.93–0.95). The two-pass benchmark flags outliers, rebuilds the
average from everyone else, then scores all hospitals. That cut the false flags to
1 of 40, which is what 99.8% limits should allow. `tests/test_studies.py` reruns the
check.

## What the real data changed

The first real run flagged **50 of 58 hospitals** as outliers, leaving 8 to define "normal", so its
index was discarded. The limits now include ordinary hospital-to-hospital variation, and specialty
hospitals are kept out of the benchmark (`src/benchmark.py`, shared with Study 3). The
planted-outlier test still passes.

## Caveats

- **Costs are estimates.** SPARCS derives them from charges and each hospital's
  cost-to-charge ratios in its cost reports, so markup partly reflects how those
  reports are prepared.
- **Charges aren't prices paid.** Insurers pay negotiated rates and Medicaid and
  Medicare pay set rates. For what hospitals actually receive, see hospital
  price-transparency files.
- **Case mix is APR-DRG × severity.** Teaching hospitals and trauma centers may
  treat sicker patients within the same group, which pushes their cost index up.

## Files

- `run.py`: loads SPARCS, computes markups and adjusted indices, writes results and chart
- Synthetic test data: `../03_hospital_length_of_stay/make_synthetic.py`
