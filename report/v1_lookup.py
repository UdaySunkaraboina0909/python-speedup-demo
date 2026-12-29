"""Version 1: same code, one change. Build a dictionary once instead of scanning a list per order.

This is the fix the profiler pointed at: find_region was nearly all of the run time.
"""
from .data import DISCOUNT_PERCENT, nearest_rank_p95


def build_report(customers, orders):
    region_of = dict(customers)
    totals_by_region = {}
    for customer_id, quantity, unit_price, code in orders:
        total = quantity * unit_price * (100 - DISCOUNT_PERCENT[code]) // 100
        totals_by_region.setdefault(region_of[customer_id], []).append(total)

    report = {}
    for region, totals in totals_by_region.items():
        totals.sort()
        report[region] = {"orders": len(totals), "revenue_cents": sum(totals), "p95_cents": nearest_rank_p95(totals)}
    return report
