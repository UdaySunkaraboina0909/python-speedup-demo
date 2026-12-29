"""Version 3: version 1 split across CPU cores with multiprocessing.

Included to measure, not because it is expected to win. Each worker has to be sent its
share of the rows and send its results back, and that copying is not free.
"""
from concurrent.futures import ProcessPoolExecutor

from .data import DISCOUNT_PERCENT, nearest_rank_p95


def _totals_for_chunk(args):
    region_of, orders = args
    out = {}
    for customer_id, quantity, unit_price, code in orders:
        total = quantity * unit_price * (100 - DISCOUNT_PERCENT[code]) // 100
        out.setdefault(region_of[customer_id], []).append(total)
    return out


def build_report(customers, orders, workers: int = 4):
    region_of = dict(customers)
    size = -(-len(orders) // workers)
    chunks = [(region_of, orders[i:i + size]) for i in range(0, len(orders), size)]

    totals_by_region = {}
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for part in pool.map(_totals_for_chunk, chunks):
            for region, totals in part.items():
                totals_by_region.setdefault(region, []).extend(totals)

    report = {}
    for region, totals in totals_by_region.items():
        totals.sort()
        report[region] = {"orders": len(totals), "revenue_cents": sum(totals), "p95_cents": nearest_rank_p95(totals)}
    return report
