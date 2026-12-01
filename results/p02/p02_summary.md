# Tổng hợp kết quả benchmark P02 -- Buffer Cache và Read-Ahead

**Trạng thái:** Đã hoàn thành 5 lần đo cho mỗi cấu hình C0 và C1\
**Mục đích:** Ghi nhận kết quả tuần 6 trước khi nhóm tiến hành phân tích
và quyết định có cần tối ưu code hay không.

## 1. Mục tiêu kiểm thử

P02 dùng workload đọc tuần tự một file có kích thước 192 block, mỗi
block 512 byte. Benchmark thực hiện 200 lượt đọc toàn bộ file để so sánh
hai cấu hình:

-   **C0 -- Read-ahead OFF:** Tắt read-ahead.
-   **C1 -- Read-ahead ON:** Bật read-ahead.

Mục tiêu là quan sát thời gian đọc tuần tự, cache hit/miss và số lần đọc
đĩa được ghi nhận bởi bộ đếm của buffer cache.

## 2. Cấu hình và workload

  Thông số                                       Giá trị
  ------------------------ -----------------------------
  Số CPU QEMU                               3 (`CPUS=3`)
  Kích thước block                              512 byte
  Số block trong file                                192
  Kích thước file                   98,304 byte (96 KiB)
  Số lượt đọc toàn file                              200
  Tổng dữ liệu đọc           19,660,800 byte (18.75 MiB)
  Số lần đo mỗi cấu hình                               5
  Read-ahead                             C0: OFF; C1: ON

Mỗi lượt benchmark mở file `p02data`, đọc tuần tự cho đến EOF rồi đóng
file. Benchmark kiểm tra số byte đọc được ở từng lượt và chỉ được xem là
thành công khi hoàn thành đủ 200 lượt.

Các log hợp lệ đều ghi nhận:

-   `passes: 200`
-   `bytes_read: 19660800`
-   `qemu_status: 0`
-   `benchmark_status: PASS`
-   Cùng source hash:
    `6ec64d1679808f2885006310470a9dbd0b98ec6b1f2934c7305ce85f9cd62eba`

Do đó, 10 lần chạy được tổng hợp dưới đây đều hoàn thành đúng workload
dự kiến và dùng cùng mã nguồn theo hash ghi trong log.

## 3. Kết quả đo

### 3.1. Thời gian chạy

Đơn vị `elapsed_ticks` là tick của xv6.

          Lần chạy   C0 -- Read-ahead OFF   C1 -- Read-ahead ON
  ---------------- ---------------------- ---------------------
                 1                     76                   116
                 2                     78                   110
                 3                     75                   118
                 4                     78                   115
                 5                     74                   116
      **Trung vị**                 **76**               **116**
    **Trung bình**               **76.2**             **115.0**

Với cùng lượng dữ liệu 19,660,800 byte, cấu hình C1 có trung vị 116
ticks, cao hơn C0 (76 ticks) khoảng **52.6%**. Xét theo thông lượng tính
từ trung vị, C1 đạt khoảng **65.5%** thông lượng của C0, tức thấp hơn
khoảng **34.5%** trong workload này.

`uptime()` trả về tick của kernel. Theo cấu hình timer trong mã nguồn
xv6 hiện tại, một tick xấp xỉ 0.1 giây. Vì vậy có thể ước lượng thời
gian trung vị tương ứng khoảng 7.6 giây ở C0 và 11.6 giây ở C1. Đây là
quy đổi gần đúng; nên ưu tiên báo cáo số tick đo được.

### 3.2. Cache lookup và disk read

  Chỉ số                       C0 -- Read-ahead OFF   C1 -- Read-ahead ON
  -------------------------- ---------------------- ---------------------
  Demand lookups                             78,200                78,200
  Demand lookup hits                         58,602                77,402
  Demand lookup misses                       19,598                   798
  Demand disk reads                          19,598                   798
  Read-ahead lookups                              0               142,000
  Read-ahead lookup hits                          0               123,200
  Read-ahead lookup misses                        0                18,800
  Read-ahead skips                                0                     0
  Read-ahead disk reads                           0                18,800
  **Total disk reads**                   **19,598**            **19,598**

### 3.3. Các tỷ lệ đáng chú ý

-   **Demand cache hit rate của C0:** 58,602 / 78,200 ≈ **74.94%**.
-   **Demand cache hit rate của C1:** 77,402 / 78,200 ≈ **98.98%**.
-   Demand hit rate tăng khoảng **24.04 điểm phần trăm** khi bật
    read-ahead.
-   Demand disk reads giảm từ 19,598 xuống 798, tương đương giảm khoảng
    **95.93%**.
-   Read-ahead lookup hit rate của C1: 123,200 / 142,000 ≈ **86.76%**.
-   Tổng số disk reads được bộ đếm ghi nhận ở hai cấu hình đều là
    **19,598**.

## 4. Nhận xét và phân tích ban đầu

