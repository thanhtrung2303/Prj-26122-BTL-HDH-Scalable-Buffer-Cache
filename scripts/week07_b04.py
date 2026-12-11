"""Run B04 against the tagged B0 kernel in a private temporary build."""
from datetime import datetime
from pathlib import Path
import shutil
import subprocess as sp
import tempfile

from week07_test import NORMAL, OUT, ROOT, boot, git


def main():
    tag = "xv6-b0-26122"
    baseline = git("rev-parse", tag + "^{commit}")
    source = git("rev-parse", "HEAD")
    cmd, seconds, cases = next(row for row in NORMAL if row[0] == "rwtest")
    OUT.mkdir(parents=True, exist_ok=True)
    run = Path(tempfile.mkdtemp(prefix=datetime.now().strftime("b04-b0-%Y%m%d-%H%M%S-"), dir=OUT))
    print(run.relative_to(ROOT), flush=True)
    with tempfile.TemporaryDirectory() as tmp, (run / "B0-B04.log").open("x") as log:
        build = Path(tmp)
        log.write(f"B0 tag={tag} kernel_source_sha={baseline}\nrwtest_source_sha={source}\n")
        log.flush()
        with tempfile.TemporaryFile() as archive:
            sp.run(["git", "archive", baseline], cwd=ROOT, stdout=archive, check=True)
            archive.seek(0)
            sp.run(["tar", "-xf", "-", "-C", tmp], stdin=archive, check=True)
        (build / "user/rwtest.c").write_bytes(
            sp.check_output(["git", "show", source + ":user/rwtest.c"], cwd=ROOT))
        # Register the binary before make expands the prerequisites of fs.img.
        makefile = build / "Makefile"
        original = makefile.read_text()
        target = "fs.img: mkfs/mkfs README $(UPROGS)"
        if original.count(target) != 1:
            raise RuntimeError("unexpected baseline fs.img rule")
        makefile.write_text(original.replace(target, "UPROGS += $U/_rwtest\n\n" + target))
        flags = ["CPUS=4"]
        sp.run(["make", "-j4", *flags, "kernel/kernel", "fs.img"], cwd=build,
               stdout=log, stderr=sp.STDOUT, check=True)
        shutil.copyfile(build / "fs.img", build / "initial.img")
        result = boot(build, flags, cmd, seconds, cases, log)
        print("B0 B04", result["B04"], file=log)
        print("B0 B04", result["B04"])
        return int(result["B04"] != "PASS")


if __name__ == "__main__":
    raise SystemExit(main())
