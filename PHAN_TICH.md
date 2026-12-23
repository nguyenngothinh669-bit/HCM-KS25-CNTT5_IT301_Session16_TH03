# Phân tích và thiết kế: lịch suất chiếu Galaxy

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem suất chiếu | Chọn `1`, sau đó chọn menu phụ `1` (theo giờ) hoặc `2` (theo ghế trống) (`str`) | Danh sách suất chiếu dạng `S2 \| 09:15 \| Lật Mặt 8 \| 120 ghế trống` (0 ghế in `Hết vé`) và dòng `(xếp xong sau <k> lượt)` (lịch gốc giữ nguyên) | Menu phụ khác `1`, `2`: `Lựa chọn không hợp lệ, vui lòng nhập 1 hoặc 2.` |
| 2. Thêm suất chiếu | Chọn `2`, mã suất (`str`), tên phim (`str`), giờ chiếu `HH:MM` (`str`), số ghế (`str`) | `Đã thêm suất <MÃ>` (mã viết hoa, thêm vào cuối lịch) | Mã rỗng/trùng (không phân biệt hoa thường): `Lỗi: Mã suất trống hoặc đã có: <MÃ>`<br>Tên phim rỗng: `Lỗi: Tên phim không được để trống`<br>Giờ sai dạng hoặc ngoài `08:00`–`23:59`: `Lỗi: Giờ chiếu phải có dạng HH:MM từ 08:00 đến 23:59`<br>Ghế không phải số nguyên `0`–`200`: `Lỗi: Số ghế phải là số nguyên từ 0 đến 200` |
| 3. Đặt vé | Chọn `3`, mã suất (`str`), số vé (`str`) | Trừ số ghế của suất và in `Đặt vé thành công. Còn <k> ghế` | Mã không tồn tại: `Lỗi: Không có suất <MÃ>`<br>Số vé không phải số nguyên `1`–`10`: `Lỗi: Số vé phải từ 1 đến 10`<br>Đặt vượt số ghế còn lại / suất hết vé: `Lỗi: Suất <MÃ> chỉ còn <k> ghế` (số ghế không bị thay đổi) |
| 4. Thoát | Chọn `4` (`str`) | `Tạm biệt!` và kết thúc chương trình | Lựa chọn ngoài `1`–`4`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` |

## 2. Luồng chương trình (cả menu phụ)

```text
1. Khởi tạo lịch mẫu: shows = make_shows()
2. Lặp vô hạn:
   a. Gọi show_menu()
   b. Đọc choice = input("Chọn chức năng (1-4): ").strip()
   c. Nếu choice == "1":
        In menu phụ: "1. Theo giờ chiếu" và "2. Theo ghế trống"
        Đọc sub_choice = input("Xếp theo (1-2): ").strip()
        - Nếu sub_choice == "1" -> mode = "gio"
        - Nếu sub_choice == "2" -> mode = "ghe"
        - Ngược lại -> in "Lựa chọn không hợp lệ, vui lòng nhập 1 hoặc 2." và quay lại menu chính
        Gọi sorted_shows, passes = sort_shows(shows, mode)
        In từng suất (0 ghế hiển thị "Hết vé")
        In "(xếp xong sau <passes> lượt)"
   d. Nếu choice == "2":
        Đọc mã suất, tên phim, giờ chiếu, số ghế trống
        Gọi add_show(...) trong try/except ValueError
        Thành công -> in "Đã thêm suất <mã>"; lỗi -> in "Lỗi: <thông báo>"
   e. Nếu choice == "3":
        Đọc mã suất, số vé cần đặt
        Gọi book(...) trong try/except ValueError
        Thành công -> in "Đặt vé thành công. Còn <k> ghế"; lỗi -> in "Lỗi: <thông báo>"
   f. Nếu choice == "4":
        In "Tạm biệt!" và dừng vòng lặp
   g. Ngược lại:
        In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4."
