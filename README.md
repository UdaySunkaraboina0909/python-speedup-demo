# Making a slow Python job fast: a worked example

A sales report that takes 13.8 seconds, made to run in 77 milliseconds by changing one line, and in 49 milliseconds with NumPy. Every step is measured, and a test proves each faster version gives exactly the same answer as the slow one.

This is a personal demo project. It is not client or employer work, and the data is generated.

## The job

For 400,000 orders and 5,000 customers, report per region: the number of orders, the revenue, and the 95th-percentile order value.

## Results

Measured on an Apple Silicon laptop (10 cores), Python 3.12. Best of several runs.

| Version | 100,000 orders | 400,000 orders | Speed-up at 400,000 |
|---|---:|---:|---:|
| v0 baseline: scans the customer list for every order | 1.20 s | 13.83 s | 1x |
| v1 dictionary lookup | 16.8 ms | 76.7 ms | 180x |
| v3 v1 split across 4 processes | 127.8 ms | 176.3 ms | 78x |
| v2 NumPy, including converting the rows to arrays | 19.9 ms | 87.2 ms | 159x |
| v2 NumPy, data already in arrays | 10.5 ms | 48.8 ms | 284x |

Your numbers will differ. Run `python benchmark.py` to get your own.

## What the numbers say

**1. Measure first.** The profiler put 95% of the run time in one function:

```
ncalls  tottime  filename:lineno(function)
 20000    0.219  v0_baseline.py:8(find_region)
     1    0.007  v0_baseline.py:15(build_report)
```

`find_region` walks the customer list once per order. The work grows with orders times customers, which is why four times the orders and 2.5 times the customers took 11.5 times as long.

**2. The biggest win was the smallest change.** Version 1 builds a dictionary once and looks customers up in it. One line of setup, 180 times faster. No new library, nothing to deploy.

**3. NumPy helped less than you might expect.** Once the lookup was fixed, moving the arithmetic into NumPy gained another 1.6 times, and only when the data is already in arrays. Converting Python rows into arrays first costs about as much as it saves. NumPy pays off when data arrives as arrays (from a file, a database driver, or another array library), not when it has to be converted row by row.

**4. More processes made it slower.** Running version 1 on four processes took 2.3 times as long as running it on one. Each worker has to be sent its share of the rows and send results back, and for work this cheap per row, the copying costs more than the computing. Parallelism is worth it when each item is expensive, not when there are merely many of them.

The order of work that follows from this: profile, fix the algorithm, then consider vectorising, and reach for more cores last.

## Proving the fast versions are right

Money is held as whole cents and the percentile uses the nearest-rank rule, so there is no floating-point rounding and every version must match the baseline exactly, not approximately.

`tests/test_versions_agree.py` checks that:

- each faster version returns a report identical to the baseline's
- all four versions get a small hand-calculated example right
- the NumPy version matches on several other random data sets
- no order is dropped or counted twice

The benchmark also refuses to print a timing for any version whose report differs.

## Run it

```bash
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m pytest -q
.venv/bin/python profile_baseline.py
.venv/bin/python benchmark.py
.venv/bin/python benchmark.py 400000 5000
```

## Files

| File | What it is |
|---|---|
| `report/data.py` | Seeded data generator and the percentile rule |
| `report/v0_baseline.py` | The slow original |
| `report/v1_lookup.py` | Dictionary lookup |
| `report/v2_numpy.py` | NumPy arrays |
| `report/v3_parallel.py` | Version 1 on several processes |
| `profile_baseline.py` | Profiles the slow version |
| `benchmark.py` | Times every version and checks the results match |
| `.github/workflows/ci.yml` | Runs the tests and a small benchmark on every push |

## Limits

- One machine, one data shape. The ranking of versions can change with different data, for example when each row needs heavy computation.
- The data is synthetic and uniform. Real data is skewed, and skew can matter.
- No GPU version. It would need a GPU to measure honestly, and this was written on a laptop without one that CuPy supports.
