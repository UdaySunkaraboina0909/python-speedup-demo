"""Version 0: the slow original. Correct, readable, and quadratic.

For every order it scans the whole customer list to find the customer's region.
"""
from .data import DISCOUNT_PERCENT, nearest_rank_p95


def find_region(customers, customer_id):
    for cid, region in customers:
        if cid == customer_id:
            return region
    raise KeyError(customer_id)


def build_report(customers, orders):
    totals_by_region = {}
    for customer_id, quantity, unit_price, code in orders:
        region = find_region(customers, customer_id)
        total = quantity * unit_price * (100 - DISCOUNT_PERCENT[code]) // 100
        totals_by_region.setdefault(region, []).append(total)

    report = {}
    for region, totals in totals_by_region.items():
        totals.sort()
        report[region] = {"orders": len(totals), "revenue_cents": sum(totals), "p95_cents": nearest_rank_p95(totals)}
    return report
