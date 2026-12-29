"""Synthetic input data. Seeded, so every run and every version sees the same rows."""
import random

REGIONS = ["north", "south", "east", "west", "central"]
DISCOUNT_PERCENT = {"NONE": 0, "WELCOME": 10, "BULK": 15, "VIP": 25}
_CODES = list(DISCOUNT_PERCENT)


def make_data(n_orders: int, n_customers: int, seed: int = 7):
    """Return (customers, orders).

    customers: list of (customer_id, region)
    orders:    list of (customer_id, quantity, unit_price_cents, discount_code)

    Money is whole cents, so every version must produce exactly the same numbers.
    """
    rng = random.Random(seed)
    customers = [(cid, rng.choice(REGIONS)) for cid in range(n_customers)]
    rng.shuffle(customers)  # real tables are rarely sorted by the key you need
    orders = [
        (rng.randrange(n_customers), rng.randint(1, 12), rng.randint(199, 49_999), rng.choice(_CODES))
        for _ in range(n_orders)
    ]
    return customers, orders


def nearest_rank_p95(sorted_values) -> int:
    """95th percentile by the nearest-rank rule: no interpolation, so no rounding differences."""
    n = len(sorted_values)
    return int(sorted_values[(95 * n + 99) // 100 - 1])
