"""Separate trace build. Verify both data and actual paired I/O on xv6."""
import argparse
import re
import shlex
import subprocess as sp
import tempfile
from pathlib import Path

import quang_cpus4 as q
import quang_week06 as w


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output", required=True, type=Path)
    ap.add_argument("--cpus", type=int, choices=(1, 4), default=4)
    args = ap.parse_args()
    cpus = args.cpus
    dest = args.output.resolve()
    dest.mkdir(parents=True, exist_ok=False)
    sha = w.output(["git", "rev-parse", "HEAD"])
    with tempfile.TemporaryDirectory() as tmp:
        tree = Path(tmp) / "src"
        sp.run(["git", "clone", "-q", "--shared", "--no-checkout", str(w.ROOT), str(tree)], check=True)
        sp.run(["git", "checkout", "-q", "--detach", sha], cwd=tree, check=True)
        build = ["make", "-j4", "RA=1", f"CPUS={cpus}", "TRACE=1", "SELFTEST=0", "kernel/kernel", "fs.img"]
        with (dest / "build.log").open("w") as log:
            print(sha, shlex.join(build), file=log, flush=True)
            sp.run(build, cwd=tree, stdout=log, stderr=sp.STDOUT, check=True, timeout=240)
        cmd = w.qemu_args(tree/"kernel/kernel", tree/"fs.img", cpus)
        with (dest / "trace.log").open("wb", buffering=0) as log:
            log.write(f"SHA={sha}\n{shlex.join(cmd)}\n".encode())
            proc = sp.Popen(cmd, stdin=sp.PIPE, stdout=sp.PIPE, stderr=sp.STDOUT, bufsize=0)
            c = w.Console(proc, log, 180)
            try:
                boot = c.until(b"$ ").decode(errors="replace")
                q.require(sorted(re.findall(r"^hart (\d+) starting$", boot, re.M)) == list(map(str, range(1, cpus))) and "init: starting sh" in boot, "boot")
                data = q.shell(c, "cachecheck")
                q.check_lines(data, ["PASS: 64 KiB, 3 repeated reads, EOF",
                                     "PASS: 4 readers, each reading 64 KiB 3 times",
                                     "CACHECHECK PASSED"])
                pairs = re.findall(r"^READ_AHEAD_PAIR first=(\d+) second=(\d+)$", data, re.M)
                q.require(pairs and all(int(b) == int(a)+1 for a,b in pairs), "missing or invalid pair")
                result = f"PASS paired I/O: {len(pairs)} requests; cachecheck verified all bytes and EOF"
                print(result)
                log.write(("\n"+result+"\n").encode())
            finally:
                c.selector.close()
                if proc.poll() is None:
                    proc.terminate()
                    try:
                        proc.wait(5)
                    except sp.TimeoutExpired:
                        proc.kill()
                        proc.wait()
                proc.stdin.close()
                proc.stdout.close()


if __name__ == "__main__":
    main()