```

## 3. Hàm so sánh cho hai cách xếp

Mỗi suất chiếu có cấu trúc `[mã, tên_phim, giờ, ghế_trống]`. Hàm `_comes_before(a, b, mode)` trả về `True` khi suất `a` phải đứng trước suất `b`:

- **Chế độ `"gio"` (giờ chiếu tăng dần, cùng giờ theo mã tăng dần):**
  ```python
  (a[2], a[0]) < (b[2], b[0])
  ```
  Giờ định dạng `HH:MM` (luôn đủ 2 chữ số giờ và 2 chữ số phút) nên so sánh chuỗi tăng dần chính xác theo thời gian.

- **Chế độ `"ghe"` (ghế trống giảm dần, cùng số ghế theo mã tăng dần):**
  ```python
  (-a[3], a[0]) < (-b[3], b[0])
  ```
  Dùng `-a[3]` để đảo chiều so sánh số ghế (nhiều ghế hơn có giá trị âm nhỏ hơn nên đứng trước); khi `a[3] == b[3]` (ví dụ `S1` và `S5` cùng `42` ghế), so tiếp `a[0] < b[0]` nên `"S1"` đứng trước `"S5"`.

## 4. Bubble sort có cờ: giải thuật, lưu đồ, chạy tay

### Giải thuật từng bước (`sort_shows`)

1. Tạo bản sao `result = [show[:] for show in shows]`, đặt `n = len(result)` và `passes = 0`.
2. Lặp `i` từ `0` đến `n - 2`:
   - Đặt cờ `swapped = False` và tăng `passes += 1`.
   - Lặp `j` từ `0` đến `n - 2 - i`:
     - Nếu `_comes_before(result[j + 1], result[j], mode)` là `True`:
       - Hoán đổi `result[j]` và `result[j + 1]`.
       - Đặt `swapped = True`.
   - Nếu `swapped` vẫn là `False` (không có hoán đổi nào trong cả lượt) → dừng vòng lặp sớm (`break`).
3. Trả về `(result, passes)`.

### Lưu đồ thuật toán

```text
[Bắt đầu]
    |
    v
[Tạo bản sao result; passes = 0; i = 0]
    |
    v
<i < n - 1?> --(Sai)--> [Trả về (result, passes)] --> [Kết thúc]
    | (Đúng)
    v
[swapped = False; passes = passes + 1; j = 0]
    |
    v
<j < n - 1 - i?> --(Sai)--> <swapped == False?> --(Đúng)--> [Trả về (result, passes)] --> [Kết thúc]
    | (Đúng)                       | (Sai)
    v                              +--> [i = i + 1] --> (Quay lại kiểm tra i < n - 1)
<result[j+1] đứng trước result[j]?> --(Đúng)--> [Đổi chỗ result[j], result[j+1]; swapped = True]
    | (Sai)                                                |
    |<-----------------------------------------------------+
    v
[j = j + 1] --> (Quay lại kiểm tra j < n - 1 - i)
```

### Chạy tay xếp theo giờ (`mode = "gio"`) trên 5 suất mẫu

Danh sách ban đầu: `[S1 (19:30), S2 (09:15), S3 (14:00), S4 (10:45), S5 (21:50)]`

- **Lượt 1 (`i = 0`, duyệt `j = 0..3`):**
  - So `S1 (19:30)` và `S2 (09:15)` → đổi chỗ → `[S2, S1, S3, S4, S5]`
  - So `S1 (19:30)` và `S3 (14:00)` → đổi chỗ → `[S2, S3, S1, S4, S5]`
  - So `S1 (19:30)` và `S4 (10:45)` → đổi chỗ → `[S2, S3, S4, S1, S5]`
  - So `S1 (19:30)` và `S5 (21:50)` → giữ nguyên
  - **Kết quả sau lượt 1:** `[S2 (09:15), S3 (14:00), S4 (10:45), S1 (19:30), S5 (21:50)]`, cờ `swapped = True`.

- **Lượt 2 (`i = 1`, duyệt `j = 0..2`):**
  - So `S2 (09:15)` và `S3 (14:00)` → giữ nguyên
  - So `S3 (14:00)` và `S4 (10:45)` → đổi chỗ → `[S2, S4, S3, S1, S5]`
  - So `S3 (14:00)` và `S1 (19:30)` → giữ nguyên
  - **Kết quả sau lượt 2:** `[S2 (09:15), S4 (10:45), S3 (14:00), S1 (19:30), S5 (21:50)]`, cờ `swapped = True`.

- **Lượt 3 (`i = 2`, duyệt `j = 0..1`):**
  - So `S2 (09:15)` và `S4 (10:45)` → giữ nguyên
  - So `S4 (10:45)` và `S3 (14:00)` → giữ nguyên
  - **Kết quả sau lượt 3:** `[S2 (09:15), S4 (10:45), S3 (14:00), S1 (19:30), S5 (21:50)]`, cờ `swapped = False` → **Dừng sớm** (`passes = 3`).

**Vì sao lượt cuối không đổi chỗ mà vẫn phải chạy?**
Sau lượt 2, danh sách thực tế đã đúng thứ tự nhưng thuật toán **chưa thể chắc chắn** vì trong lượt 2 vẫn xảy ra phép đổi chỗ (`swapped = True`) — vẫn có khả năng còn cặp nghịch thế ở phần chưa cố định. Thuật toán bắt buộc phải chạy thêm lượt 3 để kiểm tra toàn bộ các cặp kề nhau còn lại; chỉ khi cả lượt 3 không phát sinh phép đổi chỗ nào (`swapped = False`) thì mới có đủ cơ sở khẳng định toàn bộ danh sách đã được sắp xếp và dừng lại.
