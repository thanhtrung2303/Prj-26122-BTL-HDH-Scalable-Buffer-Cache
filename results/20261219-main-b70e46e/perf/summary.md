# So sánh B0, V4 và V5

V4 có 13 bucket, V5 có 97 bucket. Cả hai dùng 30 buffer. P04 đếm số vòng thử spinlock thất bại, không đếm số lần quét lại khi chọn buffer.

P01 dùng MiB/s trung bình. P04 dùng số lần thử khóa thất bại trung bình. Hai phép đo dùng cùng ảnh đĩa, đọc trước tắt. P02 dùng trung vị tick khi tắt (C0) và bật (C1).
P04 trên 1 CPU thường bằng 0. Đánh giá tranh chấp trên 4 CPU. Các nhận xét chỉ mô tả chiều thay đổi, cần xem độ phân tán trong từng thư mục.

## 1 CPU

| Chỉ số | So sánh | Trước | Sau | Thay đổi | Nhận xét |
|---|---|---:|---:|---:|---|
| P01 cold | B0 → V5 | 3.906 | 7.758 | +98.58% | Tốt hơn |
| P01 cold | V4 → V5 | 8.122 | 7.758 | -4.48% | Kém hơn |
| P04 cold | B0 → V5 | 0.000 | 0.000 | n/a | Đối chứng 1 CPU |
| P04 cold | V4 → V5 | 0.000 | 0.000 | n/a | Đối chứng 1 CPU |
| P01 warm | B0 → V5 | 4.778 | 9.824 | +105.61% | Tốt hơn |
| P01 warm | V4 → V5 | 10.132 | 9.824 | -3.03% | Kém hơn |
| P04 warm | B0 → V5 | 0.000 | 0.000 | n/a | Đối chứng 1 CPU |
| P04 warm | V4 → V5 | 0.000 | 0.000 | n/a | Đối chứng 1 CPU |
| P02 seq | V4-C0 → V4-C1 | 24.000 | 20.000 | -16.67% | Tốt hơn |
| P02 seq | V5-C0 → V5-C1 | 24.000 | 20.000 | -16.67% | Tốt hơn |
| P02 seq | V4-C1 → V5-C1 | 20.000 | 20.000 | +0.00% | Bằng nhau |

## 4 CPU

| Chỉ số | So sánh | Trước | Sau | Thay đổi | Nhận xét |
|---|---|---:|---:|---:|---|
| P01 cold | B0 → V5 | 4.188 | 8.761 | +109.21% | Tốt hơn |
| P01 cold | V4 → V5 | 8.650 | 8.761 | +1.28% | Tốt hơn |
| P04 cold | B0 → V5 | 9932.100 | 1520.100 | -84.70% | Tốt hơn |
| P04 cold | V4 → V5 | 39566.500 | 1520.100 | -96.16% | Tốt hơn |
| P01 warm | B0 → V5 | 4.430 | 8.822 | +99.14% | Tốt hơn |
| P01 warm | V4 → V5 | 9.110 | 8.822 | -3.16% | Kém hơn |
| P04 warm | B0 → V5 | 9419.600 | 1247.600 | -86.76% | Tốt hơn |
| P04 warm | V4 → V5 | 41269.700 | 1247.600 | -96.98% | Tốt hơn |
| P02 seq | V4-C0 → V4-C1 | 31.500 | 24.000 | -23.81% | Tốt hơn |
| P02 seq | V5-C0 → V5-C1 | 33.000 | 25.000 | -24.24% | Tốt hơn |
| P02 seq | V4-C1 → V5-C1 | 24.000 | 25.000 | +4.17% | Kém hơn |

## Tỷ số thông lượng P01 với cùng 4 tiến trình đọc

| Bản | Pha | 1 CPU | 4 CPU | 4 CPU / 1 CPU |
|---|---|---:|---:|---:|
| B0 | cold | 3.906 | 4.188 | 1.072× |
| B0 | warm | 4.778 | 4.430 | 0.927× |
| V4 | cold | 8.122 | 8.650 | 1.065× |
| V4 | warm | 10.132 | 9.110 | 0.899× |
| V5 | cold | 7.758 | 8.761 | 1.129× |
| V5 | warm | 9.824 | 8.822 | 0.898× |
