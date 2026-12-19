# Ma trận kiểm thử và nghiệm thu

- Phạm vi: hash bucket + timestamp LRU + cache statistics + sequential read-ahead.
- Ma trận rút gọn còn 21 ca. Kết quả đã chạy và phần còn thiếu được ghi tại mục 9.
- Tái sử dụng `rwtest`, `cachecheck` và self-test hiện có. Các kịch bản còn thiếu và bộ đo hiệu năng được bổ sung theo từng ca.

## 1. Cấu hình và nguyên tắc chung

| Mã cấu hình | Nội dung |
|---|---|
| B0 | xv6 nền, không có các thay đổi cache; ghi SHA thực tế, không tự coi nhánh hiện tại là bản nền |
| C0 | Hash bucket + LRU + thống kê; READ_AHEAD_ENABLED=0 |
| C1 | Cùng implementation với C0; READ_AHEAD_ENABLED=1, READ_AHEAD_BLOCKS=2 |

V5 dùng NBUF=30 và NB_BUCKET=97 ở C0/C1. V4 dùng 13 bucket; ghi CPUS, FSSIZE và phiên bản công cụ. Chạy regression với CPUS=1 và CPUS=4; ca tranh chấp chạy ít nhất CPUS=4. Dùng bộ dữ liệu và ảnh đĩa đầu vào tương đương giữa các lượt.

Lệnh môi trường hiện có, chạy từ thư mục repo:

```sh
git rev-parse HEAD
git status --short
uname -a
qemu-system-riscv64 --version
riscv64-linux-gnu-gcc --version
make --version
```

Ghi đúng compiler thực sự dùng nếu tool prefix khác. Sau khi đổi cấu hình biên dịch:

```sh
make clean
make qemu CPUS=4
```

Không chạy make clean để xóa ảnh đĩa chứa dữ liệu chưa lưu. Tạo dữ liệu thử có thể tái tạo trong mỗi lượt hoặc dùng bản sao ảnh đầu vào được chuẩn bị trước. Không thay ảnh đĩa đang được QEMU sử dụng.

Trong xv6, các lệnh hiện có:

```sh
usertests
stressfs
```

Đăng ký vào UPROGS nếu bổ sung chương trình test mới ở mục 2. Kết quả PASS yêu cầu kiểm tra nội dung/điều kiện thực tế, không chỉ in chuỗi cố định.

## 2. Công cụ kiểm thử

### 2.1. User test: rwtest và cachecheck

Dùng `rwtest` của Hải cho ca ghi–đọc B04. Dùng `cachecheck` của Quang cho đọc lặp, file vượt cache, đọc đồng thời và kiểm tra EOF hiện có. Các chương trình d03test, d04test, d07test và d08test kiểm tra từng mã tương ứng. Makefile đã đăng ký các chương trình này cùng hai lệnh sau trong UPROGS:

```sh
rwtest
cachecheck
```

Mỗi ca tạo dữ liệu xác định bằng vị trí, ví dụ byte thứ i là `(i * 17 + 3) % 251`, kiểm tra mọi giá trị trả về của open/read/write/fork/wait, so sánh từng byte và số byte, phát hiện EOF đúng vị trí. Không chỉ dùng toàn byte 0 vì dễ bỏ sót lỗi ánh xạ.

Với file vượt cache, chọn 64 block nếu MAXFILE/FSSIZE của commit cho phép; phải lớn hơn NBUF và còn đủ chỗ cho metadata/log. Nếu không đủ, chọn kích thước hợp lệ khác và ghi rõ. indirect cần lớn hơn NDIRECT block nhưng không vượt MAXFILE. Dùng BSIZE/NDIRECT của commit thực tế.

Mỗi ca phải in ID, cấu hình dữ liệu, PASS/FAIL và chi tiết lỗi đầu tiên; trả trạng thái lỗi để chương trình gọi phát hiện. Thu hồi file thử và đợi mọi tiến trình con trước khi kết thúc. Nhóm nghiệm thu B0 tuần 7 cho B01/B02/B03/B04, stock grind, stress (gồm D03) và so sánh P01/P04 với C0. Nhóm nghiệm thu D01, D02, D04, D07 và D08 trên C0/C1.

### 2.2. Kernel test có kiểm soát

Quang phụ trách hook thử nghiệm cấp phát/chống trùng; Trung phụ trách LRU/thống kê. Chỉ bật trong bản test bằng cấu hình riêng, mặc định tắt ở bản demo.

Kernel test cần chủ động đồng bộ các bên bằng barrier và kiểm tra bất biến, không phụ thuộc vào may rủi lịch chạy. Dùng block thử thuộc ảnh dữ liệu hợp lệ nếu có I/O; test metadata thuần không gọi driver với thiết bị/block giả.

