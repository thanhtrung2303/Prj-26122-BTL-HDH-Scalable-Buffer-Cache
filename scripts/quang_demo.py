#!/usr/bin/env python3
"""Trình diễn P01/P04 từ log tuần 6 hoặc từ một lượt chạy QEMU mới."""
import argparse
import csv
from pathlib import Path
import re
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "results/integration/week06-quang"
PHASE = re.compile(r"^\[host [^\]]+\] phase=(cold|warm)$", re.MULTILINE)
LOCK = re.compile(r"^W6 LOCK (\w+) acquires=(\d+) failed=(\d+)$", re.MULTILINE)
GROUPS = ("global", "bucket", "eviction", "lru_clock")


def show_log(directory, config, test, repeat, rows):
    cold, warm = (rows[config, test, phase] for phase in ("cold", "warm"))
    path = directory / cold["log"]
    print(f"\n{test}  {config}  3 CPU   {path.name}")
    for row in (cold, warm):
        if row["status"] != "PASS":
            raise ValueError(f"{path.name}: {row['phase']} {row['status']} {row['error']}")
    raw = path.read_text(encoding="utf-8", errors="replace")
    header = f"source={cold['source_sha']} config={config} test={test} cpus=3 repeat={repeat}"
    parts = PHASE.split(raw)
    if (header not in parts[0] or parts[1::2] != ["cold", "warm"] or
            warm["log"] != cold["log"] or warm["source_sha"] != cold["source_sha"]):
        raise ValueError(f"SHA, cấu hình hoặc thứ tự cold/warm không khớp trong {path.name}")
    for row, phase_log in zip((cold, warm), parts[2::2]):
        count, elapsed = int(row["bytes"]), int(row["elapsed_ns"])
        host = f"PASS elapsed_ns={elapsed} bytes={count}"
        if (f"W6 PASS bytes={count}" not in phase_log.splitlines() or
                not any(line.endswith("] " + host) for line in phase_log.splitlines())):
            raise ValueError(f"{path.name}: số byte hoặc thời gian không khớp với log")
        print(f"  {row['phase']:<4}  PASS  {count:,} byte", end="")
        if test == "P01":
            rate = count / (1024 ** 2) / (elapsed / 1e9)
            print(f"  {elapsed / 1e9:.3f} s  {rate:.2f} MiB/s")
            continue
        print()
        found = LOCK.findall(phase_log)
        if [group for group, _, _ in found] != list(GROUPS):
            raise ValueError(f"{path.name}: thiếu hoặc trùng dòng W6 LOCK")
        for group, acquires, failed in found:
            if (acquires, failed) != (row[group + "_acquires"], row[group + "_failed"]):
                raise ValueError(f"{path.name}: bộ đếm {group} không khớp")
            if group in (("global",) if config == "B0" else GROUPS[1:]):
                print(f"        {group:<10}  acquires={acquires:>7}  failed={failed:>8}")
        print(f"        {'Tổng':<10}  acquires={sum(int(x[1]) for x in found):>7}  "
              f"failed={sum(int(x[2]) for x in found):>8}")


def show(directory, repeat):
    with (directory / "samples.csv").open(encoding="utf-8", newline="") as f:
        selected = [r for r in csv.DictReader(f) if r["cpus"] == "3" and int(r["repeat"]) == repeat]
    rows = {(r["config"], r["test"], r["phase"]): r for r in selected}
    expected = {(c, t, p) for c in ("B0", "C0") for t in ("P01", "P04") for p in ("cold", "warm")}
    if set(rows) != expected or len(selected) != len(expected):
        raise ValueError(f"Lượt {repeat} không có đủ 8 mẫu riêng biệt ở 3 CPU trong {directory}")
    print(f"Minh chứng: {directory}\nSố liệu bên dưới thuộc lượt {repeat}.")
    for test in ("P01", "P04"):
        for config in ("B0", "C0"):
            show_log(directory, config, test, repeat, rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    replay = modes.add_parser("replay", help="đọc và đối chiếu log đã lưu")
    replay.add_argument("--results", type=Path, default=EVIDENCE)
    replay.add_argument("--repeat", type=int, default=1, help="lượt boot cần xem")
    live = modes.add_parser("live", help="chạy cả hai bản dựng theo ma trận 1 và 3 CPU, một lượt")
    live.add_argument("--output", type=Path, help="thư mục mới để lưu log, mặc định trong /tmp")
    args = parser.parse_args()
    if args.mode == "replay":
        print("REPLAY · đọc log có sẵn")
        show(args.results.resolve(), args.repeat)
        return 0

    directory = args.output or Path(tempfile.mkdtemp(prefix="quang-p01-p04-")) / "results"
    directory = directory.resolve()
    if directory.exists():
        parser.error(f"Thư mục đã tồn tại. Hãy chọn đường dẫn mới: {directory}")
    print(f"LIVE · đang build và chạy QEMU. Log mới ở {directory}", flush=True)
    result = subprocess.run([sys.executable, str(ROOT / "scripts/quang_week06.py"),
                             "--repeats", "1", "--output", str(directory)])
    if result.returncode:
        print(f"Lượt demo chưa hoàn tất. Xem log ở {directory}", file=sys.stderr)
        return result.returncode
    show(directory, 1)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, KeyError, ValueError) as exc:
        sys.exit(f"Không thể trình diễn bộ minh chứng: {exc}")
