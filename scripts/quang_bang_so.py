#!/usr/bin/env python3
"""Summarize the 4-CPU P01/P04 CSV with sample SD (n-1), median and range."""
import argparse
import csv
from itertools import product
from pathlib import Path
import statistics as st
import sys

COLUMNS = ("test", "config", "phase", "cpus", "metric", "unit", "n_pass", "n_total",
           "mean", "sd_sample", "median", "min", "max")


def aggregate(rows):
    for test, config, phase in product(("P01", "P04"), ("B0", "C0"), ("cold", "warm")):
        group = [r for r in rows if (r["test"], r["config"], r["phase"], r["cpus"]) ==
                 (test, config, phase, "4")]
        if not group or len({r["repeat"] for r in group}) != len(group):
            raise ValueError(f"empty or duplicate samples: {test} {config} {phase}")
        passed = [r for r in group if r["status"] == "PASS"]
        metrics = {"elapsed_ns": ("s", 1e-9), "mib_s": ("MiB/s", 1)}
        if test == "P04":
            locks = ("global", "total") if config == "B0" else ("bucket", "eviction", "lru_clock", "total")
            for lock, counter in product(locks, ("acquires", "failed")):
                metrics[lock + "_" + counter] = ("count", 1)
        for key, (unit, scale) in metrics.items():
            data = [float(r[key]) * scale for r in passed]
            values = (st.mean(data) if data else None, st.stdev(data) if len(data) > 1 else None,
                      st.median(data) if data else None, min(data, default=None), max(data, default=None))
            yield dict(zip(COLUMNS, (test, config, phase, 4, "elapsed_s" if key == "elapsed_ns" else key,
                                     unit, len(data), len(group),
                                     *(round(v, 6) if v is not None else "" for v in values))))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("samples", type=Path)
    args = parser.parse_args()
    with args.samples.open(newline="") as f:
        writer = csv.DictWriter(sys.stdout, COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(aggregate(list(csv.DictReader(f))))