Ca hết buffer phải chạy trong harness kernel được kiểm soát: giữ các tham chiếu, gọi trực tiếp đường cấp phát read-ahead, kiểm tra trả 0 rồi nhả hết. Không giữ tất cả buffer rồi quay về shell vì shell có thể cần demand và panic ngoài chủ đích.

### 2.3. Đo thống kê

Trung phụ trách cache_stat và syscall theo integration.md. Đối với số đếm chính xác, snapshot trực tiếp trong harness kernel đã cô lập, tránh nhiễu từ exec/shell. User test dùng bộ đếm tổng để phân tích có ghi rõ phạm vi toàn hệ thống.

## 3. Build, boot và baseline

| ID | Cách thực hiện | Tiêu chí đạt | Cấu hình | Người chính | Minh chứng |
|---|---|---|---|---|---|
| B01 | Build sạch, boot đến shell với 1 và 4 CPU | Build không lỗi, shell nhận lệnh, ghi đủ môi trường/SHA | B0/C0/C1 | Cả nhóm trên máy mình | Build + boot log riêng từng người |
| B02 | Chạy usertests đến kết thúc | Có ALL TESTS PASSED; mọi lỗi được đối chiếu test thay vì bỏ qua tùy ý | B0/C0/C1, 1/4 CPU | Quang | Raw log, kết quả tổng hợp |
| B03 | Chạy stressfs | Hoàn tất, trở lại shell, không panic/treo | B0/C0/C1, 4 CPU | Quang | Raw log; không coi đây là test so sánh nội dung |
| B04 | rwtest: ghi–đọc 4.096 byte | Ghi, đóng/mở lại, đọc và so sánh toàn bộ dữ liệu; EOF đúng | B0/C0/C1 | Hải | Source, đăng ký UPROGS, log |

B04 là đầu ra test ghi–đọc bắt buộc của Hải cho tuần 2. Log baseline của Quang không thay thế log chạy test mới này.

## 4. Tính đúng dữ liệu và giao diện file

| ID | Cách thực hiện | Tiêu chí đạt | Cấu hình | Người chính |
|---|---|---|---|---|
| D01 | cachecheck: đọc cùng file nhiều lượt | Mọi byte/số byte đúng; không suy ra hit tuyệt đối vì có metadata/nhiễu | C0/C1 | Hải |
| D02 | cachecheck: file dữ liệu lớn hơn cache | Đọc đủ và đúng sau nhiều lần thay thế; không panic/rò tham chiếu | C0/C1 | Hải |
| D03 | d03test: nhiều con đọc chung và file riêng, lặp 20 vòng | Mọi con trả thành công; không sai dữ liệu hoặc treo | B0/C0/C1, 4 CPU | Hải |
| D04 | Đọc tuần tự: đọc theo BSIZE | Dữ liệu đúng ở cả ON/OFF | C0/C1 | Hải |
| D07 | Kiểm tra EOF: file 0 byte, BSIZE-1, BSIZE, BSIZE+1; đọc tiếp sau EOF | Số byte đúng; không nạp block ngoài file; không tạo địa chỉ đĩa mới | C0/C1 | Hải |
| D08 | Kiểm tra indirect: file qua NDIRECT | Dữ liệu qua direct/indirect đúng; đọc trước không gọi cấp phát block | C0/C1 | Hải |

Kiểm tra read-ahead ở EOF và vùng indirect trong D07–D08 cần trace hoặc kiểm tra kernel để xác nhận đường tra ánh xạ và nạp block.

## 5. Hash bucket, đồng bộ và LRU

Các ca dưới là kernel test có kiểm soát, chạy C0 và C1, CPUS=4.

| ID | Cách thực hiện | Tiêu chí đạt | Người chính |
|---|---|---|---|
| K01 | Buộc hai bên cùng trượt lần tìm đầu cho một khóa, đồng bộ trước đường miss | Chỉ một ánh xạ; một cấp phát miss, bên tìm lại trúng được tính hit | Quang |
| K03 | Ép nạn nhân ở cùng bucket và ở bucket khác | Hnext không vòng, không mất buffer; mỗi mapped xuất hiện đúng một lần | Quang |
| K05 | Tạo hai buffer rảnh ở hai bucket, lastuse=100 và 30 trong fixture kiểm soát | Chọn timestamp 30 dù bucket của nó có chỉ số lớn hơn | Trung |
| K06 | Lấy buffer, pin; brelse từ 2 về 1; bunpin từ 1 về 0 | Chưa cập nhật ở 2→1; cập nhật lastuse ở 1→0; không chọn khi còn pin | Trung |
| K07 | Nhiều bên giữ/chờ cùng buffer | Refcnt tính cả bên chờ; chỉ lần về 0 cấp timestamp mới | Trung |
| K09 | Giữ mọi buffer trong harness, yêu cầu bread_ra cho khóa chưa có | Trả 0, một skip, không panic vì thiếu buffer, không rò khóa/refcnt | Quang |

