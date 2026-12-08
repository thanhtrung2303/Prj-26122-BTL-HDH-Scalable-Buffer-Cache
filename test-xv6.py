#!/usr/bin/env python3

#
# python script that tests xv6 without having to boot it and type to its shell
#
# ./test-xv6.py usertests  (runs usertests)
# ./test-xv6.py -q usertests (runs the quick tests of usertests)
# ./test-xv6.py crash  (runs the crash tests)
# ./test-xv6.py log (runs the log crash test)

import argparse, os, inspect, re, signal, subprocess, sys, time
from subprocess import run

sys.stdout.reconfigure(line_buffering=True)

parser = argparse.ArgumentParser()
parser.add_argument('testrex', help="test name or regular expression")
parser.add_argument("-q", action='store_true', help="usertests quick")
args = parser.parse_args()

class QEMU(object):

    def __init__(self, reset=False, target="qemu"):
        if reset:
            self.build_xv6()
            self.reset_fs()
        q = ["make", target]
        self.proc = subprocess.Popen(q, stdin=subprocess.PIPE,
                                      stdout=subprocess.PIPE,
                                      stderr=subprocess.STDOUT)
        os.set_blocking(self.proc.stdout.fileno(), False)
        self.output = ""
        self.outbytes = bytearray()
        self.reported = 0
        time.sleep(1)

    def reset_fs(self):
        try:
            run(["rm", "-f", "fs.img"], check=True)
            run(["make", "fs.img"], check=True)
        except subprocess.CalledProcessError as e:
            print(f"Command failed with exit code {e.returncode}")

    def build_xv6(self):
        try:
            run(["make", "kernel/kernel"], check=True)
        except subprocess.CalledProcessError as e:
            print(f"Command failed with exit code {e.returncode}")

    def save_output(self):
      try:
        with open("test-xv6.out", "w") as f:
            f.write(self.output)
            f.close()
      except OSError as e:
        print("Provided a bad results path. Error:", e)     
        
    def cmd(self, c):
        if isinstance(c, str):
            c = c.encode('utf-8')
        self.proc.stdin.write(c)
        self.proc.stdin.flush()
        
    def crash(self):
        ps = run(['ps', '-opid', '--no-headers', '--ppid', str(self.proc.pid)], stdout=subprocess.PIPE, encoding='utf8')
        kids = [int(line) for line in ps.stdout.splitlines()]
        if len(kids) == 0:
            print("no qemu")
            sys.exit(1)
        print("kill", kids[0])
        os.kill(kids[0], signal.SIGKILL)

    def stop(self):
        self.proc.terminate()

    def read(self):
        while True:
            try:
                buf = os.read(self.proc.stdout.fileno(), 4096)
            except BlockingIOError:
                break
            if len(buf) == 0:  # qemu exited
                break
            self.outbytes.extend(buf)
        self.output = self.outbytes.decode("utf-8", "replace")

    def lines(self):
        return self.output.splitlines()

    def error(self, *regexps):
        print("FAIL: match failed", regexps)
        self.save_output()
        self.stop()
        sys.exit(1)

    def match(self, *regexps, exit=True):
        found = False
        for line in self.lines():
            if any(re.match(r, line) for r in regexps):
                print(line)
                found = True
        if not found and exit:
            self.error(*regexps)
        return found

    # Print the lines matching regexp that have arrived since the last
    # call.  A trailing partial line is left for the next call, so that
    # each line is printed once, after all of it has been read.
    def progress(self, regexp):
        end = self.output.rfind("\n") + 1
        if end <= self.reported:
            return
        for line in self.output[self.reported:end].splitlines():
            if re.match(regexp, line):
                print(line)
        self.reported = end

    def monitor(self, *regexps, progress="", timeout):
        deadline = time.time() + timeout
        while True:
            time.sleep(1)
            timeleft = deadline - time.time()
            if timeleft < 0:
                self.error(*regexps)
            self.read()
            if progress:
                self.progress(progress)
            if self.match(*regexps, exit=False):
                return

