#!/usr/bin/env python3
"""Run week 6 concurrent reads (P01) and cache lock counts (P04) on xv6."""
import argparse
import csv
from datetime import datetime, timezone
import hashlib
import itertools
import json
import os
from pathlib import Path
import platform
import re
import selectors
import shlex
import shutil
from statistics import median
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests/week06"
SOURCES = {
    "B0": "59f4752ab02310127774058d8243e05697a10105",
    "C0": "bde8afc85922f103066e27c830fb75f0643d63cc",
}
GROUPS = ("global", "bucket", "eviction", "lru_clock")
READERS, BLOCKS, BSIZE, PASSES = 4, 16, 1024, 64
PAYLOAD = READERS * BLOCKS * BSIZE * PASSES
METRICS = [f"{g}_{k}" for g in GROUPS for k in ("acquires", "failed")]
COLUMNS = ["test", "config", "source_sha", "cpus", "repeat", "phase", "status",
           "bytes", "elapsed_ns", "mib_s", "total_acquires", "total_failed",
           *METRICS, "log", "error"]


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def utc():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def output(args, cwd=ROOT):
    return subprocess.check_output(args, cwd=cwd, text=True, stderr=subprocess.STDOUT).strip()


def write_json(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n")


def make_inputs(tree):
    shutil.copyfile(FIXTURES / "w6bench.c", tree / "user/w6bench.c")
    (tree / "user/w6input.h").write_text(
        f"#define W6_READERS {READERS}\n#define W6_BLOCKS {BLOCKS}\n"
        f"#define W6_BSIZE {BSIZE}\n#define W6_PASSES {PASSES}\n")
    names = []
    for reader in range(READERS):
        name = f"w6data{reader}"
        (tree / name).write_bytes(bytes(
            (37 * reader + 19 * block + 17 * pos + 13 * (pos >> 8)) % 251
            for block in range(BLOCKS) for pos in range(BSIZE)))
        names.append(name)
    return names


def build(temp, dest, config, test, env):
    name = f"{config}-{test}"
    tree = temp / name
    sha = SOURCES[config]
    subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout", str(ROOT), str(tree)],
                   check=True)
    subprocess.run(["git", "checkout", "-q", "--detach", sha], cwd=tree, check=True)
    if output(["git", "rev-parse", "HEAD"], tree) != sha or output(["git", "status", "--porcelain"], tree):
        raise RuntimeError(f"{name}: source checkout mismatch")
    patches = (["c0.patch"] if config == "C0" else []) + (["p04-locks.patch"] if test == "P04" else [])
    src = {"source_sha": sha, "status_before_patches": "clean",
           "patches": patches, "log": f"build-{name}.log"}
    env["builds"][name] = src
    with (dest / src["log"]).open("w", buffering=1) as log:
        def run(args):
            print("$", shlex.join(map(str, args)), file=log)
            subprocess.run(args, cwd=tree, stdout=log, stderr=subprocess.STDOUT, check=True)
        print(f"{name} source {sha}", file=log)
        for patch in patches:
            run(["git", "apply", FIXTURES / patch])
        kernel = tree / "kernel/kernel"
        make = ["make", "-j4", f"TOOLPREFIX={env['toolprefix']}"]
        run([*make, "kernel/kernel"])
        symbols = output([env["toolprefix"] + "nm", str(kernel)], tree)
        if (" w6snapshot" in symbols) != (test == "P04"):
            raise RuntimeError(f"{name}: counter build mismatch")
        src["kernel_sha256"] = sha256(kernel)
        if name == "B0-P04":
            # One user binary and mkfs image for all normal and instrumented kernels.
            names = make_inputs(tree)
            programs = ["user/_init", "user/_sh", "user/_w6bench"]
            run([*make, "mkfs/mkfs", *programs])
            run(["mkfs/mkfs", str(temp / "shared.img"), *programs, *names])
            env["fixture"]["data_sha256"] = {n: sha256(tree / n) for n in names}
    return kernel


def qemu_args(kernel, disk, cpus):
    return ["qemu-system-riscv64", "-machine", "virt", "-bios", "none", "-kernel", str(kernel),
            "-m", "128M", "-smp", str(cpus), "-display", "none", "-serial", "stdio",
            "-monitor", "none", "-global", "virtio-mmio.force-legacy=false",
            "-drive", f"file={disk},if=none,format=raw,id=x0,snapshot=on",
            "-device", "virtio-blk-device,drive=x0,bus=virtio-mmio-bus.0"]


