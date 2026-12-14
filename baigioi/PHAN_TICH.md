# Phân tích và thiết kế: cáp treo Vinpearl

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| Xem hàng chờ | Không nhập | Danh sách vé theo thứ tự; `Đang chờ k/sức chứa khách` | Khi đầy thêm ` (đầy)` |
| Khách xếp hàng | Chuỗi số khách, 1-10 | `Đã cấp vé CTxxxx đến CTyyyy.` | Nhóm không vừa: `Lỗi: Hàng chờ chỉ còn r chỗ`; sai số: `Lỗi: Số khách phải từ 1 đến 10` |
| Cabin rời ga | Không nhập | `Cabin chở: ...` tối đa 6 vé | Rỗng: `Lỗi: Không có khách đang chờ` |
| Chọn giải pháp | 1 hoặc 2 | `Đang dùng giải pháp 1/2, giữ k khách.` | Lựa chọn khác: `Lựa chọn không hợp lệ.` |
| Đo so sánh | Không nhập | Bảng n, thời gian QueueV1 và QueueV2 | Không có |
| Thoát | Không nhập | `Cáp treo dừng hoạt động. Tạm biệt!` | Không có |

## 2. Luồng chương trình

1. Tạo ga mẫu bằng `make_station()` với sức chứa 12 và 8 khách ban đầu.
2. In menu chính và đọc lựa chọn.
3. Với xem hàng chờ, gọi `items()`, `size()`, `is_full()` và in theo đúng định dạng.
4. Với xếp hàng, đọc chuỗi số khách, gọi `join()` để kiểm tra và cấp vé nguyên tử.
5. Với cabin, gọi `board()` để lấy tối đa 6 vé; không lấy một phần khi dữ liệu không hợp lệ.
6. Với đổi giải pháp, đọc 1/2, gọi `switch()` để tạo hàng mới cùng sức chứa và chuyển toàn bộ vé.
7. Với đo, gọi `benchmark(SIZES)` rồi in bảng kết quả.
8. Lựa chọn 6 kết thúc vòng lặp.

Mã giả cho `join(station, n_text)`:

```text
kiểm tra n_text có phải số nguyên trong [1,10]
nếu sai: báo Số khách phải từ 1 đến 10
còn_chỗ = capacity - size
nếu n > còn_chỗ: báo Hàng chờ chỉ còn <còn_chỗ> chỗ
với i trong n lượt:
    issued = issued + 1
    enqueue("CT" + bốn chữ số của issued)
trả về danh sách vé
```

## 3. Hai giải pháp

### Giải pháp 1

`QueueV1` dùng `list` để lưu vé theo thứ tự. `enqueue()` thêm cuối bằng `append`, `dequeue()` lấy phần tử đầu bằng `pop(0)`, `peek()` đọc phần tử đầu. `items()` trả bản sao danh sách.

Sau Bẫy 1 khi sức chứa 3:

```text
enqueue(a): [a, ., .] -> [a]
enqueue(b): [a, b, .] -> [a, b]
enqueue(c): [a, b, c] -> [a, b, c]
dequeue():  [b, c, .] sau pop(0), đang giữ b, c
enqueue(d): [b, c, d]
```

`pop(0)` dời tối đa `size() - 1` phần tử; lấy một phần tử hằng `k` dời `n-k` phần tử còn lại. `enqueue()` và `peek()` là O(1), `dequeue()` là O(n).

### Giải pháp 2

`QueueV2` dùng một list cố định `[None] * capacity`, hai con trỏ vòng `_head`, `_tail` và biến đếm `_count`. Vùng lưu trữ chỉ được tạo một lần trong `__init__()`. Khi thêm, ghi tại `_tail` rồi tăng vòng tròn; khi lấy, đọc tại `_head` rồi tăng vòng tròn.

Sau Bẫy 1:

```text
đầu head=0, tail=0
enqueue(a): [a, ., .], head=0, tail=1
enqueue(b): [a, b, .], head=0, tail=2
enqueue(c): [a, b, c], head=0, tail=0
dequeue(a): [., b, c], head=1, tail=0
enqueue(d): [d, b, c], head=1, tail=1
items(): [b, c, d]
```

Mỗi lần lấy không dời phần tử nào, chỉ thay `_head`; `enqueue`, `dequeue`, `peek`, `size`, `is_full` đều O(1).

## 4. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ (Big-O, số đo) | `dequeue` O(n); 20k/40k/80k lần hai vòng: 69.99/255.59/962.29 ms | Toàn bộ thao tác chính O(1); 20k/40k/80k: 11.04/26.04/40.16 ms |
| Bộ nhớ | O(n), list có thể dời và cấp phát lại | O(capacity), list cố định một lần |
| Độ dễ đọc | Rất dễ đọc, ít thuộc tính | Cần hiểu con trỏ vòng và vùng trống |
| Dễ bảo trì | Dễ sửa, nhưng hiệu năng kém khi tăng tải | Phức tạp hơn một chút, nhưng bỏ triệt để thao tác dời phần tử |
| Phù hợp ngày lễ | Không phù hợp khi hàng chục nghìn khách | Phù hợp khu chờ lớn và thao tác hai đầu |

Phiên bản Python, máy đo:

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|
| 20.000 | 69.99 | 11.04 |
| 40.000 | 255.59 | 26.04 |
| 80.000 | 962.29 | 40.16 |

Lựa chọn và lý do:

Chọn `QueueV2` làm giải pháp hệ thống mặc định và vẫn giữ `QueueV1` để đổi tại thời điểm chạy. Danh sách vòng tròn có đủ 100.000 chỗ, không dời phần tử khi cabin rời ga, nên đáp ứng tốt ngày lễ và đợt đặt vé trực tuyến. `QueueV1` hữu ích khi code cần đơn giản và tải nhỏ, nhưng không phù hợp với quy mô hàng chục nghìn khách.