def crash_log():
    q = QEMU(reset=True, target="qemu-log-crash-test")
    q.monitor(r'^\$ ', timeout=30)
    q.cmd("echo recovered-log-data > recovery-test\n")
    q.monitor('^log crash test: header committed$', timeout=30)
    q.crash()
    q.proc.wait(timeout=10)

def recover_log():
    q = QEMU()
    q.monitor('^recovering tail ', timeout=30)
    q.monitor(r'^\$ ', timeout=30)
    q.cmd("cat recovery-test\n")
    # The crash interrupts echo before its separate newline write.
    q.monitor(r'^recovered-log-data\$ ', timeout=30)
    q.stop()

def forphan():
    q = QEMU(True)
    q.cmd("forphan\n")
    q.monitor('wait', timeout=30)
    q.crash()
    q.stop()

def dorphan():
    q = QEMU(True)
    q.cmd("dorphan\n")
    q.monitor('wait', timeout=30)
    q.crash()
    q.stop()

def recover_orphan():
    q = QEMU()
    q.monitor('^ireclaim', timeout=30)
    q.stop()

def test_log():
    print("Test recovery of log")
    crash_log()
    recover_log()
    print("OK")

def test_forphan():
    print("Test recovery of an orphaned file")
    forphan()
    recover_orphan()
    print("OK")

def test_dorphan():
    print("Test recovery of an orphaned file")
    dorphan()
    recover_orphan()
    print("OK")

def test_crash():
    test_log()
    test_forphan()
    test_dorphan()

def test_retest():
    ra = os.environ.get("RA", "1")
    config = "C0" if ra == "0" else "C1"
    source_sha = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], text=True).strip()
    qemu_version = subprocess.check_output(
        ["qemu-system-riscv64", "--version"], text=True).splitlines()[0]
    print("Test B04/D01/D02/D03/D04/D07/D08", config, "on Linux")
    q = QEMU(True)
    tests = [
        ("rwtest", '^=== ALL TESTS PASSED ===', "B04 rwtest"),
        ("cachecheck", '^CACHECHECK PASSED$', "D01/D02 cachecheck"),
        ("d03test", '^D03 PASS: all tests', "D03 (20 rounds per scenario)"),
        ("d04test", '^D04 PASS:', "D04 sequential read"),
        ("d07test", '^D07 PASS: EOF verified', "D07 EOF boundaries"),
        ("d08test", '^D08 PASS: 16 blocks', "D08 direct/indirect"),
    ]
    try:
        for command, success, label in tests:
            print("Run", command, "=>", label)
            q.cmd(command + "\n")
            q.monitor(success, progress=success, timeout=180)
            print("PASS:", label)
    finally:
        q.read()
        with open("retest-linux.log", "w") as f:
            f.write("SOURCE_SHA=" + source_sha + "\n")
            f.write("CONFIG=" + config + " READ_AHEAD_ENABLED=" + ra + " CPUS=3\n")
            f.write("QEMU=" + qemu_version + "\n")
            f.write(q.output)
        q.stop()
    print("Linux retest log saved: retest-linux.log")

