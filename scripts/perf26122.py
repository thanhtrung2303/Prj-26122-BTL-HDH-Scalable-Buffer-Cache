"""Run from a full Git checkout. Fresh snapshots, no changes to tracked logs."""
import argparse
import csv
import os
import re
import shlex
import statistics as st
import subprocess as sp
import shutil
import tempfile
from pathlib import Path

import quang_cpus4 as q
import quang_week06 as w

V4 = "dbf778282603f1d7bac8f6a6f104a97b7b268c42"


def p02(dest, version, sha, config, run, kernel, disk, cpus):
    cmd = w.qemu_args(kernel, disk, cpus)
    name = f"{version}-{config}-r{run:02}.log"
    with (dest / name).open("xb", buffering=0) as log:
        def note(line):
            log.write(f"\n[host {w.utc()}] {line}\n".encode())
        note(f"source={sha} CPUS={cpus} RA={config[-1]} SELFTEST=0 run={run}")
        note(f"kernel_sha256={w.sha256(kernel)} fs_sha256={w.sha256(disk)}")
        note(shlex.join(cmd))
        p = sp.Popen(cmd, stdin=sp.PIPE, stdout=sp.PIPE, stderr=sp.STDOUT, bufsize=0)
        c = w.Console(p, log, 180)
        try:
            boot = c.until(b"$ ").decode(errors="replace")
            q.require(sorted(re.findall(r"^hart (\d+) starting$", boot, re.M)) == list(map(str, range(1, cpus))) and "init: starting sh" in boot, "boot")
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
            return dict(cpus=cpus, version=version, sha=sha, config=config, run=run, log=name, **v)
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


def rotate(seq, i):
    start = i % len(seq)
    return seq[start:] + seq[:start]


def build_images(out, tmp, refs, cpus, prefix):
    # Keep only the executables and initial disks, one disposable checkout at a time.
    images = {}
    shared = tmp / "common.img"
    for version, sha in refs.items():
        kinds = [("P04", "B0" if version == "B0" else "C0"),
                 ("P01", "B0" if version == "B0" else "C0")]
        if version != "B0":
            kinds += [("P02", "C0"), ("P02", "C1")]
        for test, cfg in kinds:
            with tempfile.TemporaryDirectory(dir=tmp) as td:
                kernel, disk = q.prepare(Path(td), out, cfg, test, sha, refs["V5"], prefix, cpus)
                stem = tmp / f"{version}-{test}-{cfg}"
                exe = Path(shutil.copyfile(kernel, stem.with_suffix(".elf")))
                if test == "P02":
                    image = Path(shutil.copyfile(disk, stem.with_suffix(".img")))
                else:
                    if version == "B0" and test == "P04":
                        shutil.copyfile(disk, shared)
                    q.require(shared.is_file(), "missing common image")
                    image = shared
                images[version, test, cfg] = (exe, image)
    return images


def series(out, cpus, n, refs, prefix):
    out.mkdir()
    with tempfile.TemporaryDirectory(prefix="xv6-v5-") as td:
        images = build_images(out, Path(td), refs, cpus, prefix)
        disks = {img: w.sha256(img) for _, img in images.values()}
        w.write_json(out/"images.json", {
            "/".join(key): {"kernel": w.sha256(k), "disk": disks[d], "sha": refs[key[0]]}
            for key, (k, d) in images.items()})
        with (out/"samples.csv").open("x", newline="") as f, (out/"p02.csv").open("x", newline="") as g:
            writer = csv.DictWriter(f, fieldnames=["version"] + w.COLUMNS)
            writer.writeheader()
            seq = None
            for i in range(n):
                for case in (("P01","P04") if i % 2 == 0 else ("P04","P01")):
                    for ver in rotate(list(refs), i + int(case == "P04")):
                        cfg = "B0" if ver == "B0" else "C0"
                        rows = q.run_case(out, cfg, refs[ver], case, cpus, i+1, *images[ver,case,cfg], 180)
                        for row in rows:
                            writer.writerow(dict(version=ver, **row))
                        f.flush()
                        q.require(len(rows) == 2 and all(r["status"] == "PASS" for r in rows),
                                  f"{case} failure: {rows}")
                order = [("V4","C0"), ("V5","C1"), ("V4","C1"), ("V5","C0")]
                for ver, cfg in rotate(order, i):
                    row = p02(out, ver, refs[ver], cfg, i+1, *images[ver,"P02",cfg], cpus)
                    if seq is None:
                        seq = csv.DictWriter(g, fieldnames=list(row))
                        seq.writeheader()
                    seq.writerow(row)
                    g.flush()
                    print(cpus, ver, cfg, i+1, row["elapsed_ticks"], "ticks", flush=True)
        q.require(all(w.sha256(k) == v for k, v in disks.items()), "disk changed")