### 4.1. Read-ahead có tác động tích cực đến demand cache hit

Khi bật read-ahead, demand lookup hit rate tăng từ khoảng 74.94% lên
98.98%. Số demand disk reads giảm mạnh, từ 19,598 xuống còn 798.

Kết quả này cho thấy dữ liệu được nạp trước đã giúp phần lớn các lần đọc
demand tìm thấy block trong buffer cache. Tuy nhiên, không thể chỉ dựa
vào demand hit rate để kết luận hiệu năng tổng thể tốt hơn.

### 4.2. Read-ahead chưa cải thiện thời gian chạy trong workload P02

Mặc dù demand disk reads giảm mạnh, C1 có trung vị 116 ticks, cao hơn
mức 76 ticks của C0. Thông lượng tính theo trung vị cũng thấp hơn khoảng
34.5%.

Một điểm đáng chú ý là tổng disk reads được ghi nhận ở hai cấu hình bằng
nhau. Trong C1, một phần lớn lượt đọc được chuyển từ demand path sang
read-ahead path:

-   C0: 19,598 demand disk reads.
-   C1: 798 demand disk reads và 18,800 read-ahead disk reads.

Như vậy, trong lần đo này, read-ahead chủ yếu thay đổi **thời điểm và
đường đi của các lần đọc**, chứ chưa làm giảm tổng số disk reads theo bộ
đếm hiện có.

### 4.3. Các khả năng cần nhóm kiểm tra thêm

Kết quả hiện tại cho thấy có sự đánh đổi giữa demand cache hit và thời
gian hoàn thành benchmark. Chưa đủ dữ liệu để kết luận nguyên nhân duy
nhất. Sau khi các thành viên hoàn thành phần việc, nhóm nên cùng kiểm
tra:

1.  Read-ahead có đang thực hiện đồng bộ trên đường đọc demand hay
    không, và chi phí chờ I/O ảnh hưởng thế nào đến thời gian đọc.
2.  Số lần gọi `bread_ra()`, số block được prefetch và mức độ hữu ích
    của từng block được nạp trước.
3.  Tác động của cơ chế hash bucket, lock và buffer lookup lên đường
    chạy read-ahead.
4.  Ảnh hưởng của cache eviction và thứ tự truy cập đến việc dữ liệu
    được prefetch có còn trong cache khi demand read cần đến hay không.
5.  Tính ổn định của kết quả qua nhiều lần chạy và các workload tuần tự
    khác.

Các mục trên là hướng điều tra, không phải kết luận nguyên nhân đã được
xác nhận.

## 5. Lưu ý khi diễn giải số liệu

-   `elapsed_ticks` đo thời gian benchmark theo tick của xv6; đây không
    phải phép đo thời gian độ phân giải cao.
-   `demand_lookup_hit` phản ánh lookup demand tìm thấy buffer trong
    cache; không tự nó chứng minh dữ liệu đã sẵn sàng mà không phải chờ.
-   `read_ahead_lookup_hit` là kết quả lookup buffer của read-ahead,
    không đồng nghĩa mọi prefetch đều đem lại lợi ích cho demand read.
-   `read_ahead_skips = 0` chỉ cho biết bộ đếm skip không tăng trong các
    lần đo; không chứng minh mọi block prefetch đều hữu ích.
-   `total_disk_reads` ở đây là tổng các bộ đếm demand disk reads và
    read-ahead disk reads của chương trình, không phải phép đo độc lập
    trực tiếp tại thiết bị lưu trữ.
-   Thời gian `end-start` được lấy trước lời gọi `cachestat()`, do đó
    thời gian truy xuất thống kê sau benchmark không nằm trong
    `elapsed_ticks`.
-   Benchmark thực hiện 200 lượt quét tuần tự; đây là workload cụ thể
    của P02, không đại diện cho mọi kiểu truy cập file.

## 6. Kết luận tạm thời

P02 đã hoàn thành 5 lần đo cho mỗi cấu hình C0 và C1. Các log đều đạt
điều kiện kiểm tra workload và dùng cùng source hash.

Trong workload hiện tại, bật read-ahead giúp demand cache hit rate tăng
đáng kể và demand disk reads giảm khoảng 95.93%. Tuy nhiên, tổng disk
reads theo bộ đếm không giảm, trong khi thời gian chạy trung vị tăng từ
76 lên 116 ticks. Vì vậy, **read-ahead hiện chưa cho thấy cải thiện
thông lượng đọc tuần tự trong benchmark P02 này**.

Nhóm tạm thời giữ nguyên kết quả đo và chưa đưa ra quyết định sửa code.
Sau khi Quang và Hải hoàn thành phần việc liên quan, nhóm sẽ rà soát
chung đường đi của buffer cache và read-ahead, kiểm tra các khả năng nêu
trên, rồi mới quyết định có cần thay đổi thiết kế hoặc tham số hay
không.

------------------------------------------------------------------------

**Đề xuất lưu file:** `results/p02_summary.md`