class Console:
    def __init__(self, proc, log, timeout):
        self.proc, self.log, self.timeout = proc, log, timeout
        self.pending = b""
        self.selector = selectors.DefaultSelector()
        self.selector.register(proc.stdout, selectors.EVENT_READ)

    def until(self, marker):
        deadline = time.monotonic() + self.timeout
        while True:
            end = self.pending.find(marker)
            visible = self.pending if end < 0 else self.pending[:end + len(marker)]
            if b"panic:" in visible or b"W6 FAIL" in visible:
                raise ValueError(visible[-350:].decode(errors="replace").strip())
            if end >= 0:
                self.pending = self.pending[end + len(marker):]
                return visible
            left = deadline - time.monotonic()
            if left <= 0 or not self.selector.select(left):
                raise TimeoutError(f"Timeout waiting for {marker!r}")
            chunk = os.read(self.proc.stdout.fileno(), 16384)
            if not chunk:
                raise EOFError(f"QEMU stopped while waiting for {marker!r}")
            self.log.write(chunk)
            self.pending += chunk.replace(b"\r", b"")

    def send(self, data):
        self.proc.stdin.write(data)
        self.proc.stdin.flush()


def measure(console, row):
    test = row["test"]
    console.send(f"w6bench {test}\n".encode())
    console.until(b"W6 READY\n")
    start = time.monotonic_ns()
    console.send(b"go\n")
    console.until(b"W6 END\n")
    elapsed = time.monotonic_ns() - start
    tail = console.until(b"$ ").decode(errors="replace")
    passed = re.findall(r"^W6 PASS bytes=(\d+)$", tail, re.M)
    if passed != [str(PAYLOAD)]:
        raise ValueError(f"Invalid byte count or guest result: {passed}")
    counts = re.findall(r"^W6 LOCK (\w+) acquires=(\d+) failed=(\d+)$", tail, re.M)
    if test == "P04":
        if [name for name, _, _ in counts] != list(GROUPS):
            raise ValueError("Missing, out-of-order or duplicate lock counters")
        active = {"global"} if row["config"] == "B0" else set(GROUPS[1:])
        for name, acq, failed in counts:
            acq, failed = int(acq), int(failed)
            if (name in active and acq == 0) or (name not in active and (acq or failed)):
                raise ValueError(f"Unexpected lock counts for {name}: {acq}, {failed}")
            row[name + "_acquires"], row[name + "_failed"] = acq, failed
        for field in ("acquires", "failed"):
            row["total_" + field] = sum(row[name + "_" + field] for name in GROUPS)
    elif counts:
        raise ValueError("P01 unexpectedly reported lock counters")
    row.update(status="PASS", bytes=PAYLOAD, elapsed_ns=elapsed,
               mib_s=round(PAYLOAD * 1e9 / (1024 ** 2 * elapsed), 6))


def run_pair(dest, kernel, disk, test, config, cpus, repeat, timeout):
    sha = SOURCES[config]
    logname = f"{sha[:12]}-{config}-{test}-cpus{cpus}-r{repeat:02}.log"
    rows = [dict(test=test, config=config, source_sha=sha, cpus=cpus, repeat=repeat,
                 phase=phase, status="NOT_RUN", log=logname) for phase in ("cold", "warm")]
    cmd = qemu_args(kernel, disk, cpus)
    with (dest / logname).open("wb", buffering=0) as log:
        def note(msg):
            log.write(f"\n[host {utc()}] {msg}\n".encode())
        note(shlex.join(cmd))
        note(f"source={sha} config={config} test={test} cpus={cpus} repeat={repeat}")
        note(f"checkout=clean before patches; c0.patch={config == 'C0'}; "
             f"p04-locks.patch={test == 'P04'}; read_ahead=off; selftest=off; K01=off")
        note(f"readers={READERS} blocks/file={BLOCKS} block_bytes={BSIZE} passes={PASSES} "
             f"bytes/sample={PAYLOAD}; guest command: w6bench {test}")
        row = rows[0]
        proc = None
        console = None
        try:
            proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                    stderr=subprocess.STDOUT, bufsize=0)
            console = Console(proc, log, timeout)
            console.until(b"$ ")
            for row in rows:
                note(f"phase={row['phase']}")
                measure(console, row)
                note(f"PASS elapsed_ns={row['elapsed_ns']} bytes={row['bytes']}")
        except (OSError, ValueError, EOFError) as exc:
            row.update(status="TIMEOUT" if isinstance(exc, TimeoutError) else "FAIL", error=str(exc))
            note(f"{row['status']} {exc}")
        finally:
            if console:
                console.selector.close()
            if proc:
                proc.terminate()
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()
                proc.stdin.close()
                proc.stdout.close()
    print(f"{config} {test} {cpus} CPU r{repeat}: " + "/".join(r["status"] for r in rows), flush=True)
    return rows


