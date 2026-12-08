#!/usr/bin/env python3
"""R08 read-ahead trace and counter acceptance on CPU4."""
import hashlib
import os
from pathlib import Path
import re
import select
import shutil
import signal
import subprocess as sp
import tempfile
import time
from datetime import datetime

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/week07/cpus4"


def git(*args):
    return sp.check_output(["git", *args], cwd=ROOT, text=True).strip()


def snapshot(dest):
    names = git(
        "ls-files", "-co", "--exclude-standard", "-z",
        "--", "kernel", "user", "mkfs", "Makefile", "README"
    ).split("\0")

    digest = hashlib.sha256()
    for name in sorted(set(filter(None, names))):
        src = ROOT / name
        if not src.is_file():
            continue
        dst = dest / name
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
        digest.update(name.encode() + b"\0")
        digest.update(hashlib.sha256(dst.read_bytes()).digest())
    return digest.hexdigest()


def read_until(proc, log, buffer, timeout=60):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        remaining = deadline - time.monotonic()
        ready, _, _ = select.select([proc.stdout], [], [], remaining)
        if not ready:
            break
        data = os.read(proc.stdout.fileno(), 16384)
        if not data:
            raise RuntimeError(f"QEMU exited early: {proc.poll()}")
        buffer.extend(data)
        log.write(data.decode(errors="replace"))
        log.flush()
        if b"panic:" in buffer:
            raise RuntimeError("kernel panic")
        if buffer.endswith(b"$ "):
            return
    raise TimeoutError("guest prompt timeout")


def verify_qemu(output):
    lines = re.findall(r"^qemu-system-riscv64 [^\n]+", output, re.M)
    if len(lines) != 1 or re.findall(r" -smp (\d+)\b", lines[0]) != ["4"]:
        raise RuntimeError("QEMU command missing or not exactly -smp 4")


