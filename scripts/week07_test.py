"""Week 7 acceptance. Each boot uses a fresh copy of the test disk."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import select
import shutil
import signal
import subprocess as sp
import sys
import tempfile
import time
from datetime import datetime

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/week07/cpus4"
KERNEL = {
    "stats-fixture": ["PASS: stats snapshot aggregation and counter-only reset"],
    "K05": ["PASS K05: oldest idle buffer across buckets"],
    "K06": ["PASS K06: timestamp only on final release"],
    "K07": ["PASS K07: waiter protects buffer until final release"],
    "S02": ["PASS S02: read-ahead lookup=1 miss=1 disk_reads=1",
            "PASS S02: demand lookup=1 hit=1 disk_reads=0"],
}
# Each command gets a fresh boot. Evaluate each case from its own output.
NORMAL = [
    ("usertests", 600, {"B02": ["ALL TESTS PASSED"]}),
    ("rwtest", 90, {"B04": ["PASS: basic read/write (4096 bytes)", "=== ALL TESTS PASSED ==="]}),
    ("cachecheck", 90, {"D01": ["PASS: 64 KiB, 3 repeated reads, EOF"],
                        "D02": ["CACHECHECK PASSED"]}),
    ("d04test", 90, {"D04": ["D04 PASS: 16 sequential blocks, data and EOF verified"]}),
    ("d07test", 90, {"D07": ["D07 PASS: EOF verified for all sizes"]}),
    ("d08test", 90, {"D08": ["D08 PASS: 16 blocks, indirect boundary, EOF and file size"]}),
    ("d03test", 90, {"D03": ["D03 PASS: shared file", "D03 PASS: separate files",
                             "D03 PASS: all tests (20 rounds)"]}),
    ("stressfs", 90, {"B03": ["stressfs starting"]}),
    ("grind", 120, {"grind-smoke": []}),
]
SELF = [
    ("", 60, KERNEL),
    ("week7check", 60, {"cachestat": ["PASS cachestat invalid pointer"],
                        "cachereset": ["PASS cachereset all nine counters zero"],
                        "resources": ["PASS resources"]}),
    ("week7check suite", 90, {"resources-suite": ["PASS resources-suite"]}),
]


def git(*args):
    return sp.check_output(["git", *args], cwd=ROOT).decode().rstrip("\n")


def snapshot(dest):
    # Copy only build inputs, including uncommitted source, once for C0/C1.
    files = git("ls-files", "-co", "--exclude-standard", "-z", "--",
                "kernel", "user", "mkfs", "Makefile", "README").split("\0")
    digest = hashlib.sha256()
    for name in sorted(set(filter(None, files))):
        source = ROOT / name
        if not source.is_file():
            continue
        target = dest / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        digest.update(name.encode() + b"\0" + hashlib.sha256(target.read_bytes()).digest())
    return digest.hexdigest()


def receive(proc, log, until, seconds):
    output = bytearray()
    deadline = time.monotonic() + seconds
    while True:
        delay = deadline - time.monotonic()
        if delay <= 0 or not select.select([proc.stdout], [], [], delay)[0]:
            raise TimeoutError(f"timeout after {seconds}s")
        data = os.read(proc.stdout.fileno(), 16384)
        if not data:
            raise RuntimeError(f"QEMU exited early ({proc.wait()})")
        log.write(data.decode(errors="replace"))
        log.flush()
        output.extend(data)
        if b"panic:" in output:
            raise RuntimeError("kernel panic")
        if until(output):
            return output.decode(errors="replace").replace("\r", "")


def stock_usertests(build, flags, log, seconds):
    # Use the existing full stock runner. Its make qemu inherits this build's flags.
    env = os.environ.copy()
    env.update(flag.split("=", 1) for flag in flags)
    # GNU make command-line overrides from the caller have priority over env vars.
    env.pop("MAKEFLAGS", None)
    env.pop("MFLAGS", None)
    command = [sys.executable, str(ROOT / "test-xv6.py"), "--prepared", "usertests"]
    log.write(" ".join(command) + "\n")
    log.flush()
    with tempfile.TemporaryFile(mode="w+") as transcript:
        proc = sp.Popen(command, cwd=build, env=env, start_new_session=True,
                        stdout=transcript, stderr=sp.STDOUT)
        try:
            code = proc.wait(timeout=seconds + 75)
        finally:
            # Also reap the nested make/QEMU on timeout or a failed monitor.
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            proc.wait()
            transcript.seek(0)
            output = transcript.read()
            log.write(output)
    if "TimeoutError: guest timeout" in output:
        raise TimeoutError("stock usertests timed out")
    if code or "ALL TESTS PASSED" not in output.splitlines():
        raise RuntimeError(f"stock usertests exit={code}")
    verify_cpus(output)
    return {"B02": "PASS"}


def verify_cpus(output):
    qemu = re.findall(r"^qemu-system-riscv64 [^\n]+", output, re.M)
    if len(qemu) != 1 or re.findall(r" -smp (\d+)\b", qemu[0]) != ["4"]:
        raise RuntimeError("missing or unexpected QEMU -smp")


def boot(build, flags, command, seconds, cases, log):
    shutil.copyfile(build / "initial.img", build / "fs.img")
    if command == "usertests":
        return stock_usertests(build, flags, log, seconds)
    args = ["make", "--no-print-directory", "qemu", *flags]
    proc = sp.Popen(args, cwd=build, stdin=sp.PIPE, stdout=sp.PIPE,
                    stderr=sp.STDOUT, start_new_session=True)
    try:
        prompt = lambda data: data.endswith(b"$ ")
        output = receive(proc, log, prompt, 60)
        verify_cpus(output)
        if command:
            proc.stdin.write((command + "\n").encode())
            proc.stdin.flush()
            done = prompt
            if command == "grind":
                # Stock grind runs forever. Each worker prints A/B per 500 iterations.
                done = lambda data: (prompt(data) or
                                     re.search(rb"[AB]{2,}$", data) and
                                     data.count(b"A") >= 2 and data.count(b"B") >= 2)
            output = receive(proc, log, done, seconds)
            if command == "stressfs":
                # Worker printf output may interleave. Verify all outputs after wait().
                proc.stdin.write(b"ls stressfs0 stressfs1 stressfs2 stressfs3 stressfs4\n")
                proc.stdin.flush()
                listing = receive(proc, log, prompt, 30)
                for i in range(5):
                    if not re.search(rf"^stressfs{i} +2 +[0-9]+ +10240$", listing, re.M):
                        raise RuntimeError(f"missing or incomplete stressfs{i}")
        proc.stdin.write(b"\x01x")
        proc.stdin.flush()
        tail, _ = proc.communicate(timeout=10)
        log.write(tail.decode(errors="replace"))
        if proc.returncode or b"panic:" in tail:
            raise RuntimeError(f"QEMU exit={proc.returncode}")
        lines = output.splitlines()
        result = {}
        for name, required in cases.items():
            missing = [line for line in required if line not in lines]
            if missing:
                log.write(f"\n{name} missing: {missing}\n")
            result[name] = "FAIL" if missing else "PASS"
        if re.search(r"^FAIL[: ]|^D03 FAIL|^exec .* failed", output, re.M):
            raise RuntimeError("guest reported failure")
        if command == "grind" and ("grind:" in output or output.endswith("$ ")):
            raise RuntimeError("grind failed or returned unexpectedly")
        return result
    finally:
        if proc.poll() is None:
            os.killpg(proc.pid, signal.SIGKILL)
            proc.wait()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--negative-control", action="store_true",
                        help="require S02 on a normal C0 boot; expected exit is nonzero")
    negative = parser.parse_args().negative_control
    sha = git("rev-parse", "HEAD")
    status = git("status", "--short")
    OUT.mkdir(parents=True, exist_ok=True)
    purpose = "negative" if negative else "run"
    prefix = purpose + datetime.now().strftime("-%Y%m%d-%H%M%S-")
    run = Path(tempfile.mkdtemp(prefix=prefix, dir=OUT))
    print(run.relative_to(ROOT), flush=True)
    rows = []
    with tempfile.TemporaryDirectory() as temp:
        source = Path(temp) / "source"
        digest = snapshot(source)
        matrix = [(ra, flag, suite) for ra in (0, 1)
                  for flag, suite in enumerate((NORMAL, SELF))]
        if negative:
            matrix = [(0, 0, [("", 60, {"S02": KERNEL["S02"]})])]
        for ra, selftest, suite in matrix:
            label = f"C{ra}-self{selftest}"
            build = Path(temp) / label
            shutil.copytree(source, build)
            flags = ["CPUS=4", f"RA={ra}", f"SELFTEST={selftest}"]
            header = (f"run={purpose}\nSHA={sha}\nbuild_inputs_sha256={digest}\nworking tree:\n"
                      f"{status or 'clean'}\n{' '.join(flags)}\n")
            buildlog = run / f"{label}-build.log"
            args = ["make", "-j4", *flags, "kernel/kernel", "fs.img"]
            with buildlog.open("x") as log:
                log.write(header + " ".join(args) + "\n")
                log.flush()
                try:
                    sp.run(args, cwd=build, stdout=log, stderr=sp.STDOUT,
                           check=True, timeout=180)
                    shutil.copyfile(build / "fs.img", build / "initial.img")
                    built = True
                except (OSError, sp.SubprocessError) as err:
                    log.write(f"\n{err}\n")
                    built = False
            for cmd, seconds, cases in suite:
                path = buildlog
                result = dict.fromkeys(cases, "CHƯA CHẠY")
                if built:
                    path = run / f"{label}-{cmd.replace(' ', '-') or 'boot'}.log"
                    with path.open("x") as log:
                        log.write(header + f"guest={cmd or '(boot)'}\n")
                        try:
                            result = boot(build, flags, cmd, seconds, cases, log)
                        except (TimeoutError, sp.TimeoutExpired) as err:
                            log.write(f"\n{err}\n")
                            result = dict.fromkeys(cases, "TIMEOUT")
                        except (OSError, RuntimeError) as err:
                            log.write(f"\n{err}\n")
                            result = dict.fromkeys(cases, "FAIL")
                        log.write(f"\n{result}\n")
                for case, verdict in result.items():
                    rows.append((label, case, verdict, path.name))
                    print(label, case, verdict, flush=True)
    with (run / "summary.md").open("x") as f:
        f.write(f"# Nghiệm thu 4 CPU\n\nSHA `{sha}`, SHA-256 bộ đầu vào build `{digest}`.\n\n")
        f.write("| Build | Ca | Kết quả | Raw log |\n|---|---|---|---|\n")
        for label, case, verdict, path in rows:
            f.write(f"| {label} | {case} | {verdict} | [{path}]({path}) |\n")
    return int(any(row[2] != "PASS" for row in rows))


if __name__ == "__main__":
    raise SystemExit(main())