Fixture không tự sửa metadata khi tiến trình khác đang dùng cache. K09 phải nhả các buffer trước khi cho hoạt động nền tiếp tục.

## 6. Phát hiện tuần tự và đọc trước

| ID | Cách thực hiện | Tiêu chí đạt | Người chính |
|---|---|---|---|
| R08 | Cùng workload trên C0/C1, thu trace source | C0 không phát READ_AHEAD; C1 chỉ xét tối đa 2 block dữ liệu mỗi lần kích hoạt | Hải |

## 7. Bộ đếm, snapshot và reset

Trung phụ trách; Hải đọc chéo nhãn nguồn. Dùng fixture kernel kiểm soát để kiểm tra số đếm chính xác.

| ID | Cách thực hiện | Tiêu chí đạt |
|---|---|---|
| S02 | bread_ra nạp Y rồi demand Y | RA miss/RA disk read; demand hit; không đổi demand thành nguồn RA |

Đẳng thức:

```text
demand_lookups = demand_lookup_hits + demand_lookup_misses
read_ahead_lookups = read_ahead_lookup_hits
                   + read_ahead_lookup_misses + read_ahead_skips
```

Không đặt tiêu chí disk_reads == misses; không dùng read_ahead_lookup_hits làm tỷ lệ đọc trước hữu ích.

## 8. So sánh hiệu năng và giới hạn

Quang chạy workload, Trung tổng hợp thống kê, Hải kiểm tra dữ liệu. Chạy tối thiểu 5 lượt mỗi cấu hình, giữ nguyên điều kiện đầu vào, ghi từng mẫu và median; báo đủ kết quả xấu, không chỉ chọn lượt tốt nhất.

| ID | So sánh | Cách chạy | Số liệu |
|---|---|---|---|
| P01 | B0 với C0 | Cùng tải đọc đồng thời và cùng dữ liệu, so sánh riêng ở 1 và 4 CPU | Thời gian, throughput (MiB/s hoặc thao tác/giây), tính đúng dữ liệu, số CPU; không dùng chênh lệch thời gian đơn lẻ để khẳng định giảm contention |
| P02 | C0 với C1 | Đọc tuần tự cùng file vượt cache | Thời gian, throughput đọc (MiB/s), demand/RA/total disk_reads, lookup hit/miss/skip |
| P04 | Khóa cache ở B0/C0 | Bản đo riêng có instrumentation thử lấy khóa thất bại cho khóa cache | Tổng số vòng thử lấy khóa thất bại và số lần acquire, ghi riêng bucket/eviction/lru_clock |

Đo thời gian bằng uptime theo tick ở test user hoặc đồng hồ host của harness; ghi phương pháp và đơn vị, không gọi tick là millisecond nếu chưa xác định chu kỳ timer của commit. Nếu fixture quá ngắn, tăng số vòng để tránh độ phân giải tick chi phối.

P04 dùng công cụ đo riêng ở bản thử nghiệm, không nằm trong chín bộ đếm cache hiện tại. Nếu instrument spinlock, áp dụng cùng cách cho B0/C0, snapshot ngoài vùng giữ khóa và báo overhead. Không claim contention giảm khi chưa có số đo tương ứng. Báo thêm chi phí khóa đồng hồ toàn cục và miss khóa toàn bộ bucket.

Reset thống kê không làm cache lạnh. Tách lượt cold-cache (boot lại, chuẩn bị đầu vào như nhau) và warm-cache (chạy trước một lượt, ghi rõ). User program/shell tạo thêm I/O; thống kê là toàn hệ thống. Không khẳng định RA đồng bộ tăng tốc nếu tổng thời gian không cải thiện.

Không đặt ngưỡng cải thiện phần trăm khi chưa có yêu cầu giảng viên; nếu cần chứng minh mục tiêu hiệu năng, nhóm phải chốt workload và ngưỡng trước khi nghiệm thu, không chọn ngưỡng sau khi thấy kết quả.

Demo dùng `cread` cho D03, `lru` cho kiểm thử kernel, `perf` cho P01/P04 và `ra` cho đọc tuần tự OFF/ON. Đối chứng B0 trong `perf` lấy từ dữ liệu lưu sẵn.

## 9. Lưu minh chứng

### Kết quả sau tích hợp V5 trên 1 và 4 CPU