def summarize(dest, rows, env):
    def ok(test, config, cpus, phase):
        return [r for r in rows if (r["test"], r["config"], r["cpus"], r["phase"], r["status"])
                == (test, config, cpus, phase, "PASS")]

    def fmt(sample, key, scale=1, digits=0):
        return f"{median(r[key] for r in sample) / scale:,.{digits}f}" if sample else "—"

    passed = sum(r["status"] == "PASS" for r in rows)
    text = ["# Tuần 6 · Quang · P01 và P04", "",
            f"{passed}/{len(rows)} mẫu PASS. Mỗi mẫu PASS đã đọc và so sánh {PAYLOAD:,} byte.",
            "", f"B0 `{SOURCES['B0']}`  ", f"C0 `{SOURCES['C0']}`, tắt read-ahead.",
            "", "## P01 · Đọc đồng thời", "",
            "Trung vị theo cấu hình và trạng thái cache. MiB/s tính từ 4 MiB đã kiểm tra trong từng mẫu.",
            "", "| CPU | Cache | B0 PASS | B0 (s) | B0 (MiB/s) | C0 PASS | C0 (s) | C0 (MiB/s) |",
            "|---:|---|---:|---:|---:|---:|---:|---:|"]
    for cpus, phase in itertools.product((1, 3), ("cold", "warm")):
        cells = [str(cpus), phase]
        for config in SOURCES:
            p = ok("P01", config, cpus, phase)
            cells += [f"{len(p)}/{env['repeats']}", fmt(p, "elapsed_ns", 1e9, 4), fmt(p, "mib_s", digits=2)]
        text.append("| " + " | ".join(cells) + " |")
    text += ["", "## P04 · Số lần lấy khóa và thử lại", "",
             "Mỗi ô đếm ghi **acquire / TAS thất bại**. Dấu — chỉ loại khóa vắng mặt trong mã nguồn. "
             "Tổng được tính trong từng mẫu rồi mới lấy trung vị. Chênh thời gian = "
             "100 × (trung vị thời gian P04 / trung vị P01 − 1) cho cùng cấu hình.",
             "", "| CPU | Cache | Bản | PASS | Global | Bucket | Eviction | LRU clock | Tổng | Chênh thời gian |",
             "|---:|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for cpus, phase, config in itertools.product((1, 3), ("cold", "warm"), SOURCES):
        p = ok("P04", config, cpus, phase)
        ref = ok("P01", config, cpus, phase)
        cells = [str(cpus), phase, config, f"{len(p)}/{env['repeats']}"]
        for group in (*GROUPS, "total"):
            if (group == "global" and config == "C0") or (group in GROUPS[1:] and config == "B0"):
                cells.append("—")
            else:
                cells.append(fmt(p, group + "_acquires") + " / " + fmt(p, group + "_failed"))
        overhead = (median(r["elapsed_ns"] for r in p) / median(r["elapsed_ns"] for r in ref) - 1
                    if ref and p else None)
        cells.append(f"{overhead:+.1%}" if overhead is not None else "—")
        text.append("| " + " | ".join(cells) + " |")
    text += ["", "## Cách đọc kết quả", "",
             "Cold là lần đầu sau khi boot ảnh chung. Warm lặp ngay sau cold cùng máy ảo. "
             "Bốn tệp có tổng 64 block, cache chứa 30 buffer, nên warm vẫn có thể miss. "
             "Hai lần chạy dùng bốn tiến trình đọc đồng thời và cùng thứ tự đọc trong từng tệp.",
             "", "P04 đếm trên toàn hệ thống trong cửa sổ đo. C0 có khóa thời gian LRU dùng chung. "
             "Khi tra cứu ban đầu bị miss, C0 lấy eviction rồi lấy cả 13 khóa bucket để kiểm tra lại. "
             "Chênh thời gian giữa hai bản dựng gồm chi phí instrumentation và dao động lịch chạy của host/QEMU.",
             "", "Tất cả mẫu, kể cả lỗi, ở [samples.csv](samples.csv). Mỗi dòng có đường dẫn đến log UART. "
             "SHA ảnh đĩa, bản dựng, môi trường và lệnh ở [environment.json](environment.json)."]
    (dest / "summary.md").write_text("\n".join(text) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path, help="new evidence directory")
    parser.add_argument("--repeats", type=int, default=5, help="cold/warm boot pairs per test/config/CPU")
    parser.add_argument("--timeout", type=int, default=120, help="seconds per guest milestone")
    parser.add_argument("--toolprefix", default=os.environ.get("TOOLPREFIX", "riscv64-linux-gnu-"))
    args = parser.parse_args()
    if args.repeats < 1 or args.timeout < 1:
        parser.error("repeats and timeout must be positive")
    dest = args.output.resolve()
    dest.mkdir(parents=True, exist_ok=False)
    env = {"started_utc": utc(), "runner_base_sha": output(["git", "rev-parse", "HEAD"]),
           "source_sha": SOURCES, "host": platform.platform(), "python": platform.python_version(),
           "host_cpu": next((s.split(":", 1)[1].strip() for s in Path("/proc/cpuinfo").read_text().splitlines()
                             if s.startswith("model name")), "unknown"),
           "host_cpus_available": len(os.sched_getaffinity(0)),
           "host_cpu_max": (Path("/sys/fs/cgroup/cpu.max").read_text().strip()
                            if Path("/sys/fs/cgroup/cpu.max").is_file() else None),
           "monotonic_resolution_s": time.get_clock_info("monotonic").resolution,
           "toolprefix": args.toolprefix,
           "tools": {tool: output([tool, "--version"]).splitlines()[0] for tool in
                     ("qemu-system-riscv64", args.toolprefix + "gcc", "gcc", "make", "git")},
           "fixture": {"readers": READERS, "files": READERS, "blocks_per_file": BLOCKS, "bsize": BSIZE,
                       "passes_per_reader": PASSES, "bytes_per_sample": PAYLOAD},
           "guest": {"ram_mib": 128, "fssize_blocks": 2000, "nbuf": 30, "buckets_c0": 13,
                     "C0_READ_AHEAD_ENABLED": 0, "C0_BCACHE_SELFTEST": 0, "C0_BCACHE_K01": 0},
           "clock": "host monotonic_ns from sending go to receiving W6 END; boot, fork, expected data setup and counter output excluded",
           "ordering": "one QEMU at a time; each round pairs B0 and C0, reverses pair order and rotates test/CPU order",
           "repeats": args.repeats, "timeout_per_marker_s": args.timeout, "builds": {},
           "input_files_sha256": {str(p.relative_to(ROOT)): sha256(p) for p in
                                  [Path(__file__).resolve(), *(FIXTURES / n for n in
                                   ("c0.patch", "p04-locks.patch", "w6bench.c"))]},
           "invocation": sys.argv}
    rows = []
    try:
        with tempfile.TemporaryDirectory(prefix="xv6-w6-") as td:
            temp = Path(td)
            kernels = {(c, t): build(temp, dest, c, t, env)
                       for c, t in itertools.product(SOURCES, ("P01", "P04"))}
            disk = temp / "shared.img"
            env["shared_image_sha256"] = sha256(disk)
            env["qemu_template"] = qemu_args("<kernel>", "<shared.img>", "<1|3>")
            write_json(dest / "environment.json", env)
            scenarios = list(itertools.product(("P01", "P04"), (1, 3)))
            with (dest / "samples.csv").open("w", newline="") as f:
                writer = csv.DictWriter(f, COLUMNS, lineterminator="\n")
                writer.writeheader()
                for i in range(args.repeats):
                    offset = i % len(scenarios)
                    for test, cpus in scenarios[offset:] + scenarios[:offset]:
                        slot = scenarios.index((test, cpus))
                        configs = ("B0", "C0") if (i + slot) % 2 == 0 else ("C0", "B0")
                        for config in configs:
                            pair = run_pair(dest, kernels[config, test], disk, test, config, cpus, i + 1, args.timeout)
                            rows.extend(pair)
                            writer.writerows(pair)
                            f.flush()
            env["shared_image_sha256_after"] = sha256(disk)
            if env["shared_image_sha256_after"] != env["shared_image_sha256"]:
                raise ValueError("shared input disk changed")
    finally:
        env["finished_utc"] = utc()
        write_json(dest / "environment.json", env)
        if rows:
            summarize(dest, rows, env)
    return int(any(r["status"] != "PASS" for r in rows))


if __name__ == "__main__":
    sys.exit(main())