def summarize(out, n, cpus):
    with (out/"samples.csv").open() as f:
        data = list(csv.DictReader(f))
    with (out/"p02.csv").open() as f:
        seq = list(csv.DictReader(f))
    q.require(len(data) == 12*n and len(seq) == 4*n, "wrong sample count")
    q.require(all(r["status"] == "PASS" and int(r["bytes"]) == w.PAYLOAD for r in data), "P01/P04 failed")
    q.require(all(int(r["cpus"]) == cpus for r in data+seq), "CPU mismatch")
    q.require(all(int(r["passes"]) == 200 and int(r["bytes_read"]) == 19660800 for r in seq), "P02 bytes")
    lines = [f"# xv6-riscv · {cpus} CPU · {n} lần mỗi điểm", "",
             "| Chỉ số | Pha | Bản | TB ± độ lệch chuẩn mẫu | Trung vị |",
             "|---|---|---|---:|---:|"]
    metrics = {}
    def add(test, key, phase, label, rows):
        q.require(sorted(int(r["run" if test == "P02" else "repeat"]) for r in rows)
                  == list(range(1,n+1)), "missing or duplicate run")
        values = [float(r[key]) for r in rows]
        metrics[test, key, phase, label] = values
        lines.append(f"| {test} {key} | {phase} | {label} | {st.mean(values):.3f} ± "
                     f"{st.stdev(values):.3f} | {st.median(values):.3f} |")
    for test, keys in [("P01", ["mib_s"]), ("P04", ["total_failed", "total_acquires",
                     "bucket_failed", "eviction_failed", "lru_clock_failed"])]:
        for key in keys:
            for phase in ("cold","warm"):
                for ver in ("B0","V4","V5"):
                    add(test, key, phase, ver, [r for r in data if
                        (r["test"],r["phase"],r["version"]) == (test,phase,ver)])
    for key in ("elapsed_ticks","read_ahead_lookups","total_disk_reads"):
        for ver in ("V4","V5"):
            for cfg in ("C0","C1"):
                add("P02", key, "seq", ver+"-"+cfg, [r for r in seq if
                    (r["version"],r["config"]) == (ver,cfg)])
    summary = [f"## {cpus} CPU", "", "| Chỉ số | So sánh | Trước | Sau | Thay đổi | Nhận xét |",
               "|---|---|---:|---:|---:|---|"]
    def compare(test, key, phase, a, b, lower, fn=st.mean):
        x, y = (fn(metrics[test,key,phase,k]) for k in (a,b))
        change = f"{(y/x-1)*100:+.2f}%" if x else "n/a"
        result = "Bằng nhau" if x == y else ("Tốt hơn" if (y < x) == lower else "Kém hơn")
        if test == "P04" and cpus == 1:
            result = "Đối chứng 1 CPU"
        summary.append(f"| {test} {phase} | {a} → {b} | {x:.3f} | {y:.3f} | {change} | {result} |")
    for phase in ("cold","warm"):
        for test, key, lower in [("P01","mib_s",False), ("P04","total_failed",True)]:
            for old in ("B0","V4"):
                compare(test,key,phase,old,"V5",lower)
    for a,b in [("V4-C0","V4-C1"), ("V5-C0","V5-C1"), ("V4-C1","V5-C1")]:
        compare("P02","elapsed_ticks","seq",a,b,True,st.median)
    (out/"summary.md").write_text("\n".join(lines+[""]+summary)+"\n")
    return summary, metrics


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--runs", type=int, default=10)
    ap.add_argument("--previous", default=V4)
    args = ap.parse_args()
    n = args.runs
    q.require(n >= 5, "need at least five samples")
    out = args.output.resolve()
    os.chdir(w.ROOT)
    prefix = os.getenv("TOOLPREFIX","riscv64-linux-gnu-")
    refs = {"B0": q.B0, "V4": w.output(["git","rev-parse",args.previous+"^{commit}"]),
            "V5": w.output(["git","rev-parse","HEAD"])}
    q.require(len(set(refs.values())) == 3, "expected three distinct commits")
    for sha in refs.values():
        w.output(["git","cat-file","-e",sha+"^{commit}"])
    tools = {t:w.output([t,"--version"]).splitlines()[0] for t in
             ("qemu-system-riscv64", prefix+"gcc", "make", "git")}
    fixed = ["user/p02bench.c","tests/week06/w6bench.c","tests/week06/p04-locks.patch"]
    for path in fixed:
        q.require(w.output(["git","rev-parse",refs["V4"]+":"+path]) ==
                  w.output(["git","rev-parse",refs["V5"]+":"+path]), "fixture changed: "+path)
    out.mkdir(parents=True, exist_ok=False)
    w.write_json(out/"manifest.json", dict(start=w.utc(), refs=refs, tools=tools, samples=n,
                 cpus=[1,4], hashes={s:w.sha256(Path(s)) for s in fixed+["scripts/perf26122.py",
                 "scripts/quang_week06.py","scripts/quang_cpus4.py"]}))
    summary = ["# So sánh B0, V4 và V5", "",
               "V4 có 13 bucket, V5 có 97 bucket. Cả hai dùng 30 buffer. P04 đếm số vòng thử spinlock thất bại, không đếm số lần quét lại khi chọn buffer.", "",
               "P01 dùng MiB/s trung bình. P04 dùng số lần thử khóa thất bại trung bình. "
               "Hai phép đo dùng cùng ảnh đĩa, đọc trước tắt. P02 dùng trung vị tick khi tắt (C0) và bật (C1).",
               "P04 trên 1 CPU thường bằng 0. Đánh giá tranh chấp trên 4 CPU. "
               "Các nhận xét chỉ mô tả chiều thay đổi, cần xem độ phân tán trong từng thư mục.", ""]
    metrics = {}
    for cpus in (1,4):
        sub = out/f"cpus{cpus}"
        series(sub, cpus, n, refs, prefix)
        lines, metrics[cpus] = summarize(sub, n, cpus)
        summary.extend(lines+[""])
    summary += ["## Tỷ số thông lượng P01 với cùng 4 tiến trình đọc", "",
                "| Bản | Pha | 1 CPU | 4 CPU | 4 CPU / 1 CPU |", "|---|---|---:|---:|---:|"]
    for label in ("B0","V4","V5"):
        for phase in ("cold","warm"):
            x,y = [st.mean(metrics[c]["P01","mib_s",phase,label]) for c in (1,4)]
            summary.append(f"| {label} | {phase} | {x:.3f} | {y:.3f} | {y/x:.3f}× |")
    report = "\n".join(summary)+"\n"
    (out/"summary.md").write_text(report)
    print(report)


if __name__ == "__main__":
    main()
