# Kiểm thử buffer cache

## Chọn bài kiểm tra

| Mục tiêu | Thực hiện trên Ubuntu | Đối chiếu |
|---|---|---|
| Kiểm tra nhanh cả 1 và 4 CPU | `make demo-check` | [8/8 kịch bản](../results/demo/README.md) |
| Chạy từng lệnh ở shell xv6 | `make demo CPUS=1` hoặc `make demo CPUS=4` | [cread, lru, perf, ra](../demo/README.md) |
| Hồi quy trên 4 CPU | `make test` | [Các cấu hình tuần 7](../results/README.md) |
| Đo 10 mẫu mỗi điểm | [Quy trình đo](#đo-hiệu-năng) | [PR #34](../results/20261219-main-b70e46e/README.md) |

Bộ demo chỉ kiểm tra các tình huống đã chọn. Khi báo cáo từng mã, dùng đúng cấu hình và commit trong log tương ứng.

[Ma trận 21 mã](#ma-trận-21-mã) ghi kết quả theo cấu hình.

## Cấu hình

Chạy từ thư mục gốc sau khi [cài công cụ](../README.md#chạy-trên-ubuntu). Ghi lại `git rev-parse HEAD`, `git status --short`, phiên bản compiler, QEMU và lệnh đã chạy. Nếu có thay đổi chưa commit, lưu kèm bản diff để xác định đầu vào thực tế.

| Ký hiệu | Vai trò |
|---|---|
| B0 | Nền xv6 tại `59f4752` cho phép đo P01/P04 |
| V4 / V5 | 30 buffer, lần lượt 13 và 97 bucket |
| C0 / C1 | Tắt / bật đọc trước trên cùng phiên bản. C1 đọc trước tối đa hai block |
| SELFTEST | Bật kiểm tra kernel có kiểm soát lúc khởi động |

## Hồi quy và tài nguyên

Từ thư mục gốc chạy `make test`. Runner chụp một bản các đầu vào build trong working tree, kể cả mã chưa commit, rồi build mới trong thư mục tạm cho từng tổ hợp `RA=0/1` và `SELFTEST=0/1`. Mỗi lần boot nhận một bản sao ảnh test vừa tạo. Ảnh `fs.img` và các đối tượng build ở thư mục làm việc được giữ nguyên. Cần Python 3, GNU make, GCC/binutils RISC-V, GCC host, Perl, bc và QEMU RISC-V như khi build xv6.

Bản thường chạy stock `test-xv6.py --prepared usertests` (đủ cả slow tests), `rwtest`, `cachecheck`, `d03test`, `stressfs`, các ca D04/D07/D08 bằng binary riêng và một lượt ngắn của stock `grind`. Với `grind`, hai worker phải in ít nhất hai dấu tiến độ mỗi bên (1.000 vòng/worker) trước khi runner tắt QEMU. Với `stressfs`, runner đợi chương trình trả về shell rồi kiểm tra kích thước cả năm file. Bản self-test kiểm tra từng dòng K05/K06/K07, cả hai dòng S02 và fixture bộ đếm của kernel. Chương trình `week7check` trong cùng bản test kiểm tra hai syscall thống kê và tài nguyên.

Mỗi lần chạy tạo thư mục mới trong `results/week07/cpus4/` có log build, transcript QEMU và bảng trạng thái từng ca. Lệnh `make test WEEK07_ARGS=--negative-control` cố ý yêu cầu S02 ở boot C0 tắt self-test, phải trả mã khác 0 và lưu kết quả ở thư mục `negative-*`. Dùng `make test` cho lượt nghiệm thu thật.

D07 kiểm tra EOF ở bốn kích thước 0/1.023/1.024/1.025 byte; D08 kiểm tra dữ liệu qua ranh giới direct/indirect, EOF và kích thước file. [Lượt chạy ngày 08/12](../results/week07/cpus4/hai/run-20261208-100934-n4fkkxvg/summary.md) ghi log riêng cho từng binary. R08 dùng runner riêng [week7_r08.py](../scripts/week7_r08.py). Các lượt stress lặp và benchmark được lưu trong [chỉ mục kết quả](../results/README.md).

Trong mỗi cấu hình self-test, `week7check suite` chạy ở một boot mới. Cùng một tiến trình cha xác nhận ba file thử chưa tồn tại, sync và chụp snapshot đầu. Nó chạy lần lượt `d04test`, `d07test`, `d08test`, đợi mã thoát từng con và kiểm tra các file `d04data`, `d07data`, `d08data` đã được dọn. Sau sync và snapshot cuối, guest in hai delta và kết quả `resources-suite`. Runner yêu cầu dòng PASS riêng của suite và trả lỗi nếu guest thất bại hoặc hết giờ. Log nằm trong `C0-self1-week7check-suite.log` và `C1-self1-week7check-suite.log` của đúng lượt. Các lượt boot riêng của bản thường, kernel self-test và stock grind do host dừng đều ngoài khoảng đo. `PASS resources` thuộc workload tạo–ghi–xóa một file.

Để kiểm tra riêng B04 trên B0, chạy `python3 scripts/week07_b04.py`. Runner dùng kernel từ tag `xv6-b0-26122` và chương trình `rwtest` từ HEAD. [Log B04](../results/week07/cpus4/b04-b0-20261211-211440-t2_8bk54/B0-B04.log) ghi cả hai phiên bản.

## Ma trận 21 mã

Bảng mô tả tiêu chí của từng ca. Xem [ma trận kết quả tuần 7](#trạng-thái-nghiệm-thu-tuần-7-trên-4-cpu) để biết cấu hình có log. K01 cần từ hai hart. Với R08, kiểm tra trace của C0 và C1 trên cùng tải đọc.

### Build, boot và baseline

| ID | Cách thực hiện | Tiêu chí đạt | Cấu hình | Người chính | Minh chứng |
|---|---|---|---|---|---|
| B01 | Build sạch, boot đến shell với 1 và 4 CPU | Build không lỗi, shell nhận lệnh, ghi đủ môi trường/SHA | B0/C0/C1 | Cả nhóm trên máy mình | Build + boot log riêng từng người |
| B02 | Chạy usertests đến kết thúc | Có ALL TESTS PASSED. Mọi lỗi được đối chiếu test thay vì bỏ qua tùy ý | B0/C0/C1, 1/4 CPU | Quang | Raw log, kết quả tổng hợp |
| B03 | Chạy stressfs | Hoàn tất, trở lại shell, không panic/treo | B0/C0/C1, 4 CPU | Quang | Raw log. Không coi đây là test so sánh nội dung |
| B04 | rwtest: ghi–đọc 4.096 byte | Ghi, đóng/mở lại, đọc và so sánh toàn bộ dữ liệu. EOF đúng | B0/C0/C1 | Hải | Source, đăng ký UPROGS, log |

### Tính đúng dữ liệu và giao diện file

| ID | Cách thực hiện | Tiêu chí đạt | Cấu hình | Người chính |
|---|---|---|---|---|
| D01 | cachecheck: đọc cùng file nhiều lượt | Mọi byte/số byte đúng. Không suy ra hit tuyệt đối vì có metadata/nhiễu | C0/C1 | Hải |
| D02 | cachecheck: file dữ liệu lớn hơn cache | Đọc đủ và đúng sau nhiều lần thay thế. Không panic/rò tham chiếu | C0/C1 | Hải |
| D03 | d03test: nhiều con đọc chung và file riêng, lặp 20 vòng | Mọi con trả thành công. Không sai dữ liệu hoặc treo | B0/C0/C1, 4 CPU | Hải |
| D04 | Đọc tuần tự: đọc theo BSIZE | Dữ liệu đúng ở cả ON/OFF | C0/C1 | Hải |
| D07 | Kiểm tra EOF: file 0 byte, BSIZE-1, BSIZE, BSIZE+1. Đọc tiếp sau EOF | Đọc đúng số byte. Dùng trace hoặc kiểm tra kernel để xác minh không nạp ngoài EOF và không cấp phát block mới | C0/C1 | Hải |
| D08 | Kiểm tra indirect: file qua NDIRECT | Dữ liệu qua direct/indirect đúng. Đọc trước không gọi cấp phát block | C0/C1 | Hải |

### Hash bucket, đồng bộ và LRU

| ID | Cách thực hiện | Tiêu chí đạt | Người chính |
|---|---|---|---|
| K01 | Buộc hai bên cùng trượt lần tìm đầu cho một khóa, đồng bộ trước đường miss | Chỉ một ánh xạ. Một cấp phát miss, bên tìm lại trúng được tính hit | Quang |
| K03 | Ép nạn nhân ở cùng bucket và ở bucket khác | `hnext` không vòng, không mất buffer. Mỗi mapped xuất hiện đúng một lần | Quang |
| K05 | Tạo hai buffer rảnh ở hai bucket, lastuse=100 và 30 trong fixture kiểm soát | Chọn timestamp 30 dù bucket của nó có chỉ số lớn hơn | Trung |
| K06 | Ghim buffer rồi gọi `brelse` (2→1) và `bunpin` (1→0) | Chưa cập nhật ở 2→1. Cập nhật lastuse ở 1→0. Không chọn khi còn pin | Trung |
| K07 | Nhiều bên giữ/chờ cùng buffer | `refcnt` tính cả bên chờ. Chỉ lần về 0 cấp timestamp mới | Trung |
| K09 | Giữ mọi buffer trong harness, yêu cầu bread_ra cho khóa chưa có | Trả 0, một skip, không panic vì thiếu buffer, không rò khóa/refcnt | Quang |

### Phát hiện tuần tự và đọc trước

| ID | Cách thực hiện | Tiêu chí đạt | Người chính |
|---|---|---|---|
| R08 | Cùng workload trên C0/C1, thu trace source | C0 không phát READ_AHEAD. C1 chỉ xét tối đa 2 block dữ liệu mỗi lần kích hoạt | Hải |

### Bộ đếm, snapshot và reset

| ID | Cách thực hiện | Tiêu chí đạt |
|---|---|---|
| S02 | bread_ra nạp Y rồi demand Y | Một miss và một lần đọc đĩa do đọc trước. Lần đọc theo yêu cầu trúng cache |

### So sánh hiệu năng và giới hạn

| ID | So sánh | Cách chạy | Số liệu |
|---|---|---|---|
| P01 | B0 với C0 | Cùng tải đọc đồng thời và cùng dữ liệu, so sánh riêng ở 1 và 4 CPU | Thời gian, throughput (MiB/s hoặc thao tác/giây), tính đúng dữ liệu, số CPU. Không dùng chênh lệch thời gian đơn lẻ để khẳng định giảm contention |
| P02 | C0 với C1 | Đọc tuần tự cùng file vượt cache | Thời gian, throughput đọc (MiB/s), demand/RA/total disk_reads, lookup hit/miss/skip |
| P04 | Khóa cache ở B0/C0 | Bản dựng riêng có bộ đếm số lần thử khóa thất bại | Tổng số vòng thử lấy khóa thất bại và số lần acquire, ghi riêng bucket/eviction/lru_clock |

Đối chiếu số đếm sau khi cô lập tải thử. Tổng tra cứu theo yêu cầu bằng hit cộng miss. Với đọc trước, cộng thêm số lần bỏ qua. Reset thống kê không làm lạnh cache.

## Đo hiệu năng

**P01.** Bốn tiến trình đọc bốn tệp 16 KiB, mỗi tệp 64 lượt, tổng 4 MiB. Bộ đo dùng đồng hồ monotonic trên host từ lúc gửi `go` đến `W6 END`, gồm kiểm tra dữ liệu và đợi tiến trình con. Lấy 4 MiB chia thời gian từng mẫu rồi tính trung bình. Pha cold chạy sau boot, pha warm lặp lại trong cùng máy ảo. Bộ dữ liệu vượt dung lượng cache nên cả hai pha đều có thể phải thay thế buffer.

**P02.** Cùng một phiên bản đọc tuần tự 96 KiB × 200 lượt ở C0 và C1. So sánh trung vị tick và số yêu cầu đọc đĩa. Ghi riêng lượt đọc theo yêu cầu và đọc trước. Không quy đổi tick thành mili giây nếu chưa kiểm tra chu kỳ timer.

**P04.** Bản dựng riêng dùng [bản vá đo khóa](week06/p04-locks.patch). Lấy hiệu hai snapshot trước và sau tải đọc, tổng hợp số lần lấy khóa và số lần thử thất bại theo nhóm. Đếm trên toàn hệ thống trong cửa sổ đo. Số lần thất bại không biểu thị số giây chờ. Trên 1 CPU, nền bằng 0 nên không tính tỷ lệ giảm.

### Tái lập số liệu V5

Dùng bản clone đầy đủ lịch sử Git. Runner dùng HEAD của thư mục chạy làm V5. Để giữ nguyên nhánh đang làm việc, tạo một Git worktree riêng tại đúng commit đã đo. Thư mục đầu ra `perf` phải chưa tồn tại. Công cụ mặc định là `riscv64-linux-gnu-`.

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

## Trạng thái nghiệm thu tuần 7 trên 4 CPU

Mỗi ô PASS dẫn đến bảng kết quả hoặc log của lượt chạy. Dấu “—” chỉ cấu hình ngoài phạm vi của mã. SHA trong từng bộ log là SHA được đo. Mốc tích hợp gồm các kết quả này là `1ca745e`.

| Mã | B0 | C0 | C1 |
|---|---|---|---|
| B01 | [PASS](../results/week07/cpus4/quang/summary.md) | [PASS](../results/week07/cpus4/quang/summary.md) | [PASS](../results/week07/cpus4/quang/summary.md) |
| B02 | [PASS](../results/week07/cpus4/quang/summary.md) | [PASS](../results/week07/cpus4/quang/summary.md) | [PASS](../results/week07/cpus4/quang/summary.md) |
| B03 | [PASS](../results/week07/cpus4/quang/summary.md) | [PASS](../results/week07/cpus4/quang/summary.md) | [PASS](../results/week07/cpus4/quang/summary.md) |
| B04 | [PASS](../results/week07/cpus4/b04-b0-20261211-211440-t2_8bk54/B0-B04.log) | [PASS](../results/week07/cpus4/hai/run-20261208-100934-n4fkkxvg/summary.md) | [PASS](../results/week07/cpus4/hai/run-20261208-100934-n4fkkxvg/summary.md) |
| D01 | Ngoài phạm vi nghiệm thu tuần 7 | [PASS](../results/week07/cpus4/hai/run-20261208-100934-n4fkkxvg/summary.md) | [PASS](../results/week07/cpus4/hai/run-20261208-100934-n4fkkxvg/summary.md) |
| D02 | Ngoài phạm vi nghiệm thu tuần 7 | [PASS](../results/week07/cpus4/hai/run-20261208-100934-n4fkkxvg/summary.md) | [PASS](../results/week07/cpus4/hai/run-20261208-100934-n4fkkxvg/summary.md) |
| D03 | [PASS](../results/week07/cpus4/quang/stress/59f4752ab023-B0-STRESS-cpus4-run01.log) | [PASS](../results/week07/cpus4/hai/run-20261208-100934-n4fkkxvg/summary.md) | [PASS](../results/week07/cpus4/hai/run-20261208-100934-n4fkkxvg/summary.md) |
| D04 | Ngoài phạm vi nghiệm thu tuần 7 | [PASS](../results/week07/cpus4/hai/run-20261208-100934-n4fkkxvg/summary.md) | [PASS](../results/week07/cpus4/hai/run-20261208-100934-n4fkkxvg/summary.md) |
| D07 | Ngoài phạm vi nghiệm thu tuần 7 | [PASS](../results/week07/cpus4/hai/run-20261208-100934-n4fkkxvg/summary.md) | [PASS](../results/week07/cpus4/hai/run-20261208-100934-n4fkkxvg/summary.md) |
| D08 | Ngoài phạm vi nghiệm thu tuần 7 | [PASS](../results/week07/cpus4/hai/run-20261208-100934-n4fkkxvg/summary.md) | [PASS](../results/week07/cpus4/hai/run-20261208-100934-n4fkkxvg/summary.md) |
| K01 | — | [PASS](../results/week07/cpus4/quang/summary.md) | [PASS](../results/week07/cpus4/quang/summary.md) |
| K03 | — | [PASS](../results/week07/cpus4/quang/summary.md) | [PASS](../results/week07/cpus4/quang/summary.md) |
| K05 | — | [PASS](../results/week07/cpus4/hai/run-20261208-100934-n4fkkxvg/summary.md) | [PASS](../results/week07/cpus4/hai/run-20261208-100934-n4fkkxvg/summary.md) |
| K06 | — | [PASS](../results/week07/cpus4/hai/run-20261208-100934-n4fkkxvg/summary.md) | [PASS](../results/week07/cpus4/hai/run-20261208-100934-n4fkkxvg/summary.md) |
| K07 | — | [PASS](../results/week07/cpus4/hai/run-20261208-100934-n4fkkxvg/summary.md) | [PASS](../results/week07/cpus4/hai/run-20261208-100934-n4fkkxvg/summary.md) |
| K09 | — | [PASS](../results/week07/cpus4/quang/summary.md) | [PASS](../results/week07/cpus4/quang/summary.md) |
| R08 | — | [PASS](../results/week07/cpus4/hai/r08-20261208-104009-4mqqc90b/summary.md) | [PASS](../results/week07/cpus4/hai/r08-20261208-104009-4mqqc90b/summary.md) |
| S02 | — | [PASS](../results/week07/cpus4/hai/run-20261208-100934-n4fkkxvg/summary.md) | [PASS](../results/week07/cpus4/hai/run-20261208-100934-n4fkkxvg/summary.md) |
| P01 | [PASS](../results/week07/cpus4/quang/summary.md) | [PASS](../results/week07/cpus4/quang/summary.md) | — |
| P02 | — | [PASS](../results/p02/p02_summary.md) | [PASS](../results/p02/p02_summary.md) |
| P04 | [PASS](../results/week07/cpus4/quang/summary.md) | [PASS](../results/week07/cpus4/quang/summary.md) | — |

Các dòng P01, P02, P04 trong ma trận lịch sử dẫn đến phép đo tuần 7. Khi viết báo cáo cuối kỳ, dùng [bộ 10 mẫu tại b70e46e](../results/20261219-main-b70e46e/README.md). [Kết quả 8/8](../results/demo/README.md) xác nhận bốn kịch bản ở hai mức CPU.

Giữ riêng log gốc, phiên bản, cấu hình, trạng thái PASS/FAIL/TIMEOUT và thông tin lỗi của từng lần chạy. [Số liệu tuần 6](../results/integration/week06-quang/summary.md) và [hướng dẫn tái lập tuần 6](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/blob/701b86b03096226454f766b4e92ae5a75443e33d/tests/week06/README.md) dùng phiên bản cũ.
