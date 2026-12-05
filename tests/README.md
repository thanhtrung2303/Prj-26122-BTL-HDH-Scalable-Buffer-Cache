# Kiểm thử buffer cache

Kế hoạch chi tiết hiện hành: [test_plan.md](test_plan.md), gồm ca dữ liệu, hash bucket/LRU, đọc trước, thống kê và đo hiệu năng. Các lệnh test mới trong kế hoạch là giao diện cần triển khai; không coi là đã có mã hoặc PASS.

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

Bản thường chạy stock `test-xv6.py --prepared usertests` (đủ cả slow tests), `rwtest`, `cachecheck`, `d03test`, `stressfs` và một lượt ngắn của stock `grind`. Với `grind`, hai worker phải in ít nhất hai dấu tiến độ mỗi bên (1.000 vòng/worker) trước khi runner tắt QEMU. Với `stressfs`, runner đợi chương trình trả về shell rồi kiểm tra kích thước cả năm file. Bản self-test kiểm tra từng dòng K05/K06/K07, cả hai dòng S02 và fixture bộ đếm của kernel. Chương trình `week7check` trong cùng bản test kiểm tra hai syscall thống kê và tài nguyên.

Mỗi lần chạy tạo thư mục mới trong `results/week07/cpus4/` có log build, transcript QEMU và bảng trạng thái từng ca. Lệnh `make test WEEK07_ARGS=--negative-control` cố ý yêu cầu S02 ở boot C0 tắt self-test, phải trả mã khác 0 và lưu kết quả ở thư mục `negative-*`. Dùng `make test` cho lượt nghiệm thu thật.

`cachecheck` dùng 64 block × 1.024 byte, so sánh mọi byte qua vùng indirect và kiểm tra EOF. Nhánh này còn thiếu runner đầy đủ của Hải cho D07 (file 0/1.023/1.024/1.025 byte, kiểm tra EOF và trace biên) và D08 (trace xác nhận đường read-ahead không cấp phát). Khi tích hợp, đăng ký binary trong UPROGS, thêm lệnh cùng các dòng PASS riêng vào `NORMAL` của `scripts/week07_test.py` để chạy cùng đầu vào ở cả C0/C1. Với runner grind/stress chuyên biệt của Quang, nối theo cùng cách nếu là chương trình xv6, hoặc thêm bước host với cùng hợp đồng timeout, raw log và exit status. Lượt stock hiện tại chỉ xác nhận phạm vi nêu trên.
