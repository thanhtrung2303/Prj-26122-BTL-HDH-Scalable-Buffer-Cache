# Hash bucket và cấp phát buffer

[Thiết kế V5](README.md) · Đồng Xuân Quang · [Mã nguồn đã đo](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/tree/b70e46eacad3eb36f786e135daf056d8bf0f0c92)

## Ánh xạ và khởi tạo

Trong [bio.c](../../kernel/bio.c), `binit` khởi tạo 97 danh sách rỗng, mỗi danh sách có một spinlock. Mảng 30 buffer dùng chung cho mọi bucket. Mỗi vị trí trong mảng (slot) có một khóa giữ chỗ. Từng [struct buf](../../kernel/buf.h) có khóa ngủ để bảo vệ dữ liệu.

`cache_hash(dev, blockno) = ((uint64)blockno + dev) % 97`

Ví dụ trên thiết bị 1, block 5 và 102 cùng vào bucket 6. `lookup` duyệt chuỗi `hnext`, kiểm tra `mapped`, `dev` và `blockno` nên có thể phân biệt hai block. Tại mọi thời điểm, mỗi cặp thiết bị và block có tối đa một ánh xạ.

## Khi tìm thấy buffer

1. `bget_ref` lấy khóa bucket đích và tìm ánh xạ.
2. `take_reference` xóa dấu rỗi nếu số tham chiếu đang bằng 0, rồi tăng `refcnt`. Kernel ghi nhận hit theo nguồn truy cập.
3. Sau khi nhả khóa bucket, `bget_source` mới chờ khóa ngủ. Tham chiếu vừa lấy bảo vệ ánh xạ trong lúc chờ.
4. `bread_source` kiểm tra `valid` sau khi lấy được khóa ngủ. Một ánh xạ vừa được công bố có thể vẫn cần đọc đĩa.

## Khi lần tra cứu đầu tiên trượt

| Bước | Hành động | Lý do |
|---|---|---|
| Chọn | Nhả khóa đích, gọi `oldest_slot` để lấy chỉ số và timestamp | Tránh giữ khóa đích trong suốt lần quét |
| Giữ chỗ | Gọi `push_off`, khóa slot, kiểm tra lại `reserved` và `idle_since`, đặt cờ rồi nhả khóa slot | Hai CPU không cùng chuyển một slot |
| Khóa bucket | Lấy khóa nguồn và đích theo thứ tự chỉ số tăng dần, chỉ lấy một khóa nếu trùng | Các đường chuyển ánh xạ cùng tuân theo một thứ tự |
| Tra lại | Tìm lại `(dev, blockno)` ở đích. Nếu đã có, lấy tham chiếu và tính hit | CPU khác có thể vừa cài cùng khóa |
| Xác minh | Nếu `refcnt` khác 0 hoặc timestamp của buffer đã ánh xạ đổi, hủy giữ chỗ và thử lại | Giữ chỗ vẫn cho phép hit và pin |
| Công bố | Xóa dấu rỗi, gỡ ánh xạ cũ, gán khóa mới, đặt `mapped=1`, `valid=0`, `refcnt=1`, `lastuse=0`, nối vào đầu danh sách đích | Chỉ lần cài thành công mới tính miss |

`unlock_pair` nhả khóa bucket theo thứ tự ngược, xóa cờ giữ chỗ rồi gọi `pop_off`. Nếu không chọn được slot, kernel lấy tất cả khóa bucket để xác nhận tình trạng hết chỗ. [Quy tắc LRU](timestamp_lru.md) mô tả từng kết quả của bước này.

## Hai CPU cùng tra cứu một block

Giả sử A và B đều không tìm thấy block X. A cài X trước. Khi B lấy được khóa đích, lần tra lại phát hiện X và B dùng chính buffer đó. Kết quả K01 trên 4 CPU là hai lượt tra cứu, một miss, một hit và một lần cấp phát. [Log K01](../../results/demo/demo-26122.log#L262-L263) ghi cả bộ đếm và kết quả kiểm tra. K03 kiểm tra việc chuyển giữa hai bucket và tái sử dụng trong cùng bucket.

## Đánh đổi

Nhiều bucket giúp tách các luồng truy cập khác block. Xung đột băm, quét nạn nhân và khóa đồng hồ vẫn có chi phí. Trong [P04 trên 4 CPU](../../results/20261219-main-b70e46e/perf/summary.md), số lần thử khóa thất bại trung bình so với B0 giảm 84,70% ở pha lạnh và 86,76% ở pha ấm. P04 đo số lần thử thất bại, không đo số giây chờ.

[Ma trận 21 mã](../../tests/README.md#ma-trận-21-mã) · [Kết quả demo](../../results/demo/README.md) · [Bản trước khi hợp nhất](https://github.com/thanhtrung2303/Prj-26122-BTL-HDH-Scalable-Buffer-Cache/blob/701b86b03096226454f766b4e92ae5a75443e33d/docs/design/hash-bucket.md)
