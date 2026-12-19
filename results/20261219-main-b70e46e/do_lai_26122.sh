#!/usr/bin/env bash
set -euo pipefail
export TOOLPREFIX="${TOOLPREFIX:-riscv64-linux-gnu-}"
export PYTHONDONTWRITEBYTECODE=1
unset MAKEFLAGS MFLAGS MAKEOVERRIDES RA SELFTEST K01 TRACE CPUS WEEK07_ARGS
repo="${1:-$HOME/Prj-26122-BTL-HDH-Scalable-Buffer-Cache}"
for x in python3 git make gcc bc perl qemu-system-riscv64 "${TOOLPREFIX}gcc" "${TOOLPREFIX}nm" sha256sum tar; do
 command -v "$x" >/dev/null || { echo "Thiếu $x"; exit 1; }
done
self=$(realpath "$0")
cd "$repo"
git fetch origin refs/heads/main
sha=$(git rev-parse 'FETCH_HEAD^{commit}')
v4=dbf778282603f1d7bac8f6a6f104a97b7b268c42
b0=59f4752ab02310127774058d8243e05697a10105
git merge-base --is-ancestor b70e46eacad3eb36f786e135daf056d8bf0f0c92 "$sha" || { echo "main thiếu PR #33. Kiểm tra origin và lịch sử Git."; exit 1; }
git cat-file -e "$v4^{commit}" 2>/dev/null || git fetch origin refs/heads/perf/26122-cache-v4
git cat-file -e "$b0^{commit}" 2>/dev/null || git fetch origin refs/tags/xv6-b0-26122
for hash in "$v4" "$b0"; do git cat-file -e "$hash^{commit}"; done
out=$(mktemp -d "$HOME/26122-main-XXXXXXXX")
mkdir "$out/evidence"
echo "Thư mục chạy $out"
printf "main=%s\nV4=%s\nB0=%s\nCPUS=1,4\nruns=10\n" "$sha" "$v4" "$b0" | tee "$out/evidence/versions.txt"
cp "$self" "$out/evidence/do_lai_26122.sh"
git clone -q --shared --no-checkout . "$out/source"
cd "$out/source"
git checkout -q --detach "$sha"
test "$(git rev-parse HEAD)" = "$sha"
test -z "$(git status --porcelain)"
df -h . /tmp
rc=0
python3 scripts/perf26122.py --previous "$v4" --runs 10 --output "$out/evidence/perf" 2>&1 | tee "$out/evidence/terminal.log" || rc=$?
cd "$out/evidence"
if [[ $rc == 0 && -s perf/summary.md ]]; then
 echo 'PASS' | tee verdict.txt
else
 echo 'FAIL' | tee verdict.txt
 rc=1
fi
find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS
sha256sum -c --quiet SHA256SUMS
cd "$out"
tar -czf evidence-26122-main.tar.gz evidence
echo "Minh chứng: $out/evidence-26122-main.tar.gz"
exit "$rc"
