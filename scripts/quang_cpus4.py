#!/usr/bin/env python3
"""Reproduce Quang's week 7 cases on clean xv6 sources and fresh disk snapshots."""
import argparse
import csv
import itertools
import os
from pathlib import Path
import platform
import re
import select
import shlex
import subprocess as sp
import sys
import tempfile
import time

import quang_week06 as w6

ROOT = w6.ROOT
B0 = w6.SOURCES["B0"]
CANDIDATE = "37f1a66c573cfb57fffbe75e3ec80e0f10942d4e"
KPATCH = ROOT / "tests/week07/quang-selftest.patch"
PPATCH = w6.FIXTURES / "p04-locks.patch"
KMARKS = {
    "K01": ["PASS K01: two hart misses, one allocation, one recheck hit",
            "PASS K01 counters: lookups=2 hit=1 miss=1"],
    "K03": ["PASS K03: same/cross-bucket reuse and mapping invariants"],
    "K09": ["PASS K09: full cache returned null, lookups=1 skips=1 disk_reads=0 pins=30"],
}
D03 = ["D03 PASS: shared file", "D03 PASS: separate files", "D03 PASS: all tests (20 rounds)"]
GRIND_WINDOWS, WINDOW_SECONDS = 3, 10


def require(condition, message):
    if not condition:
        raise ValueError(message)


def prepare(temp, dest, config, kind, sha, candidate, toolprefix, cpus=4):
    tree = temp / (config + "-" + kind)
    sp.run(["git", "clone", "-q", "--shared", "--no-checkout", str(ROOT), str(tree)], check=True)
    sp.run(["git", "checkout", "-q", "--detach", sha], cwd=tree, check=True)
    require(w6.output(["git", "rev-parse", "HEAD"], tree) == sha and
            not w6.output(["git", "status", "--porcelain"], tree), "source mismatch")
    make = ["make", "-j4", f"CPUS={cpus}", f"TOOLPREFIX={toolprefix}"]
    if config != "B0":
        make += [f"RA={int(config == 'C1')}", f"SELFTEST={int(kind == 'K')}"]
    name = f"{sha[:12]}-{config}-build-{kind}.log"
    with (dest / name).open("x", buffering=1) as log:
        def run(cmd):
            print("$", shlex.join(map(str, cmd)), file=log)
            sp.run(cmd, cwd=tree, stdout=log, stderr=sp.STDOUT, check=True, timeout=240)

        print(f"source={sha} config={config} kind={kind} CPUS={cpus} checkout=clean", file=log)
        if kind == "K":
            run(["git", "apply", str(KPATCH)])
        elif kind == "P04":
            run(["git", "apply", str(PPATCH)])
        if kind == "stress" and config == "B0":
            # B0 runs the same user-mode D03 workload without adding kernel syscalls.
            (tree / "user/d03test.c").write_bytes(
                sp.check_output(["git", "show", candidate + ":user/d03test.c"], cwd=ROOT))
            with (tree / "Makefile").open("a") as mk:
                mk.write("\nUPROGS += user/_d03test\nfs.img: user/_d03test\n")
            print(f"User-only fixture: {candidate}:user/d03test.c added to UPROGS", file=log)
        run([*make, "kernel/kernel"])
        kernel = tree / "kernel/kernel"
        if kind in ("P01", "P04"):
            symbols = w6.output([toolprefix + "nm", str(kernel)], tree)
            require((" w6snapshot" in symbols) == (kind == "P04"), "wrong counter build")
            if (config, kind) == ("B0", "P04"):
                names = w6.make_inputs(tree)
                programs = ["user/_init", "user/_sh", "user/_w6bench"]
                run([*make, "mkfs/mkfs", *programs])
                run(["mkfs/mkfs", str(temp / "shared.img"), *programs, *names])
            disk = temp / "shared.img"
        else:
            run([*make, "fs.img"])
            disk = tree / "fs.img"
        print(f"BUILD PASS kernel_sha256={w6.sha256(kernel)}", file=log)
    return kernel, disk


def shell(console, command):
    console.send((command + "\n").encode())
    return console.until(b"$ ").decode(errors="replace")


def check_lines(output, markers):
    lines = output.splitlines()
    for marker in markers:
        require(lines.count(marker) == 1, f"missing/duplicate marker {marker!r}")


