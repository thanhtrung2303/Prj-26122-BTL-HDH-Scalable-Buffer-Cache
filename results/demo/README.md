# Kết quả demo xv6 ngày 19/12/2026

**8/8 kịch bản thành công** trên QEMU. [Log đầy đủ](demo-26122.log) được đưa vào repo qua PR [#35](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/pull/35). [Hướng dẫn chạy lại](../../demo/README.md).

| Kịch bản | 1 CPU | 4 CPU | Dòng trong log |
|---|---|---|---|
| `cread` | PASS, 20 vòng | PASS, 20 vòng | [108–114](demo-26122.log#L108-L114) · [273–279](demo-26122.log#L273-L279) |
| `lru` | LIVE PASS, K01 bỏ qua | LIVE PASS, K01 PASS | [115–124](demo-26122.log#L115-L124) · [280–289](demo-26122.log#L280-L289) |
| `perf` | 4/4 lượt kiểm tra dữ liệu đạt | 4/4 lượt kiểm tra dữ liệu đạt | [125–151](demo-26122.log#L125-L151) · [290–316](demo-26122.log#L290-L316) |
| `ra` | PASS, 9.400 lần đọc theo cặp | PASS, 9.400 lần đọc theo cặp | [152–161](demo-26122.log#L152-L161) · [317–326](demo-26122.log#L317-L326) |

K01 cần hai hart để tạo hai lần trượt cache đồng thời. K03, K05, K06, K07 và K09 đều đạt trên hai cấu hình. Khi gọi `lru`, cả hai lần kiểm tra trực tiếp ghi nhận 30 buffer đã ánh xạ, 30 buffer rỗi và slot kế tiếp là 13. Chỉ số slot có thể thay đổi giữa các lần chạy.

## Số đo trực tiếp

| Phép đo | 1 CPU | 4 CPU |
|---|---:|---:|
| P01 lần đầu / lặp lại (MiB/s) | 7,64 / 8,94 | 8,19 / 8,42 |
| P04 lần đầu / lặp lại (lần thử khóa thất bại) | 0 / 0 | 848 / 999 |
| Thời gian OFF → ON (tick) | 25 → 20 (giảm 20,00%) | 36 → 29 (giảm 19,44%) |
| Yêu cầu đọc đĩa OFF → ON | 19.600 → 10.200 | 19.600 → 10.200 |

Với cùng 19.660.800 byte mỗi chế độ, số yêu cầu đọc đĩa giảm 47,96% trên cả hai cấu hình. Mỗi lần chạy ON ghi nhận 35.600 lượt tra cứu đọc trước và 9.400 lần kích hoạt. Khi OFF, các bộ đếm này đều bằng 0.

## Cách sử dụng minh chứng

- Dòng [161](demo-26122.log#L161) và [326](demo-26122.log#L326) xác nhận kết quả của runner. Cảnh báo liên kết RWX ở dòng 47 và 207 không làm gián đoạn hai lần khởi động.
- `perf` dùng bộ đếm thời gian trong máy khách. Các dòng sau `ARCHIVE ONLY` là trung vị đã lưu từ lần đo trước. Hai lượt trực tiếp dùng chung một lần khởi động.
- Dùng [benchmark chính thức](../20261219-main-b70e46e/README.md) để báo cáo P01, P02 và P04. Ghi rõ nguồn khi trích số tick và số yêu cầu đĩa vì hai quy trình đo có phạm vi khác nhau.
