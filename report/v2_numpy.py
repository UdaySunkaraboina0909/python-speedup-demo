"""Version 2: the arithmetic moved out of the Python loop and into NumPy arrays."""
import numpy as np

from .data import DISCOUNT_PERCENT, REGIONS, nearest_rank_p95


def to_arrays(customers, orders):
    """Convert the row data to arrays. Timed separately in the benchmark: a real job
    would load arrays straight from a file or database rather than convert Python tuples."""
    region_index = {name: i for i, name in enumerate(REGIONS)}
    region_of = np.empty(len(customers), dtype=np.int64)
    for cid, region in customers:
        region_of[cid] = region_index[region]

    codes = list(DISCOUNT_PERCENT)
    code_index = {name: i for i, name in enumerate(codes)}
    customer_id = np.fromiter((o[0] for o in orders), dtype=np.int64, count=len(orders))
    quantity = np.fromiter((o[1] for o in orders), dtype=np.int64, count=len(orders))
    unit_price = np.fromiter((o[2] for o in orders), dtype=np.int64, count=len(orders))
    code = np.fromiter((code_index[o[3]] for o in orders), dtype=np.int64, count=len(orders))
    percent = np.array([DISCOUNT_PERCENT[c] for c in codes], dtype=np.int64)
    return region_of, customer_id, quantity, unit_price, code, percent


def build_report_from_arrays(region_of, customer_id, quantity, unit_price, code, percent):
    totals = quantity * unit_price * (100 - percent[code]) // 100   # one pass, in C
    region = region_of[customer_id]                                  # the lookup, for every order at once

    order = np.lexsort((totals, region))      # sort by region, then by total within a region
    region, totals = region[order], totals[order]
    counts = np.bincount(region, minlength=len(REGIONS))
    ends = np.cumsum(counts)

    report = {}
    for i, name in enumerate(REGIONS):
        if counts[i] == 0:
            continue
        chunk = totals[ends[i] - counts[i]:ends[i]]
        report[name] = {"orders": int(counts[i]), "revenue_cents": int(chunk.sum()), "p95_cents": nearest_rank_p95(chunk)}
    return report


def build_report(customers, orders):
    return build_report_from_arrays(*to_arrays(customers, orders))
