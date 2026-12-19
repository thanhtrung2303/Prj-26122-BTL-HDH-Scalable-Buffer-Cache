"""Build the four xv6 demos in an isolated tree and boot QEMU."""
import argparse
import csv
import os
from pathlib import Path
import re
import shutil
from statistics import median
import subprocess as sp
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "scripts"))
import quang_week06 as w6

COMMANDS = ("cread", "lru", "perf", "ra")


def reference(tree, cpu):
    name = f"ref{cpu}"
    path = ROOT / f"results/20261219-main-b70e46e/perf/cpus{cpu}/samples.csv"
    with path.open(newline="") as f:
        rows = list(csv.DictReader(f))
    lines = [f"ARCHIVE ONLY | main b70e46e vs B0 | CPU={cpu} | median of 10 per phase"]
    for test, field, unit in (("P01", "mib_s", "MiB/s"), ("P04", "total_failed", "failed")):
        for phase in ("cold", "warm"):
            line = f"{test} {phase} {unit}"
            for version in ("B0", "V5"):
                group = [r for r in rows if (r["version"], r["test"], r["phase"]) ==
                         (version, test, phase)]
                if (len(group) != 10 or {int(r["repeat"]) for r in group} != set(range(1, 11))
                        or any(r["cpus"] != str(cpu) or r["status"] != "PASS" for r in group)):
                    raise ValueError(f"Incomplete archive {path} {line} {version}")
                line += f"  {version}={median(float(r[field]) for r in group):.2f}"
            lines.append(line)
    (tree / name).write_text("\n".join(lines) + "\n")
    return name


def prepare(tree, cpu):
    for folder in ("kernel", "user", "mkfs"):
        (tree / folder).mkdir()
        for src in (ROOT / folder).iterdir():
            if src.name != "usys.S" and src.suffix in (".c", ".h", ".S", ".ld", ".pl"):
                shutil.copyfile(src, tree / folder / src.name)
    for name in ("Makefile", "README"):
        shutil.copyfile(ROOT / name, tree / name)
    for patch in ("tests/week06/p04-locks.patch", "tests/week07/quang-selftest.patch",
                  "demo/hooks.patch"):
        sp.run(["git", "apply", "--whitespace=nowarn", str(ROOT / patch)], cwd=tree, check=True)
    for cmd in COMMANDS:
        shutil.copyfile(ROOT / f"demo/{cmd}.c", tree / f"user/{cmd}.c")
    files = w6.make_inputs(tree) + [reference(tree, cpu)]
    programs = ("init", "sh", "ls", "cat", "echo", "d03test") + COMMANDS
    return ["make", "-j4", f"CPUS={cpu}", "SELFTEST=1", "RA=1", "TRACE=0",
            f"CPPFLAGS=-DDEMO_CPUS={cpu}",
            "UPROGS=" + " ".join([f"user/_{p}" for p in programs] + files),
            "kernel/kernel", "fs.img"]


def check(proc, cpu):
    console = w6.Console(proc, sys.stdout.buffer, 180)

    def prompt(*markers):
        output = console.until(b"$ ").decode(errors="replace")
        missing = [m for m in markers if m not in output]
        if missing or "FAIL" in output or "unexpected scause" in output:
            raise RuntimeError(f"Unexpected xv6 output, missing {missing}\n{output[-500:]}")
        return output

    try:
        boot = prompt(f"26122 | V5 DEMO | CPU={cpu}", "init: starting sh")
        if sorted(re.findall(r"hart (\d+) starting", boot)) != list(map(str, range(1, cpu))):
            raise RuntimeError("Unexpected hart count")
        for cmd in COMMANDS:
            console.send((cmd + "\n").encode())
            if cmd == "cread":
                prompt("D03 PASS: shared file", "D03 PASS: separate files",
                       "D03 PASS: all tests (20 rounds)")
            elif cmd == "lru":
                prompt("K01 SKIP" if cpu == 1 else "K01 PASS", "K03 PASS", "K05 PASS",
                       "K06 PASS", "K07 PASS", "K09 PASS", "LIVE PASS")
            elif cmd == "perf":
                out = prompt("ARCHIVE ONLY", f"CPU={cpu} | median")
                if [out.count(m) for m in ("P01: 4 MiB", "P04: total_failed=",
                                            "DATA PASS bytes=4194304")] != [2, 2, 4]:
                    raise RuntimeError("Incomplete P01/P04")
            else:
                out = prompt("RA OFF |", "RA ON |", "PASS: byte checks, EOF, read sizes and RA modes")
                if not re.search(r"RA ON .*lookups_ra=[1-9]\d*\n  triggers=[1-9]\d* paired_IO=[1-9]", out):
                    raise RuntimeError("Missing paired I/O")
        print(f"\nDEMO PASS CPUS={cpu}", flush=True)
    finally:
        console.selector.close()


def run(cpu, automated):
    with tempfile.TemporaryDirectory(prefix="xv6-demo-") as tmp:
        tree = Path(tmp)
        print(f"Building xv6 demo CPUS={cpu}", flush=True)
        env = {k: v for k, v in os.environ.items() if k not in
               ("MAKEFLAGS", "MFLAGS", "MAKEOVERRIDES", "MAKELEVEL")}
        sp.run(prepare(tree, cpu), cwd=tree, env=env, check=True)
        args = w6.qemu_args("kernel/kernel", "fs.img", cpu)
        if not automated:
            args[args.index("-display"):args.index("-global")] = ["-nographic"]
            sp.run(args, cwd=tree, check=True)
            return
        with sp.Popen(args, cwd=tree, stdin=sp.PIPE, stdout=sp.PIPE,
                      stderr=sp.STDOUT, bufsize=0) as proc:
            try:
                check(proc, cpu)
            finally:
                proc.terminate()
                try:
                    proc.wait(timeout=5)
                except sp.TimeoutExpired:
                    proc.kill()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cpu", type=int, choices=(1, 4), nargs="?")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.cpu is None and not args.check:
        parser.error("Use make demo CPUS=1 or make demo CPUS=4")
    for cpu in ([args.cpu] if args.cpu else [1, 4]):
        run(cpu, args.check)
