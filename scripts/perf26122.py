"""Run from a full Git checkout. Fresh snapshots, no changes to tracked logs."""
import argparse
import csv
import os
import re
import shlex
import statistics as st
import subprocess as sp
import sys
import tempfile
from pathlib import Path

import quang_cpus4 as q
import quang_week06 as w

V1 = "710c8bb8b1acc0686e27a301fd618a5897ee4709"


def p02(dest, version, sha, config, run, kernel, disk):
    cmd = w.qemu_args(kernel, disk, 4)
    name = f"{version}-{config}-r{run:02}.log"
    with (dest / name).open("xb", buffering=0) as log:
        def note(line):
            log.write(f"\n[host {w.utc()}] {line}\n".encode())
        note(f"source={sha} CPUS=4 RA={config[-1]} SELFTEST=0 run={run}")
        note(f"kernel_sha256={w.sha256(kernel)} fs_sha256={w.sha256(disk)}")
        note(shlex.join(cmd))
        p = sp.Popen(cmd, stdin=sp.PIPE, stdout=sp.PIPE, stderr=sp.STDOUT, bufsize=0)
        c = w.Console(p, log, 180)
        try:
            boot = c.until(b"$ ").decode(errors="replace")
            q.require(sorted(re.findall(r"^hart (\d+) starting$", boot, re.M)) == ["1","2","3"], "boot")
            q.check_lines(q.shell(c, "p02bench setup"), ["p02bench: created p02data, size=98304 bytes"])
            output = q.shell(c, "p02bench run")
            q.check_lines(output, ["P02_RESULT", "passes: 200", "bytes_read: 19660800"])
            vals = re.findall(r"^(\w+): (\d+)$", output, re.M)
            v = {k: int(n) for k, n in vals}
            q.require(len(vals) == len(v) and v["elapsed_ticks"] > 0, "bad counters")
            for src in ("demand", "read_ahead"):
                q.require(v[src+"_lookups"] == v[src+"_lookup_hits"] + v[src+"_lookup_misses"]
                          + v.get(src+"_skips", 0), "lookup mismatch")
            q.require(v["demand_disk_reads"] + v["read_ahead_disk_reads"] == v["total_disk_reads"], "disk mismatch")
            q.require((v["read_ahead_lookups"] > 0) == (config == "C1"), "RA mismatch")
            note("benchmark_status: PASS")
            return dict(version=version, sha=sha, config=config, run=run, log=name, **v)
        except Exception as exc:
            note(f"FAIL: {exc}")
            raise
        finally:
            c.selector.close()
            if p.poll() is None:
                p.terminate()
                try:
                    p.wait(5)
                except sp.TimeoutExpired:
                    p.kill()
                    p.wait()
            p.stdin.close()
            p.stdout.close()


def summarize(out, n):
    lines = ["# Kết quả đo trên 4 CPU", "", "Mỗi dòng ghi trung bình ± độ lệch chuẩn mẫu và trung vị.",
             "", "| Bản | Cấu hình | Chỉ số | Pha | n | TB ± s | Trung vị |",
             "|---|---|---|---|---:|---:|---:|"]
    def add(version, config, metric, phase, values):
        x = list(map(float, values))
        q.require(len(x) == n, "incomplete samples")
        lines.append(f"| {version} | {config} | {metric} | {phase} | {n} | "
                     f"{st.mean(x):.3f} ± {st.stdev(x):.3f} | {st.median(x):.3f} |")
    for version in ("V1", "V2"):
        with (out/version/"samples.csv").open() as f:
            data = list(csv.DictReader(f))
        q.require(len(data) == 8*n and all(r["status"] == "PASS" for r in data), "bench failure")
        for test, key in [("P01", "mib_s"), ("P04", "total_failed"), ("P04", "total_acquires")]:
            for phase in ("cold", "warm"):
                for config in ("B0", "C0"):
                    add(version, config, test+" "+key, phase,
                        [r[key] for r in data if (r["test"],r["phase"],r["config"]) == (test,phase,config)])
    with (out/"p02.csv").open() as f:
        data = list(csv.DictReader(f))
    for version in ("V1", "V2"):
        for config in ("C0", "C1"):
            for key in ("elapsed_ticks", "read_ahead_lookups", "total_disk_reads"):
                add(version, config, "P02 "+key, "seq",
                    [r[key] for r in data if (r["version"],r["config"]) == (version,config)])
    lines += ["", "V1 và V2 có lần đo B0 riêng. P01 càng cao càng tốt. P04 và thời gian P02 càng thấp càng tốt.",
              "So sánh C0 với C1 trong cùng phiên bản để đánh giá đọc trước. Xem manifest.json để đối chiếu SHA."]
    summary = "\n".join(lines) + "\n"
    (out/"summary.md").write_text(summary)
    print(summary)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output", required=True, type=Path)
    ap.add_argument("--runs", type=int, default=5)
    args = ap.parse_args()
    n = args.runs
    q.require(n >= 5, "need at least five samples")
    out = args.output.resolve()
    os.chdir(w.ROOT)
    refs = {"V1": V1, "V2": w.output(["git","rev-parse","HEAD"])}
    prefix = os.getenv("TOOLPREFIX","riscv64-linux-gnu-")
    tools = {t:w.output([t,"--version"]).splitlines()[0] for t in
             ("qemu-system-riscv64", prefix+"gcc", "make", "git")}
    for sha in (*refs.values(), q.B0):
        w.output(["git","cat-file","-e",sha+"^{commit}"])
    hashes = [w.output(["git","rev-parse",s+":user/p02bench.c"]) for s in refs.values()]
    q.require(hashes[0] == hashes[1], "P02 program changed")
    out.mkdir(parents=True, exist_ok=False)
    w.write_json(out/"manifest.json", dict(start=w.utc(), refs=refs, B0=q.B0, tools=tools,
                 samples=n, cpus=4, p02_git_blob=hashes[0], runner=w.sha256(Path(__file__))))
    for version, sha in refs.items():
        sp.run([sys.executable,"scripts/quang_cpus4.py","--suite","bench","--sha",sha,
                "--bench-repeats",str(n),"--output",str(out/version)],check=True)
    with tempfile.TemporaryDirectory() as tmp, (out/"p02.csv").open("x",newline="") as f:
        images = {}
        for version, sha in refs.items():
            tree = Path(tmp)/version
            tree.mkdir()
            for config in ("C0","C1"):
                images[version,config] = q.prepare(tree,out,config,"P02",sha,sha,prefix)
        writer = None
        order = list(images)
        for i in range(n):
            for version,config in order[i%4:]+order[:i%4]:
                row = p02(out,version,refs[version],config,i+1,*images[version,config])
                if writer is None:
                    writer = csv.DictWriter(f,fieldnames=list(row))
                    writer.writeheader()
                writer.writerow(row)
                f.flush()
                print(version,config,i+1,row["elapsed_ticks"],"ticks",flush=True)
    summarize(out,n)


if __name__ == "__main__":
    main()