def stock_grind(console, note):
    note(f"policy: {GRIND_WINDOWS} consecutive windows x {WINDOW_SECONDS}s; each needs A>=1 and B>=1; "
         "stock grind stays alive without panic, diagnostics or shell")
    console.send(b"grind\n")
    console.until(b"grind\n")
    start = time.monotonic()
    counts = []
    # Only bytes after the command echo count. Each heartbeat represents 500 iterations.
    for i in range(GRIND_WINDOWS):
        end = start + (i + 1) * WINDOW_SECONDS
        buf = bytearray(console.pending)
        console.pending = b""
        while time.monotonic() < end:
            if not select.select([console.proc.stdout], [], [], max(0, end - time.monotonic()))[0]:
                break
            data = os.read(console.proc.stdout.fileno(), 8192)
            if not data:
                raise EOFError("grind: QEMU exited")
            console.log.write(data)
            buf.extend(data)
        require(re.fullmatch(rb"[AB\r\n]*", buf) is not None, "unexpected grind diagnostic or return to shell")
        counts.append((buf.count(b"A"), buf.count(b"B")))
        note(f"grind window={i + 1} A={counts[-1][0]} B={counts[-1][1]}")
    require(console.proc.poll() is None and all(a and b for a, b in counts), "grind lost worker progress")
    note(f"bounded grind observed {time.monotonic() - start:.2f}s; stopping this VM intentionally")


def exercise(case, console, boot, note):
    if case == "B01":
        check_lines(shell(console, "echo B01-shell-ready"), ["B01-shell-ready"])
    elif case == "B02":
        out = shell(console, "usertests")
        check_lines(out, ["ALL TESTS PASSED"])
        require("FAILED" not in out, "usertests reported failure")
    elif case == "B03":
        check_lines(shell(console, "stressfs"), ["stressfs starting"])
        names = [f"stressfs{i}" for i in range(5)]
        listing = shell(console, "ls " + " ".join(names))
        for name in names:
            require(re.search(rf"^{name} +2 +\d+ +10240$", listing, re.M), f"wrong size for {name}")
            cat = shell(console, "cat " + name)
            require(cat == f"cat {name}\n" + "a" * 10240 + "$ ", f"wrong bytes or EOF for {name}")
        note("verified 5 files x 10240 bytes, including shell return after each cat")
    elif case == "GRIND":
        stock_grind(console, note)
    elif case == "STRESS":
        check_lines(shell(console, "d03test"), D03)
    else:
        for markers in KMARKS.values():
            check_lines(boot, markers)
        check_lines(boot, ["BCACHE SELFTEST PASSED"])
        check_lines(shell(console, "echo selftest-shell-ready"), ["selftest-shell-ready"])


