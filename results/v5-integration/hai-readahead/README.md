# [26122] Đọc trước hai khối liền kề qua VirtIO và kiểm tra dữ liệu

Phụ trách rà soát và tích hợp theo phân công của nhóm — Nguyễn Xuân Hải (20233383).

## Phạm vi

Tích hợp cửa sổ đọc trước theo tệp, prefetch_pair, tryacquiresleep và đường đọc gộp hai khối vật lý liên tiếp trong VirtIO. Giữ đường đọc đơn khi không thể ghép. Bổ sung kiểm tra trace và workflow nguyên bản V5. Workflow này chỉ tự chạy khi push lên perf/26122-cache-v5.

## Minh chứng gốc của nhóm

Kiểm tra đọc gộp ghi nhận 465 yêu cầu trên 1 CPU và 335 trên 4 CPU, đúng dữ liệu và EOF. D03 đạt 60/60 lần chạy trên B0, C0, C1. D04, D07, D08 và R08 đạt ở 4 CPU. R08 ghi 14 lần kích hoạt và 28 sự kiện dữ liệu ở C1.

Các tệp đính kèm được trích từ `evidence-26122-V5.tar.gz` của nhóm, đo trên [bản V5 đầy đủ](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/commit/af4caad96fed483c50178f927a265c0da973ebe5). Các mẫu B0 và V4 trong đó là đối chứng. Mốc đo khác SHA của PR này. Chỉ sử dụng số liệu trên để mô tả kết quả tích hợp. Các tệp CSV giữ nguyên tên log gốc, thư mục này chỉ chứa phần minh chứng đã chọn.

## Nội dung cần kiểm tra khi tích hợp

Đối chiếu hai block liên tiếp, EOF, khối gián tiếp và trường hợp buffer thứ hai bận. Kiểm tra D03, D04, D07, D08 và R08. Phối hợp với Trung và Quang để đo lại bản ghép cuối.
