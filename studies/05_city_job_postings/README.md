# Study 5 — How long do NYC government jobs stay open?

## Summary

| | |
|---|---|
| **Question** | How long do City of New York job openings stay unfilled, and which agencies and roles struggle most to hire? |
| **Data** | Jobs NYC Postings (NYC Open Data `kpav-sd4t`): <!--live:s5_open-->1,365<!--/live--> open jobs, <!--live:s5_positions-->3,881<!--/live--> positions, snapshot of <!--live:s5_date-->Nov 30, 2026<!--/live--> |
| **Method** | Age of each open posting; a **lower bound on how long each job has really been open**, recovered from the order of job IDs; and a monthly snapshot history (`data/snapshots/`) that will measure true time-to-fill as postings close |
| **Result** | Posting dates make hiring look fast: the median open posting is **<!--live:s5_posted-->24<!--/live--> days** old, and nearly all are under 60. But **<!--live:s5_reposted-->29%<!--/live--> are re-posts** of jobs created at least a month earlier. By job ID, the median job has been open **at least <!--live:s5_pipeline-->35<!--/live--> days**, and **<!--live:s5_90plus-->26%<!--/live--> at least 90 days**. The longest-running agency is **<!--live:s5_top_agency-->Admin. for Children's Services<!--/live-->**: <!--live:s5_top_reposted-->88%<!--/live--> of its postings are re-posts, open a median of **<!--live:s5_top_days-->244<!--/live-->+ days**. Pay makes little difference: <!--live:s5_low_pay-->35<!--/live-->+ days for roles under $60k, <!--live:s5_high_pay-->34.5<!--/live-->+ for $130k+. |
| **Takeaway** | Re-posting resets the visible date, so posting age understates how hard roles are to fill. Tracking job IDs across monthly snapshots gives real time-to-fill on actual city postings, replacing the simulated hiring data in the talent-acquisition project. |

![Posting age vs time in pipeline by agency](postings_age_by_agency.png)

## Details

**Why posting dates mislead.** The feed shows postings dated within roughly the last
60 days. Older jobs come back with a new posting date but the same job ID. Job 595362
(an HRA case management supervisor) carries a posting date of Nov 23, 2026, yet job
774325, a much higher ID, was already posted on March 17, 2026, so 595362 has existed
since at least March.

**The job-ID bound.** IDs are assigned in sequence. If a job was posted on date *d*,
every job with a lower ID already existed on *d*. So for each month-end *m*, any job
with an ID at or below the highest ID posted by *m* existed by *m*. That gives each
job an "existed by" date and a minimum number of days it has been in the pipeline.
It's a **lower bound**: the real time is the same or longer. A job counts as a re-post
when that date is more than a month before its current posting date.

**By agency** (15+ open postings), longest-running at the top:

<!--live:s5_agency_table-->
| Agency | Open postings | Median days since posted | Median days in pipeline (at least) | Re-posted |
|---|---|---|---|---|
| Admin. for Children's Services | 16 | 12 | **244** | 88% |
| Department for the Aging | 22 | 15.5 | **122** | 64% |
| Homeless Services | 16 | 12.5 | **122** | 81% |
| Office of the Mayor | 66 | 28 | **61** | 48% |
| Manhattan District Attorney | 23 | 33 | **56** | 26% |
| HRA / Social Services | 74 | 38 | **55** | 34% |
| Health & Mental Hygiene | 251 | 26 | **48** | 38% |
<!--/live-->

Fastest, in median days: <!--live:s5_fastest-->Finance (10.5), Parks (13), Management & Budget (13), Police (13.5), Correction (21)<!--/live-->.

**By job category** (median days in pipeline, at least): social services <!--live:s5_cat_social-->58.5<!--/live-->,
health <!--live:s5_cat_health-->52.5<!--/live-->, technology <!--live:s5_cat_tech-->30.5<!--/live-->, finance <!--live:s5_cat_finance-->30<!--/live-->. In social services,
<!--live:s5_social_180-->21%<!--/live--> of postings have been open 180+ days.

**Correction (Dec 2026).** The first version of this study said lower-paid roles stay
open longest (47+ days under $60k vs 39+ for $130k+, Nov 24 snapshot). In the next
snapshot, six days later, the gap was gone (35 vs 34.5), so that claim was withdrawn. The
medians also move with the snapshot date, because the job-ID bound steps at month-ends:
the overall median went from 41 to 35 days between those two snapshots. Read
the agency ranking as more reliable than small differences in days.

## Time-to-fill, going forward

Each run saves `data/snapshots/job_postings_<date>.csv.gz`, and the monthly GitHub
Actions refresh runs this study. When a job ID disappears between snapshots it's
counted as closed, and its time open (last seen − posting date, plus the job-ID
bound) goes into `closed_postings.csv`. After a few months that's real time-to-fill
by agency and title, built entirely from public data.

So far: <!--live:s5_snapshots-->2<!--/live--> snapshots and <!--live:s5_closed-->210<!--/live--> closed postings. That's too short a window to
report time-to-fill, because it only catches postings that happened to close between snapshots.

**Caveats.** A closed posting may have been filled or cancelled; the feed doesn't say
which. Posting dates and IDs describe the public listing, not internal requisition
dates.

## Files

- `run.py`: fetches postings, saves the snapshot, computes ages and the job-ID bound, writes results and chart
- `results.json`, `postings_by_agency.csv`
- `../../data/snapshots/`: the growing monthly history

```bash
python studies/05_city_job_postings/run.py
```