def test_r08():
    ra = os.environ.get("RA", "1")
    trace = os.environ.get("TRACE", "0")
    if ra not in ("0", "1") or trace != "1":
        print("R08 requires RA=0 or RA=1 and TRACE=1")
        sys.exit(1)

    config = "C0" if ra == "0" else "C1"
    source_sha = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], text=True).strip()
    qemu_version = subprocess.check_output(
        ["qemu-system-riscv64", "--version"], text=True).splitlines()[0]
    print("R08", config, "READ_AHEAD_ENABLED=" + ra, "CPUS=3", "TRACE=1")
    q = QEMU(True)
    log_path = "r08-" + config.lower() + ".log"

    def save_r08_log():
        q.read()
        with open(log_path, "w") as f:
            f.write("SOURCE_SHA=" + source_sha + "\n")
            f.write("CONFIG=" + config + " READ_AHEAD_ENABLED=" + ra + " CPUS=3 TRACE=1\n")
            f.write("QEMU=" + qemu_version + "\n")
            f.write(q.output)

    try:
        # Do not send the first command until xv6 has reached its shell.
        q.monitor(r'^\\$ ', timeout=60)
        q.cmd("cache_stat reset\n")
        q.monitor(r'^\\$ ', timeout=60)
        commands = [
            ("d04test", '^D04 PASS: 16 sequential blocks'),
            ("d07test", '^D07 PASS: EOF verified for all sizes'),
            ("d08test", '^D08 PASS: 16 blocks, indirect boundary, EOF and file size'),
            ("cache_stat", '^read_ahead_hit_ratio:'),
        ]
        for command, success in commands:
            q.cmd(command + "\n")
            q.monitor(success, progress=success, timeout=180)
        save_r08_log()

        triggers = re.findall(r"^READ_AHEAD_TRIGGER .*window=(\d+)$", q.output, re.M)
        data_slots = re.findall(r"^READ_AHEAD_DATA .*slot=(\d+)$", q.output, re.M)
        lookup_match = re.search(r"^read_ahead_lookups: (\d+)$", q.output, re.M)
        disk_match = re.search(r"^read_ahead_disk_reads: (\d+)$", q.output, re.M)
        if not lookup_match or not disk_match:
            raise RuntimeError("R08 counters missing from cache_stat output")

        lookups = int(lookup_match.group(1))
        disk_reads = int(disk_match.group(1))
        if ra == "0":
            if triggers or data_slots or lookups != 0 or disk_reads != 0:
                raise RuntimeError("C0 must have zero read-ahead trace and counters")
            print("R08 C0 PASS: 0 triggers, 0 read-ahead lookups, 0 read-ahead disk reads")
        else:
            if not triggers or lookups == 0:
                raise RuntimeError("C1 did not activate read-ahead")
            if any(int(window) > 2 for window in triggers):
                raise RuntimeError("C1 trace reports a window larger than 2 blocks")
            if any(int(slot) not in (1, 2) for slot in data_slots):
                raise RuntimeError("C1 trace contains a data slot outside 1..2")
            counts = []
            active_count = None
            for line in q.output.splitlines():
                if line.startswith("READ_AHEAD_TRIGGER "):
                    if active_count is not None:
                        counts.append(active_count)
                    active_count = 0
                elif line.startswith("READ_AHEAD_DATA "):
                    if active_count is None:
                        raise RuntimeError("C1 data trace has no activation")
                    active_count += 1
            if active_count is not None:
                counts.append(active_count)
            if not counts or max(counts) > 2:
                raise RuntimeError("C1 activated more than 2 data blocks in one trigger")
            print("R08 C1 PASS:", len(triggers), "triggers;", len(data_slots),
                  "data-block trace events; read_ahead_lookups =", lookups)
        print("R08 counters: read_ahead_lookups =", lookups,
              "read_ahead_disk_reads =", disk_reads)
        print("R08 log saved:", log_path)
    finally:
        save_r08_log()
        q.stop()

def test_usertests(test=""):
    timeout = 600
    opt = ""
    if args.q:
        opt = " -q"
        timeout = 300
    elif test != "":
        opt += " " + test
    q = QEMU(True)
    q.cmd("usertests" + opt + "\n")
    q.monitor('^ALL TESTS PASSED', progress='test', timeout=timeout)
    q.stop()

def main():
    print(args)
    rex = r'%s' % args.testrex
    funcs = [(obj,name) for name,obj in inspect.getmembers(sys.modules[__name__]) 
                     if (inspect.isfunction(obj) and 
                         name.startswith('test'))]
    none = True
    for (f,n) in funcs:
        if re.search(rex, n):
            none = False
            f()
    if none:
        test_usertests(test=args.testrex)

main()
