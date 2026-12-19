# Project 26122 — Scalable buffer cache with read-ahead

**Demo xv6 trên QEMU** — Chạy `make demo CPUS=1` hoặc `make demo CPUS=4`.
Tại dấu nhắc `# Project 26122 — Scalable buffer cache with read-ahead, gõ lần lượt `cread`, `lru`, `perf`, `ra`.
Xem [hướng dẫn và cách lưu log](demo/README.md). Chạy `make demo-check` để tự kiểm tra cả hai cấu hình.

Bài tập lớn môn **Hệ điều hành**, học kỳ **20261**. Dự án cải tiến buffer cache trên **xv6-riscv** để giảm tranh chấp khóa và đánh giá hiệu quả đọc trước khi truy cập tuần tự.

> Tuần 7 đã có kết quả kiểm thử và benchmark trên QEMU 4 CPU. Xem [ma trận 21 mã](tests/test_plan.md#9-lưu-minh-chứng) để đối chiếu từng cấu hình. B04 đã PASS trên B0 ở 4 CPU. D01/D02/D04/D07/D08 nghiệm thu trên C0/C1. Trung đã xác minh `resources-suite` trên C0/C1 ở 4 CPU, cả hai delta đều bằng 0.

## Thành viên

| Thành viên | MSSV | Nhiệm vụ |
|---|---|---|
| Đồng Xuân Quang | 20233603 | Hash bucket, khóa/cấp phát buffer, baseline và kiểm tra contention |
| Nguyễn Thành Trung | 20233680 | Timestamp LRU, thống kê, tích hợp, tổng hợp báo cáo và slides |
| Nguyễn Xuân Hải | 20233383 | Sequential read-ahead, test dữ liệu, ON/OFF và demo đọc tuần tự |

## Mục tiêu và phạm vi

- Tổ chức buffer cache thành hash bucket với khóa riêng cho từng bucket.
- Sử dụng timestamp LRU để chọn buffer đủ điều kiện tái sử dụng.
- Bổ sung sequential read-ahead.
- Thống kê cache hit/miss với định nghĩa đếm rõ ràng.
- Kiểm tra tính đúng đắn, tranh chấp khóa, thông lượng và hiệu quả read-ahead.
- Demo contention trước/sau và tốc độ đọc tuần tự khi tắt/bật read-ahead.

## Sản phẩm bàn giao

1. Mã nguồn xv6 đã cải tiến, trọng tâm là `kernel/bio.c` và các file liên quan.
2. Tài liệu yêu cầu, thiết kế, hướng dẫn build/chạy và quy trình đóng góp.
3. Chương trình/kịch bản kiểm thử; log gốc, cấu hình chạy và bảng kết quả so sánh.
4. Báo cáo tiến độ theo mẫu giảng viên, báo cáo cuối kỳ và slide.
5. Kịch bản demo có thể chạy lại.

## Cấu trúc repo

| Đường dẫn | Nội dung |
|---|---|
| `kernel/` | Mã nguồn kernel xv6; buffer cache ở `bio.c`, buffer ở `buf.h` |
| `user/` | Chương trình chạy trong xv6; thêm chương trình test tại đây và đăng ký trong `UPROGS` |
| `mkfs/` | Công cụ tạo ảnh hệ thống file |
| `docs/` | Yêu cầu, khảo sát, thiết kế, cài đặt, kế hoạch |
| `docs/design/` | Thiết kế và sơ đồ; link Figma/FigJam |
| `tests/` | Test matrix và mô tả cách chạy các tình huống |
| `scripts/` | Script phía máy host phục vụ chạy thử và tổng hợp |
| `results/` | Log gốc và kết quả đo đã kiểm chứng |
| `reports/week-01/` | Khung báo cáo và minh chứng tuần 1 |
| `reports/final/` | Báo cáo cuối kỳ |
| `slides/` | Slide trình bày và kịch bản demo |
| `README` | Hướng dẫn và ghi nhận tác giả xv6 gốc |
| `LICENSE` | Giấy phép mã nguồn gốc |

## Lấy mã nguồn và chạy

Thực hiện trong Ubuntu. VS Code dùng để đọc/sửa code; build và chạy bằng terminal Linux.

```bash
git clone https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache.git
cd Prj-26122-BTL-HDH-Scalable-Buffer-Cache
make qemu CPUS=4
```

Cần Git, Make, GCC cho host, Perl, `bc`, bộ GCC/binutils RISC-V và `qemu-system-riscv64`. Makefile hiện tại yêu cầu **QEMU >= 7.2**.

Ví dụ cài gói trên Ubuntu có cung cấp các gói tương ứng:

```bash
sudo apt update
sudo apt install git build-essential perl python3 bc qemu-system-misc gcc-riscv64-unknown-elf binutils-riscv64-unknown-elf
qemu-system-riscv64 --version
```

Quang xác nhận cách cài trên môi trường thực tế và cập nhật [setup.md](docs/setup.md). Không coi ví dụ cài gói là kết quả đã kiểm chứng trên mọi phiên bản Ubuntu.

Trong shell xv6, thử `ls`, `cat README`. Thoát QEMU bằng **Ctrl+A**, thả phím, rồi nhấn **X**.

`make clean` xóa sản phẩm build và `fs.img`, làm mất dữ liệu thử đã tạo trong ảnh đĩa. Chỉ dùng khi cần khởi tạo lại môi trường.

## Các mốc dự án

| Tuần | Mục tiêu | Mốc bàn giao |
|---|---|---|
| 1 | Môi trường và khảo sát | Tài liệu, log và báo cáo tuần 1; kiểm tra minh chứng thực tế |
| 2 | Chốt thiết kế và baseline | Hash bucket/LRU/thống kê/read-ahead nhất quán; Hải có test ghi–đọc chạy trên nền |
| 3 | Hash bucket + timestamp LRU | Cache mới chạy đúng khi read-ahead OFF; test cơ bản, vượt cache và đồng thời |
| 4 | Read-ahead + thống kê | Bản đủ chức năng, ON/OFF và xem/reset; hoàn tất tích hợp trước cuối tuần |
| 5 | Regression và đo đạc | Sửa lỗi, log kiểm thử, so sánh nền/cache mới và ON/OFF; nháp báo cáo |
| 6 | Đo trên bản tích hợp | Benchmark, retest dữ liệu và đối chiếu bộ đếm |
| 7 | Nghiệm thu 4 CPU | Log C0/C1, stress 1/4 CPU và benchmark P01/P02/P04 |
| 8 | Code freeze (kế hoạch) | Chốt SHA, chạy hồi quy rồi gắn tag `final` |
| 9 | Bảo vệ (kế hoạch) | Báo cáo 15–20 trang, đóng góp cá nhân và demo 20 phút gồm Q&A |

Chi tiết từng người: [project-plan.md](docs/project-plan.md). Hợp đồng kỹ thuật: [integration.md](docs/design/integration.md). Ca kiểm thử và minh chứng: [test_plan.md](tests/test_plan.md).

## Quy trình đóng góp

1. Chọn công việc trên Trello, xác định đầu ra và người kiểm tra.
2. Cập nhật `main`, tạo nhánh cho nhiệm vụ.
3. Sửa file, kiểm tra và commit đúng những file liên quan.
4. Push nhánh, mở PR về `main`.
5. Một người khác đọc lại; tác giả sửa theo góp ý rồi nhóm merge.
6. Gắn link PR/minh chứng vào Trello, cập nhật trạng thái.

```bash
git switch main
git pull --ff-only origin main
git switch -c docs/buffer-cache-notes
# Sửa và lưu tài liệu, sau đó:
git add docs/buffer-cache-notes.md
git commit -m "docs: explain current buffer cache flow"
git push -u origin docs/buffer-cache-notes
```

Mở PR trên GitHub, ghi nội dung đã làm, cách kiểm tra và vấn đề còn tồn tại. Sau khi merge, mọi người cập nhật `main` bằng `git pull --ff-only origin main`.

## Kiểm thử và báo cáo

- Kiểm thử có sẵn chạy **bên trong shell xv6**: `usertests`, `stressfs`; lưu kết quả thực tế, không mặc định đã pass.
- Chạy `make test` từ shell của máy host. [Hướng dẫn chạy](tests/README.md) mô tả phạm vi runner; [chỉ mục kết quả](results/README.md) dẫn tới log và benchmark.
- Mỗi lần đo phải ghi commit, phiên bản công cụ, số CPU, dung lượng cache, dữ liệu thử, trạng thái cache ban đầu và cờ read-ahead.
- So sánh cùng điều kiện; phân biệt đọc theo yêu cầu với đọc trước.
- Báo cáo có đủ summary 200–300 từ, hoạt động kỹ thuật, đóng góp từng người, review mã/thuật toán, kiểm thử và TODO.
- Chưa sửa code hoặc chưa đo thì ghi rõ; không dùng số liệu minh họa như kết quả thật.

## Liên kết nhóm

- Trello: https://trello.com/b/rMe3J4Uu/project-26122-buffer-cache-xv6
- Figma/FigJam: https://www.figma.com/board/XfyWpGJ6HHEUFiIF6UFkwP/Project-26122-%E2%80%94-Lu%E1%BB%93ng-%C4%91%E1%BB%8Dc-buffer-cache-xv6?node-id=12-133&t=6CLENMT9h0baHPKa-0
- [Nguồn tham khảo](docs/references.md).

## Nguồn gốc và giấy phép

Dự án phát triển từ [MIT xv6-riscv](https://github.com/mit-pdos/xv6-riscv).

Tham khảo [README gốc](README) và [LICENSE](LICENSE). Tài liệu nhóm phải ghi rõ nội dung tham khảo và phần tự phát triển.
