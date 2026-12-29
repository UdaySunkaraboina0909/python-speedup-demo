"""Step one of any speed-up: measure where the time goes before changing anything."""
import cProfile
import pstats

from report import v0_baseline
from report.data import make_data

if __name__ == "__main__":
    data = make_data(n_orders=20_000, n_customers=2_000)
    profiler = cProfile.Profile()
    profiler.enable()
    v0_baseline.build_report(*data)
    profiler.disable()
    pstats.Stats(profiler).strip_dirs().sort_stats("tottime").print_stats(5)