def run_case(dest, config, sha, case, cpus, number, kernel, disk, timeout):
    name = f"{sha[:12]}-{config}-{case}-cpus{cpus}-run{number:02}.log"
    bench = case in ("P01", "P04")
    cases = list(KMARKS) if case == "K01-K03-K09" else [case]
    phases = ["cold", "warm"] if bench else ["single"]
    rows = [dict(test=t, config=config, source_sha=sha, cpus=cpus, repeat=number,
                 phase=phase, status="NOT_RUN", log=name) for t in cases for phase in phases]
    cmd = w6.qemu_args(kernel, disk, cpus)
    with (dest / name).open("xb", buffering=0) as raw:
        def note(msg):
            raw.write(f"\n[host {w6.utc()}] {msg}\n".encode())

        selftest = case == "K01-K03-K09"
        ra = "stock" if config == "B0" else str(int(config == "C1"))
        note(f"source={sha} config={config} test={case} CPUS={cpus} run={number:02} "
             f"RA={ra} SELFTEST={int(selftest)} K01={int(selftest)} P04={int(case == 'P04')}")
        note(shlex.join(cmd))
        note(f"kernel_sha256={w6.sha256(kernel)} disk_sha256={w6.sha256(disk)} snapshot=on")
        proc = console = None
        row = rows[0]
        try:
            proc = sp.Popen(cmd, stdin=sp.PIPE, stdout=sp.PIPE, stderr=sp.STDOUT, bufsize=0)
            console = w6.Console(proc, raw, timeout)
            boot = console.until(b"$ ").decode(errors="replace")
            harts = sorted(map(int, re.findall(r"^hart (\d+) starting$", boot, re.M)))
            require(harts == list(range(1, cpus)) and "init: starting sh" in boot, f"wrong boot/harts {harts}")
            if bench:
                for row in rows:
                    note(f"phase={row['phase']} guest=w6bench {case} then go")
                    w6.measure(console, row)
                    note(f"PASS elapsed_ns={row['elapsed_ns']} bytes={row['bytes']}")
            else:
                exercise(case, console, boot, note)
                for row in rows:
                    row["status"] = "PASS"
        except (OSError, EOFError, ValueError) as exc:
            for failed in ([row] if bench else rows):
                failed.update(status="TIMEOUT" if isinstance(exc, TimeoutError) else "FAIL", error=str(exc))
        finally:
            if console:
                console.selector.close()
            if proc:
                proc.terminate()
                try:
                    proc.wait(timeout=5)
                except sp.TimeoutExpired:
                    proc.kill()
                    proc.wait()
                proc.stdin.close()
                proc.stdout.close()
        for r in rows:
            note(f"RESULT {r['test']} {config} CPUS={cpus} run={number:02} {r['phase']} "
                 f"{r['status']} {r.get('error', '')}".rstrip())
    print(config, case, cpus, number, "/".join(r["status"] for r in rows), flush=True)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite", required=True, choices=("boot", "stock", "kernel", "stress", "bench"))
    parser.add_argument("--sha", default=CANDIDATE, help="committed C0/C1 source")
    parser.add_argument("--output", type=Path, required=True, help="new directory")
    parser.add_argument("--bench-repeats", type=int, default=5, help="boots per P01/P04 configuration")
    parser.add_argument("--first-run", type=int, default=1, help="new sequence for a repeat attempt")
    parser.add_argument("--toolprefix", default=os.environ.get("TOOLPREFIX", "riscv64-linux-gnu-"))
    opts = parser.parse_args()
    if min(opts.first_run, opts.bench_repeats) < 1:
        parser.error("first run and benchmark repeat count must be positive")
    candidate = w6.output(["git", "rev-parse", "--verify", opts.sha + "^{commit}"])
    dest = opts.output.resolve()
    dest.mkdir(parents=True, exist_ok=False)
    sources = dict(B0=B0, C0=candidate, C1=candidate)
    env = dict(started_utc=w6.utc(), suite=opts.suite, source_sha=sources, invocation=sys.argv,
               primary_CPUS=4, stress_appendix_CPUS=1, host=platform.platform(),
               host_available_cpus=len(os.sched_getaffinity(0)), python=platform.python_version(),
               runner_sha256=w6.sha256(Path(__file__)), shared_runner_sha256=w6.sha256(Path(w6.__file__)),
               toolprefix=opts.toolprefix, first_run=opts.first_run,
               bench_repeats=opts.bench_repeats if opts.suite == "bench" else None,
               tools={t: w6.output([t, "--version"]).splitlines()[0] for t in
                      ("qemu-system-riscv64", opts.toolprefix + "gcc", "gcc", "make", "git")},
               fixture_sha256={str(f.relative_to(ROOT)): w6.sha256(f) for f in
                               (KPATCH, PPATCH, w6.FIXTURES / "w6bench.c")},
               build_policy="Detached clean clone per build. Test-only flags/patches in build logs.",
               grind_policy="3 windows x 10s with A>=1 and B>=1 in each; no diagnostic, shell or early exit.",
               data_policy="Fresh QEMU disk snapshot per boot. Cold and warm share one boot in benchmarks.")
    w6.write_json(dest / "environment.json", env)
    rows = []
    try:
        with tempfile.TemporaryDirectory(prefix="quang-4cpu-") as td, (dest / "samples.csv").open("x", newline="") as f:
            tmp = Path(td)
            writer = csv.DictWriter(f, w6.COLUMNS, lineterminator="\n")
            writer.writeheader()

            def record(*args):
                result = run_case(dest, *args)
                writer.writerows(result)
                f.flush()
                rows.extend(result)

            if opts.suite == "bench":
                images = {(c, t): prepare(tmp, dest, c, t, sources[c], candidate, opts.toolprefix)
                          for c, t in itertools.product(("B0", "C0"), ("P01", "P04"))}
                env["benchmark_disk_sha256"] = w6.sha256(tmp / "shared.img")
                for i in range(opts.bench_repeats):
                    tests = ("P01", "P04") if i % 2 == 0 else ("P04", "P01")
                    for test in tests:
                        slot = int(test == "P04")
                        for config in (("B0", "C0") if (i + slot) % 2 == 0 else ("C0", "B0")):
                            record(config, sources[config], test, 4, opts.first_run + i, *images[config, test], 120)
                require(w6.sha256(tmp / "shared.img") == env["benchmark_disk_sha256"], "benchmark disk changed")
            else:
                configs = ("C0", "C1") if opts.suite == "kernel" else tuple(sources)
                for config in configs:
                    kind = "K" if opts.suite == "kernel" else opts.suite
                    kernel, disk = prepare(tmp, dest, config, kind, sources[config], candidate, opts.toolprefix)
                    initial = w6.sha256(disk)
                    if opts.suite == "stress":
                        for cpus in (4, 1):
                            for i in range(10):
                                record(config, sources[config], "STRESS", cpus, opts.first_run + i, kernel, disk, 120)
                    else:
                        cases = ("K01-K03-K09",) if opts.suite == "kernel" else ("B01", "B02", "B03", "GRIND")
                        if opts.suite == "boot":
                            cases = ("B01",)
                        for case in cases:
                            record(config, sources[config], case, 4, opts.first_run, kernel, disk,
                                   600 if case == "B02" else 120)
                    require(w6.sha256(disk) == initial, f"{config}: input disk changed")
    finally:
        env["finished_utc"] = w6.utc()
        w6.write_json(dest / "environment.json", env)
    return int(not rows or any(r["status"] != "PASS" for r in rows))


if __name__ == "__main__":
    sys.exit(main())