def run_guest(build, flags, log):
    shutil.copyfile(build / "initial.img", build / "fs.img")

    command = ["make", "--no-print-directory", "qemu", *flags]
    log.write("QEMU_COMMAND=" + " ".join(command) + "\n")
    log.flush()

    proc = sp.Popen(
        command, cwd=build, stdin=sp.PIPE, stdout=sp.PIPE,
        stderr=sp.STDOUT, start_new_session=True
    )
    buffer = bytearray()

    try:
        read_until(proc, log, buffer, 60)
        output = buffer.decode(errors="replace").replace("\r", "")
        verify_qemu(output)

        commands = [
            ("cache_stat reset", None),
            ("d04test", "D04 PASS: 16 sequential blocks, data and EOF verified"),
            ("d07test", "D07 PASS: EOF verified for all sizes"),
            ("d08test", "D08 PASS: 16 blocks, indirect boundary, EOF and file size"),
            ("cache_stat", "read_ahead_hit_ratio:"),
        ]

        for command_text, expected in commands:
            log.write(f"\n===== GUEST COMMAND: {command_text} =====\n")
            log.flush()
            proc.stdin.write((command_text + "\n").encode())
            proc.stdin.flush()

            before = len(buffer)
            read_until(proc, log, buffer, 180)
            new_output = buffer[before:].decode(errors="replace").replace("\r", "")

            if expected and expected not in new_output:
                raise RuntimeError(
                    f"{command_text}: expected output not found: {expected}"
                )

            if re.search(r"(?m)^D0[478] FAIL|^FAIL[: ]|^panic:", new_output):
                raise RuntimeError(f"guest test failed: {command_text}")

        output = buffer.decode(errors="replace").replace("\r", "")
        verify_qemu(output)
        return output

    finally:
        if proc.poll() is None:
            try:
                proc.stdin.write(b"\x01x")
                proc.stdin.flush()
                proc.wait(timeout=10)
            except Exception:
                try:
                    os.killpg(proc.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                proc.wait()


def check_r08(config, output):
    triggers = re.findall(
        r"^READ_AHEAD_TRIGGER .*window=(\d+)$", output, re.M
    )
    slots = re.findall(
        r"^READ_AHEAD_DATA .*slot=(\d+)$", output, re.M
    )

    def counter(name):
        match = re.search(rf"^{name}: (\d+)$", output, re.M)
        if not match:
            raise RuntimeError(f"missing counter: {name}")
        return int(match.group(1))

    lookups = counter("read_ahead_lookups")
    disk_reads = counter("read_ahead_disk_reads")

    if config == "C0":
        if triggers or slots or lookups != 0 or disk_reads != 0:
            raise RuntimeError(
                "C0 expected zero trace, zero read-ahead lookups and disk reads"
            )
        return (
            "PASS",
            "0 triggers; 0 data events; 0 read-ahead lookups; "
            "0 read-ahead disk reads"
        )

    if not triggers or lookups == 0:
        raise RuntimeError("C1 did not activate read-ahead")

    if any(int(window) > 2 for window in triggers):
        raise RuntimeError("C1 window exceeds 2 blocks")

    if any(int(slot) not in (1, 2) for slot in slots):
        raise RuntimeError("C1 has data slot outside 1..2")

    counts = []
    active = None
    for line in output.splitlines():
        if line.startswith("READ_AHEAD_TRIGGER "):
            if active is not None:
                counts.append(active)
            active = 0
        elif line.startswith("READ_AHEAD_DATA "):
            if active is None:
                raise RuntimeError("data trace without activation")
            active += 1

    if active is not None:
        counts.append(active)

    if not counts or max(counts) > 2:
        raise RuntimeError("more than 2 data blocks in one activation")

    return (
        "PASS",
        f"{len(triggers)} triggers; {len(slots)} data events; "
        f"{lookups} read-ahead lookups; {disk_reads} read-ahead disk reads"
    )


def main():
    sha = git("rev-parse", "HEAD")
    status = git("status", "--short")
    OUT.mkdir(parents=True, exist_ok=True)

    run = Path(tempfile.mkdtemp(
        prefix="r08-" + datetime.now().strftime("%Y%m%d-%H%M%S-"),
        dir=OUT
    ))

    print(f"R08_OUTPUT={run.relative_to(ROOT)}", flush=True)
    rows = []

    with tempfile.TemporaryDirectory(prefix="week7-r08-") as temp:
        source = Path(temp) / "source"
        digest = snapshot(source)

        for ra in (0, 1):
            config = f"C{ra}"
            build = Path(temp) / config
            shutil.copytree(source, build)

            flags = [
                "CPUS=4", f"RA={ra}", "TRACE=1", "SELFTEST=0"
            ]
            header = (
                f"SOURCE_SHA={sha}\n"
                f"BUILD_INPUTS_SHA256={digest}\n"
                f"CONFIG={config}\n"
                f"CPUS=4 RA={ra} TRACE=1 SELFTEST=0\n"
                f"WORKING_TREE:\n{status or 'clean'}\n"
                f"QEMU_VERSION="
                f"{sp.check_output(['qemu-system-riscv64', '--version'], text=True).splitlines()[0]}\n"
            )

            build_log = run / f"r08-{config.lower()}-build.log"
            build_cmd = [
                "make", "-j4", *flags, "kernel/kernel", "fs.img"
            ]

            with build_log.open("w") as log:
                log.write(header + "BUILD_COMMAND=" + " ".join(build_cmd) + "\n")
                try:
                    sp.run(
                        build_cmd, cwd=build, stdout=log,
                        stderr=sp.STDOUT, check=True, timeout=240
                    )
                    shutil.copyfile(build / "fs.img", build / "initial.img")
                except Exception as err:
                    log.write(f"\nBUILD FAIL: {err}\n")
                    rows.append((config, "FAIL", "build failed", build_log.name))
                    print(config, "BUILD FAIL", err, flush=True)
                    continue

            log_path = run / f"r08-{config.lower()}.log"
            try:
                with log_path.open("w") as log:
                    log.write(header)
                    output = run_guest(build, flags, log)
                    verdict, detail = check_r08(config, output)
                    log.write(f"\nR08 {config} {verdict}: {detail}\n")

                rows.append((config, verdict, detail, log_path.name))
                print(f"R08 {config} {verdict}: {detail}", flush=True)

            except Exception as err:
                with log_path.open("a") as log:
                    log.write(f"\nR08 {config} FAIL: {err}\n")
                rows.append((config, "FAIL", str(err), log_path.name))
                print(f"R08 {config} FAIL: {err}", flush=True)

    with (run / "summary.md").open("w") as summary:
        summary.write(
            "# R08 – Read-ahead trace and counters, CPU4\n\n"
            f"- Source HEAD: `{sha}`\n"
            f"- Build inputs SHA-256: `{digest}`\n"
            f"- Working tree: `{status or 'clean'}`\n"
            "- Common flags: `CPUS=4 TRACE=1 SELFTEST=0`\n\n"
            "| Config | Result | Details | Raw log |\n"
            "|---|---|---|---|\n"
        )
        for config, verdict, detail, path in rows:
            summary.write(
                f"| {config} | {verdict} | {detail} | [{path}]({path}) |\n"
            )

    print(f"SUMMARY={run.relative_to(ROOT)}/summary.md", flush=True)
    return int(len(rows) != 2 or any(row[1] != "PASS" for row in rows))


if __name__ == "__main__":
    raise SystemExit(main())
