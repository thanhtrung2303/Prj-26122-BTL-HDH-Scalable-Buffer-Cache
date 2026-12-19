# Kết quả và log

## Kết quả dùng cho báo cáo và bảo vệ

| Nguồn | Phạm vi | Tài liệu |
|---|---|---|
| PR [#34](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/pull/34) | 10 mẫu mỗi điểm trên 1 và 4 CPU, đối chứng B0/V4/V5 | [Bảng số liệu](20261219-main-b70e46e/README.md) · [Manifest](20261219-main-b70e46e/perf/manifest.json) |
| PR [#35](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/pull/35) | 8/8 kịch bản trên xv6 | [Bảng đối chiếu](demo/README.md) · [Log đầy đủ](demo/demo-26122.log) |

### Nghiệm thu sau tích hợp V5

Tại `b70e46e`, P02 trên 4 CPU giảm từ 33 xuống 25 tick khi bật đọc trước. Mức 96 → 137 tick dưới đây thuộc phiên bản tuần 7. Giữ hai bộ kết quả riêng khi phân tích quá trình tối ưu. [Cách chạy lại](../tests/README.md#đo-hiệu-năng).

[Ma trận 21 mã](../tests/README.md#ma-trận-21-mã) · [Phân công và PR](../docs/contributions.md) · [Hướng dẫn demo](../demo/README.md)

## Minh chứng lịch sử tuần 7

| Nội dung | Kết quả | Log và số liệu |
|---|---|---|
| Stock, kernel, stress và P01/P04 | 30 lượt stress ở mỗi mức 1 và 4 CPU; 40 mẫu benchmark 4 CPU | [Bảng của Quang](week07/cpus4/quang/summary.md) |
| P02 đọc tuần tự | 5 mẫu mỗi cấu hình. Trung vị C0/C1 là 96/137 tick; tổng lượt đọc đĩa đều là 19.598/mẫu | [Bảng của Trung và 10 raw log](p02/p02_summary.md) |
| Self-test và tài nguyên | C0/C1 đều có delta trang và inode bằng 0 trong workload tạo–ghi–xóa file của week7check | [Snapshot trước/sau](week07/cpus4/week7_summary.md) |
| B04 trên kernel nền | PASS trên B0, 4 CPU, 4.096 byte | [Raw log](week07/cpus4/b04-b0-20261211-211440-t2_8bk54/B0-B04.log) |
| D03 trên B0 | Đọc chung và file riêng, 20 vòng ở 4 CPU | [Raw log stress](week07/cpus4/quang/stress/59f4752ab023-B0-STRESS-cpus4-run01.log) |
| resources-suite | PASS trên C0/C1, delta trang và inode đều bằng 0 | [C0](week07/cpus4/run-20261211-210450-dclxob5t/C0-self1-week7check-suite.log) · [C1](week07/cpus4/run-20261211-210450-dclxob5t/C1-self1-week7check-suite.log) · [38 kết quả](week07/cpus4/run-20261211-210450-dclxob5t/summary.md) |
| Kiểm thử dữ liệu và R08 | B04, D01–D04, D07, D08 đều PASS trên C0/C1. R08 ghi 0 lần kích hoạt ở C0 và 31 ở C1, tối đa 2 block dữ liệu/lần | [Log và ảnh của Hải](week07/cpus4/hai/README.md) |

## Số liệu các tuần trước

Kết quả đọc đồng thời và tranh chấp khóa của Quang ở [P01/P04 tuần 6](integration/week06-quang/summary.md).

Mỗi lần đo mới cần ghi commit, công cụ, số CPU, cấu hình cache, tải thử, số lần lặp và log gốc. Giữ riêng các lần đo thất bại để truy tìm nguyên nhân.
