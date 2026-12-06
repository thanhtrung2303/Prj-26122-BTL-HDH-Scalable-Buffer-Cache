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
parser.add_argument("--prepared", action="store_true",
                    help="usertests: use the caller's fresh build/image and stream the QEMU transcript")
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
            if args.prepared:
                sys.stdout.buffer.write(buf)
                sys.stdout.buffer.flush()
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
                if not args.prepared:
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
                if args.prepared:
                    raise TimeoutError(f"guest timeout after {timeout}s")
                self.error(*regexps)
            self.read()
            if args.prepared and (self.proc.poll() is not None or "panic:" in self.output or "SOME TESTS FAILED" in self.output):
                raise RuntimeError("QEMU stopped or guest failed")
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
    print("Test D03/D04/D07/D08 on Linux")
    q = QEMU(True)
    tests = [
        ("d03test", '^D03 PASS: all tests', '^D03 PASS'),
        ("d04test", '^D04 PASS:', '^D04 PASS'),
        ("d07test", '^D07 PASS: EOF verified', '^D07 PASS'),
        ("d08test", '^D08 PASS: 16 blocks', '^D08 PASS'),
    ]
    for command, success, progress in tests:
        print("Run", command)
        q.cmd(command + "\n")
        q.monitor(success, progress=progress, timeout=120)
    q.read()
    with open("retest-linux.log", "w") as f:
        f.write(q.output)
    q.stop()
    print("D03 PASS")
    print("D04 PASS")
    print("D07 PASS")
    print("D08 PASS")
    print("Linux retest log saved: retest-linux.log")

def test_usertests(test=""):
    timeout = 600
    opt = ""
    if args.q:
        opt = " -q"
        timeout = 300
    elif test != "":
        opt += " " + test
    if args.prepared:
        q = QEMU()
        try:
            q.monitor(r"^\$ $", timeout=60)
            q.cmd("usertests" + opt + "\n")
            q.monitor("^ALL TESTS PASSED$", timeout=timeout)
            q.cmd(b"\x01x")
            if q.proc.wait(timeout=10):
                q.error("QEMU exit status")
            q.read()
        finally:
            q.stop()
        return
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
