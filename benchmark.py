"""Time every version on the same data and print a Markdown table.

    python benchmark.py                 # 100,000 orders, 2,000 customers
    python benchmark.py 400000 5000
"""
import os
import platform
import sys
import time

from report import v0_baseline, v1_lookup, v2_numpy, v3_parallel
from report.data import make_data


def best_of(fn, repeats):
    best, result = float("inf"), None
    for _ in range(repeats):
        start = time.perf_counter()
        result = fn()
        best = min(best, time.perf_counter() - start)
    return best, result


def main():
    n_orders = int(sys.argv[1]) if len(sys.argv) > 1 else 100_000
    n_customers = int(sys.argv[2]) if len(sys.argv) > 2 else 2_000
    customers, orders = make_data(n_orders, n_customers)
    arrays = v2_numpy.to_arrays(customers, orders)

    rows = [
        ("v0 baseline: list scan per order", lambda: v0_baseline.build_report(customers, orders), 1),
        ("v1 dictionary lookup", lambda: v1_lookup.build_report(customers, orders), 5),
        ("v3 v1 on 4 processes", lambda: v3_parallel.build_report(customers, orders, workers=4), 3),
        ("v2 NumPy, including converting the rows", lambda: v2_numpy.build_report(customers, orders), 5),
        ("v2 NumPy, data already in arrays", lambda: v2_numpy.build_report_from_arrays(*arrays), 5),
    ]
    print(f"{n_orders:,} orders, {n_customers:,} customers. Python {platform.python_version()}, "
          f"{platform.machine()}, {os.cpu_count()} cores. Best of several runs.\n")
    print("| Version | Time | Speed-up |")
    print("|---|---:|---:|")
    base_time = expected = None
    for label, fn, repeats in rows:
        seconds, result = best_of(fn, repeats)
        if base_time is None:
            base_time, expected = seconds, result
        assert result == expected, f"{label} gave a different report"
        shown = f"{seconds:.2f} s" if seconds >= 1 else f"{seconds * 1000:.1f} ms"
        print(f"| {label} | {shown} | {base_time / seconds:,.0f}x |")
    print("\nEvery version produced an identical report.")


if __name__ == "__main__":
    main()
