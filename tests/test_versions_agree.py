"""A faster version is only an improvement if it gives the same answer."""
import pytest

from report import v0_baseline, v1_lookup, v2_numpy, v3_parallel
from report.data import make_data, nearest_rank_p95

FAST = [v1_lookup, v2_numpy, v3_parallel]


@pytest.fixture(scope="module")
def data():
    return make_data(n_orders=4_000, n_customers=300, seed=11)


@pytest.fixture(scope="module")
def expected(data):
    return v0_baseline.build_report(*data)


@pytest.mark.parametrize("version", FAST, ids=lambda m: m.__name__.split(".")[-1])
def test_matches_baseline_exactly(version, data, expected):
    assert version.build_report(*data) == expected


@pytest.mark.parametrize("version", [v0_baseline] + FAST, ids=lambda m: m.__name__.split(".")[-1])
def test_hand_checked_example(version):
    customers = [(0, "north"), (1, "south")]
    orders = [(0, 2, 1000, "NONE"), (0, 1, 1000, "WELCOME"), (1, 3, 999, "VIP")]
    assert version.build_report(customers, orders) == {
        "north": {"orders": 2, "revenue_cents": 2900, "p95_cents": 2000},
        "south": {"orders": 1, "revenue_cents": 2247, "p95_cents": 2247},
    }


@pytest.mark.parametrize("seed", [1, 2, 3])
def test_numpy_matches_on_other_data(seed):
    data = make_data(n_orders=2_500, n_customers=120, seed=seed)
    assert v2_numpy.build_report(*data) == v1_lookup.build_report(*data)


def test_every_order_is_counted(data, expected):
    assert sum(r["orders"] for r in expected.values()) == len(data[1])


def test_nearest_rank_p95():
    assert nearest_rank_p95(list(range(1, 101))) == 95
    assert nearest_rank_p95([5]) == 5
    assert nearest_rank_p95(list(range(1, 21))) == 19
