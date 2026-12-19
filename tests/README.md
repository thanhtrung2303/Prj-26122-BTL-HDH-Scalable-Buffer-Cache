# Kiểm thử buffer cache

## Chọn bài kiểm tra

| Mục tiêu | Thực hiện trên Ubuntu | Đối chiếu |
|---|---|---|
| Kiểm tra nhanh cả 1 và 4 CPU | `make demo-check` | [8/8 kịch bản](../results/demo/README.md) |
| Chạy từng lệnh ở shell xv6 | `make demo CPUS=1` hoặc `make demo CPUS=4` | [cread, lru, perf, ra](../demo/README.md) |
| Hồi quy trên 4 CPU | `make test` | [Các cấu hình tuần 7](../results/README.md) |
| Đo 10 mẫu mỗi điểm | [Quy trình đo](../scripts/README.md) | [PR #34](../results/20261219-main-b70e46e/README.md) |

Bộ demo chỉ kiểm tra các tình huống đã chọn. Khi báo cáo từng mã, dùng đúng cấu hình và commit trong log tương ứng.

[Ma trận 21 mã và log nghiệm thu](test_plan.md#9-lưu-minh-chứng) ghi kết quả theo cấu hình.

## Phân công và mốc trong kế hoạch 6 tuần

| Người chính | Phần kiểm thử | Mốc |
|---|---|---|
| Quang | Baseline usertests/stressfs; hash bucket, chống trùng, hết buffer; regression và contention | Baseline tuần 2; cache tuần 3; regression/đo tuần 5 |
| Trung | LRU, pin/unpin, bộ đếm, snapshot/reset và tổng hợp số liệu | LRU tuần 3; thống kê tuần 4; kiểm tra/đo tuần 5 |
| Hải | Test ghi–đọc, repeat/capacity/concurrent; read-ahead/EOF/indirect/shared file; ON/OFF | Test đầu tiên + log B0 tuần 2; test cache tuần 3; read-ahead tuần 4–5 |
| Cả nhóm | Build/boot trên máy từng người, kiểm tra bản bàn giao và tập demo | Tuần 2 và regression theo thay đổi; demo tuần 6 |

Các ID và cổng ưu tiên theo [project-plan.md](../docs/project-plan.md#6-kiểm-thử-ưu-tiên-và-mốc-nghiệm-thu). Kế hoạch giữ 21 ca, dùng chung các chương trình và self-test hiện có khi phù hợp. Không bỏ test correctness chỉ để kịp hạn; ghi rõ ca chưa chạy/chưa đạt.

Chương trình C chạy trong xv6 đặt ở user/ và đăng ký UPROGS. Script host đặt ở scripts/. Không mặc định có bcachetest hoặc test hook khi chưa kiểm tra mã. Mỗi log ghi SHA, môi trường, CPU, cache/config ON/OFF, dữ liệu và kết quả; log thất bại cũng được lưu.

## Nghiệm thu tuần 7 trên 4 CPU

Từ thư mục gốc chạy `make test`. Runner chụp một bản các đầu vào build trong working tree, kể cả mã chưa commit, rồi build mới trong thư mục tạm cho từng tổ hợp `RA=0/1` và `SELFTEST=0/1`. Mỗi lần boot nhận một bản sao ảnh test vừa tạo. Ảnh `fs.img` và các đối tượng build ở thư mục làm việc được giữ nguyên. Cần Python 3, GNU make, GCC/binutils RISC-V, GCC host, Perl, bc và QEMU RISC-V như khi build xv6.

Bản thường chạy stock `test-xv6.py --prepared usertests` (đủ cả slow tests), `rwtest`, `cachecheck`, `d03test`, `stressfs` các ca D04/D07/D08 bằng binary riêng và một lượt ngắn của stock `grind`. Với `grind`, hai worker phải in ít nhất hai dấu tiến độ mỗi bên (1.000 vòng/worker) trước khi runner tắt QEMU. Với `stressfs`, runner đợi chương trình trả về shell rồi kiểm tra kích thước cả năm file. Bản self-test kiểm tra từng dòng K05/K06/K07, cả hai dòng S02 và fixture bộ đếm của kernel. Chương trình `week7check` trong cùng bản test kiểm tra hai syscall thống kê và tài nguyên.

Mỗi lần chạy tạo thư mục mới trong `results/week07/cpus4/` có log build, transcript QEMU và bảng trạng thái từng ca. Lệnh `make test WEEK07_ARGS=--negative-control` cố ý yêu cầu S02 ở boot C0 tắt self-test, phải trả mã khác 0 và lưu kết quả ở thư mục `negative-*`. Dùng `make test` cho lượt nghiệm thu thật.

D07 kiểm tra EOF ở bốn kích thước 0/1.023/1.024/1.025 byte; D08 kiểm tra dữ liệu qua ranh giới direct/indirect, EOF và kích thước file. [Lượt chạy ngày 08/12](../results/week07/cpus4/hai/run-20261208-100934-n4fkkxvg/summary.md) ghi log riêng cho từng binary. R08 dùng runner riêng [week7_r08.py](../scripts/week7_r08.py). Các lượt stress lặp và benchmark được lưu trong [chỉ mục kết quả](../results/README.md).

Trong mỗi cấu hình self-test, `week7check suite` chạy ở một boot mới. Cùng một tiến trình cha xác nhận ba file thử chưa tồn tại, sync và chụp snapshot đầu. Nó chạy lần lượt `d04test`, `d07test`, `d08test`, đợi mã thoát từng con và kiểm tra các file `d04data`, `d07data`, `d08data` đã được dọn. Sau sync và snapshot cuối, guest in hai delta và kết quả `resources-suite`. Runner yêu cầu dòng PASS riêng của suite và trả lỗi nếu guest thất bại hoặc hết giờ. Log nằm trong `C0-self1-week7check-suite.log` và `C1-self1-week7check-suite.log` của đúng lượt. Các lượt boot riêng của bản thường, kernel self-test và stock grind do host dừng đều ngoài khoảng đo. `PASS resources` thuộc workload tạo–ghi–xóa một file.
