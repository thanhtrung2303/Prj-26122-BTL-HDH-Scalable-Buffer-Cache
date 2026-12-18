# [26122] Giữ chỗ buffer theo slot và đo tranh chấp khóa

Phụ trách rà soát và tích hợp theo phân công của nhóm — Đồng Xuân Quang (20233603).

## Phạm vi

Chuyển từ 13 sang 97 bucket, căn hàng 64 byte, giữ chỗ theo slot và kiểm tra lại ánh xạ khi đã khóa bucket. Tách bget_ref để cấp tham chiếu trước khi lấy khóa ngủ. Chỉ gọi wakeup khi có bên chờ. Cập nhật runner cho 1 và 4 CPU, bao gồm phép đo P02 để Trung tổng hợp sau khi tích hợp.

## Minh chứng gốc của nhóm

K01, K03 và K09 đạt trên cả C0, C1 ở 4 CPU. P01 của V5 cao hơn B0 từ 100,25% đến 114,35%. P04 trên 4 CPU giảm 84,56% ở cold và 87,17% ở warm. Trên 1 CPU cả ba bản đều có số lần thử khóa thất bại bằng 0.

Các tệp đính kèm được trích từ `evidence-26122-V5.tar.gz` của nhóm, đo trên [bản V5 đầy đủ](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/commit/af4caad96fed483c50178f927a265c0da973ebe5). Các mẫu B0 và V4 trong đó là đối chứng. Mốc đo khác SHA của PR này. Chỉ sử dụng số liệu trên để mô tả kết quả tích hợp. Các tệp CSV giữ nguyên tên log gốc, thư mục này chỉ chứa phần minh chứng đã chọn.

## Nội dung cần kiểm tra khi tích hợp

Kiểm tra thứ tự khóa và mọi nhánh trả slot. Xác nhận K01 chỉ cấp phát một lần, K03 không mất ánh xạ, K09 không đọc đĩa khi đã ghim đủ 30 buffer. Chỉ đo P01/P04 chính thức sau khi ghép đủ ba phần.
