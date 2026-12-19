# Chạy kiểm thử và đo hiệu năng trên Ubuntu

Chạy các lệnh từ thư mục gốc của repo sau khi [cài công cụ](../docs/setup.md). Dùng bản clone đầy đủ lịch sử Git để truy cập các commit đối chứng.

| Mục đích | Lệnh | Đầu ra |
|---|---|---|
| Demo trên hai cấu hình | `make demo-check` | [Log mẫu](../results/demo/demo-26122.log) từ [demo/run.py](../demo/run.py) |
| Kiểm thử hồi quy trên 4 CPU | `make test` | [week07_test.py](week07_test.py) ghi vào `results/week07/cpus4/run-*` |
| Đo P01, P02, P04 | [perf26122.py](perf26122.py) | Manifest, log, CSV và bảng tổng hợp theo CPU |

## Tái lập bộ đo ngày 19/12/2026

Runner dùng HEAD của thư mục chạy làm V5. Để giữ nguyên nhánh đang làm việc, tạo một Git worktree riêng tại đúng commit đã đo. Thư mục đầu ra `perf` phải chưa tồn tại. Công cụ mặc định là `riscv64-linux-gnu-`.

```bash
(
  set -e
  dir=$(mktemp -d)
  echo "$dir"
  git cat-file -e '59f4752ab02310127774058d8243e05697a10105^{commit}'
  git cat-file -e 'dbf778282603f1d7bac8f6a6f104a97b7b268c42^{commit}'
  git worktree add --detach "$dir/src" b70e46eacad3eb36f786e135daf056d8bf0f0c92
  python3 "$dir/src/scripts/perf26122.py" --runs 10 --output "$dir/perf"
  cat "$dir/perf/summary.md"
)
```

Thư mục tạm có thể bị hệ điều hành dọn sau khi khởi động lại. Sao lưu `perf` nếu cần giữ kết quả. Đối chiếu SHA và phiên bản công cụ trong [manifest gốc](../results/20261219-main-b70e46e/perf/manifest.json). Khi đo một commit khác, ghi rõ SHA mới. Không ghi đè dữ liệu đã công bố.

## Kiểm tra bộ dữ liệu đã lưu

```bash
(cd results/20261219-main-b70e46e && sha256sum -c SHA256SUMS)
```

[Hướng dẫn đọc kết quả](../results/20261219-main-b70e46e/README.md) phân biệt trung bình P01/P04 với trung vị P02. [Bài demo](../demo/README.md) dùng ảnh đĩa riêng và các lần đo nhanh.