- [PR #34](../results/20261219-main-b70e46e/README.md) lưu kết quả P01, P02, P04 tại `b70e46e`. Dùng bộ này khi đánh giá hiệu năng sau tối ưu.
- [PR #35](../results/demo/README.md) ghi nhận 8/8 kịch bản. K01 cần nhiều hart nên chỉ chạy trên 4 CPU. Cả hai cấu hình đều đạt kiểm tra LRU trực tiếp.
- [Quy trình tái lập](../scripts/README.md) mô tả phiên bản và cách chạy. Ma trận dưới đây chỉ áp dụng cho các commit ghi trong log tuần 7.

### Trạng thái nghiệm thu tuần 7 trên 4 CPU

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

B04 hiện có [kết quả kiểm tra 4.096 byte](../results/result_nxh/result_nxh.txt) nhưng bản ghi này thiếu SHA kernel và lệnh QEMU. Lượt [B04 trên B0 ngày 11/12](../results/week07/cpus4/b04-b0-20261211-211440-t2_8bk54/B0-B04.log) xác nhận kernel nền `59f4752`, nguồn rwtest `b27fdad`, QEMU 4 CPU và 4.096 byte khớp. Từ gốc repo chạy `python3 scripts/week07_b04.py`. Runner build kernel từ tag `xv6-b0-26122` trong thư mục tạm, thêm `user/rwtest.c` từ HEAD vào ảnh user và ghi hai SHA cùng transcript vào `B0-B04.log`.

**resources-suite** — Trung đã xác minh PASS trên Ubuntu tại `b27fdad`. Số trang trống trước/sau là 32532/32532 ở [C0](../results/week07/cpus4/run-20261211-210450-dclxob5t/C0-self1-week7check-suite.log) và 32531/32531 ở [C1](../results/week07/cpus4/run-20261211-210450-dclxob5t/C1-self1-week7check-suite.log). Cả hai cấu hình giữ nguyên 167 inode trống. Trong mỗi cấu hình, cùng tiến trình `week7check suite` lấy hai snapshot sau `sync`, bao quanh đúng ba ca D04, D07, D08. Runner ghi kết quả từng ca sau `wait`, số trang và inode trống trước/sau cùng hai delta (sau trừ trước). Chỉ nghiệm thu khi cả ba ca thành công, đã dọn file, hai snapshot hợp lệ và hai delta đều bằng 0. Các ca chạy ở boot khác và stock grind do host dừng nằm ngoài khoảng đo. Nhóm sẽ lưu kết quả hồi quy trên SHA bàn giao ở tuần 8.

Phép đo [week7check](../results/week07/cpus4/week7_summary.md) hiện bao quanh một workload tạo–ghi–xóa file. Các lượt stress 1 CPU được liệt kê trong [phụ lục của Quang](../results/week07/cpus4/quang/summary.md).

### Quy ước lưu log và các mốc cũ


Đầu ra đích:

```text
results/baseline/<nguoi>-<test>-cpus<N>.log
results/integration/<sha>-<config>-<id>-run<N>.log
results/integration/environment.md
results/integration/summary.md
```

Mỗi log có SHA đầy đủ, tình trạng working tree, cấu hình B0/C0/C1, CPU, ON/OFF, kích thước dữ liệu, lệnh, thời gian bắt đầu/kết thúc và kết quả. Nếu có thay đổi chưa commit, ghi rõ; không gán kết quả cho SHA sạch khác nội dung chạy.

Summary ghi: ID, người chạy, kết quả PASS/FAIL/TIMEOUT/CHƯA CHẠY, link log, lỗi/issue liên quan và người xử lý. Ảnh chỉ bổ sung, raw log là minh chứng chính. Lưu cả log thất bại; không xóa lỗi rồi ghi lại PASS cho cùng lượt.

Minh chứng tuần 3:

- B01–B04, D01–D02 có minh chứng trên các phiên bản đã chạy. Chạy lại trên cùng SHA của bản tích hợp.
- K05–K07 có log PASS với 3 CPU và self-test bật.
- D03 đã chạy đọc chung file, còn thiếu file riêng và 20 vòng. D07 đã kiểm tra EOF với file 64 KiB, còn thiếu các kích thước biên và kiểm tra đường đọc trước. K03 đã kiểm tra chuyển bucket, còn thiếu trường hợp trong cùng bucket và kiểm tra cấu trúc danh sách. K09 đã kiểm tra `bread_ra()` trả 0 khi cache đầy, còn thiếu kiểm tra bộ đếm skip.
- R08 có ghi nhận debug kích hoạt đọc trước trong PR #11, còn thiếu cặp trace C0/C1. K01 vẫn cần ca ép hai CPU cùng miss.

Nguồn: [minh chứng Quang](../results/week03/quang/summary.md), [minh chứng Trung](../results/week03/trung/summary.md), [minh chứng Hải](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/pull/11).
