# [26122] Theo dõi thời điểm buffer rảnh và tách bộ đếm đọc đĩa

Phụ trách rà soát và tích hợp theo phân công của nhóm — Nguyễn Thành Trung (20233680).

## Phạm vi

Chuẩn bị dữ liệu LRU cho bước chọn buffer. Mảng `idle_since` ghi thời điểm trả tham chiếu cuối. Hàm `take_reference` xóa dấu thời gian rảnh khi lấy lại buffer. Hàm `count_read` tách số yêu cầu đọc do ứng dụng và do đọc trước. Phần này vẫn giữ khóa cấp phát cũ cho đến PR kế tiếp.

## Minh chứng gốc của nhóm

K05, K06, K07 và S02 đạt ở C0, C1 với 4 CPU. P02 đo 10 mẫu mỗi chế độ trên V5. Trung vị giảm từ 24 xuống 20 tick trên 1 CPU và từ 32 xuống 24 tick trên 4 CPU. Số yêu cầu đĩa giảm từ 19.598 xuống 10.198. Kết quả có đóng góp của cơ chế đọc gộp trong PR thứ ba.

Các tệp đính kèm được trích từ `evidence-26122-V5.tar.gz` của nhóm, đo trên [bản V5 đầy đủ](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/commit/af4caad96fed483c50178f927a265c0da973ebe5). Các mẫu B0 và V4 trong đó là đối chứng. Mốc đo khác SHA của PR này. Chỉ sử dụng số liệu trên để mô tả kết quả tích hợp. Các tệp CSV giữ nguyên tên log gốc, thư mục này chỉ chứa phần minh chứng đã chọn.

## Nội dung cần kiểm tra khi tích hợp

Kiểm tra thay đổi refcnt từ 2 xuống 1 và từ 1 xuống 0. Đối chiếu K05–K07 và S02 trong log mới. Sau khi tích hợp đủ ba PR, đối chiếu P02 cả hai mức CPU.
