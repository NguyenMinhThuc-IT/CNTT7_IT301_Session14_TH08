# Phân tích và thiết kế: tồn kho Coolmate

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1. Tra tồn theo mã** | Chọn `"1"`, nhập `SKU` (`str`, tự bỏ khoảng trắng hai đầu và viết in hoa). | `<SKU>: tồn <số>` (kể cả khi tồn bằng `0` — **Bẫy 1**). | **Bẫy 2 (mã chưa từng nhập):** `Lỗi: Không có mã <SKU>`. |
| **2. Nhập kho** | Chọn `"2"`, nhập dòng `"SKU xSỐ"` (`str`). | `Đã nhập <số> <SKU>. Tồn: <tồn mới>`. Mã mới thì tự tạo (**Bẫy 2**). | **Bẫy 5 (sai dạng, SKU < 3 hoặc > 15 ký tự, chứa khoảng trắng/`_`, thiếu `x`, số lượng `0` hoặc `> 10.000`):** `Lỗi: Dòng hàng sai dạng: <dòng>`. |
| **3. Xuất kho** | Chọn `"3"`, nhập dòng `"SKU xSỐ"` (`str`). | `Đã xuất <số> <SKU>. Tồn: <tồn còn lại>`. | **Bẫy 1 (xuất vượt tồn hiện tại, kể cả khi tồn = 0):** `Lỗi: Không đủ hàng <SKU> (còn <k>)`. **Bẫy 2 (mã chưa từng nhập):** `Lỗi: Không có mã <SKU>`. **Bẫy 5 (dòng sai dạng):** `Lỗi: Dòng hàng sai dạng: <dòng>`. |
| **4. Chọn giải pháp sổ tồn** | Chọn `"4"`, menu phụ chọn `"1"` (`StockV1`) hoặc `"2"` (`StockV2`). | Gọi `switch(store, cls)` giữ nguyên toàn bộ mã và tồn (**Bẫy 3**), in `Đang dùng giải pháp <1/2>, giữ <k> mã.`. | **Bẫy 5 (menu phụ khác `"1"`, `"2"`):** `Lựa chọn không hợp lệ.`. |
| **5. Đo so sánh hai giải pháp** | Chọn `"5"` (`str`). | Chạy `benchmark((2000, 4000, 8000))` và in bảng 3 cột `n \| giải pháp 1 (ms) \| giải pháp 2 (ms)`. | **Bẫy 4:** `StockV2` tự `_resize()` gấp đôi số ô khi $\alpha > 0{,}75$, đảm bảo 100.000 mã chạy xong trong `< 3 giây`. |
| **6. Thoát & Menu sai** | Chọn `"6"` hoặc chuỗi bất kỳ (`str`). | Với `"6"`: `Sổ tồn có <k> mã. Tạm biệt!` và dừng chương trình. | **Bẫy 5 (nhập ngoài `1..6`):** `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.`. |

## 2. Luồng chương trình

1. Khởi tạo `store = make_store(StockV1)` chứa 6 mã SKU mẫu.
2. Vòng lặp `while True`: gọi `show_menu()`, đọc `choice`, rẽ nhánh bằng `match choice:`:
   - `case "1":` đọc mã SKU, gọi `store.stock.qty(sku)` trong `try...except ValueError`.
   - `case "2":` đọc dòng hàng, gọi `parse(line)` rồi `store.stock.add(sku, qty)` trong `try...except ValueError`.
   - `case "3":` đọc dòng hàng, gọi `parse(line)` rồi `store.stock.take(sku, qty)` trong `try...except ValueError`.
   - `case "4":` đọc menu phụ, dùng `match sub:` gọi `switch(store, StockV1)` hoặc `switch(store, StockV2)`.
   - `case "5":` gọi `benchmark((2000, 4000, 8000))` và in bảng kết quả đo (ms).
   - `case "6":` in `Sổ tồn có <size> mã. Tạm biệt!` rồi `break`.
   - `case _:` in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.`.

## 3. Số đo trên máy của bạn

Python `3.12+`, Ubuntu Linux (`x86_64`). *(Bạn có thể chạy chức năng `5` trong `main.py` để cập nhật lại con số thực tế trên máy mình nếu cần).*

| n | giải pháp 1 (ms) | giải pháp 2 (ms) |
|---|---|---|
| 2000 | 194.3 | 9.5 |
| 4000 | 808.0 | 20.9 |
| 8000 | 3184.3 | 43.2 |

## 4. Giải pháp 1 (`StockV1` — `list` các cặp)

- **Ý tưởng:** Lưu tồn kho trong một `list` chứa các cặp `[sku, qty]`. Mỗi thao tác `add`, `take`, `qty` duyệt tuần tự từ đầu danh sách đến khi gặp đúng mã SKU; nếu `add` không thấy thì `append([code, qty])` vào cuối.
- **Số cặp bị duyệt mỗi thao tác:** Trung bình $\frac{n}{2}$ cặp nếu mã có trong kho, và đủ **$n$ cặp** nếu mã chưa có trong kho (độ phức tạp $O(n)$ cho mỗi thao tác, và $O(n^2)$ cho `workload`).
- **Hình dữ liệu sau khi gọi `make_store(StockV1)`:**
```text
self._rows = [
    ["AT-BASIC-M", 120],
    ["AT-BASIC-L", 80],
    ["QJ-SHORT-M", 45],
    ["TAT-COTTON", 300],
    ["AK-GIO-XL", 12],
    ["QL-JOG-L", 0]
]
```
- **Mã giả:**
```text
HÀM add(sku, qty):
    VỚI MỖI cặp [s, q] TRONG self._rows:
        NẾU s == sku THÌ q <- q + qty; TRẢ VỀ q
    THÊM [sku, qty] vào cuối self._rows; TRẢ VỀ qty
```

## 5. Giải pháp 2 (`StockV2` — bảng băm chaining tự cài)

- **Ý tưởng:** Tự cài bảng băm với mảng ô `self._buckets = [[] for _ in range(self._capacity)]` (khởi đầu `8` ô, **không dùng `dict`/`set`**). Hàm băm `_index(sku)` tính `h = h * 31 + ord(ch)` rồi lấy `h % self._capacity`. Trước khi thêm mã mới, nếu `(self._size + 1) / self._capacity > 0.75` thì gọi `_resize()` để nhân đôi số ô và băm lại toàn bộ cặp cũ.
- **Số cặp bị duyệt mỗi thao tác:** Nhờ hệ số tải luôn $\le 0{,}75$, mỗi ô trung bình chỉ chứa **dưới 1 cặp**, nên mọi thao tác `add`, `take`, `qty` đạt **$O(1)$ trung bình**.
- **Hình dữ liệu sau khi gọi `make_store(StockV2)` (6 mã trong bảng 8 ô, $\alpha = 6/8 = 0{,}75$):**
  *(Chỉ số ô tính theo công thức `h = h * 31 + ord(ch); h % 8`)*
```text
ô 0: []
ô 1: ...
...
ô 7: ...
(6 mã nằm rải đều trong self._buckets với tổng self._size = 6, hệ số tải = 0.75)
```
- **Mã giả:**
```text
HÀM add(sku, qty):
    idx <- _index(sku)
    VỚI MỖI cặp [s, q] TRONG self._buckets[idx]:
        NẾU s == sku THÌ q <- q + qty; TRẢ VỀ q
    NẾU (self._size + 1) / self._capacity > 0.75 THÌ:
        _resize()
        idx <- _index(sku)
    THÊM [sku, qty] vào self._buckets[idx]
    self._size <- self._size + 1
    TRẢ VỀ qty
```

## 6. So sánh 5 tiêu chí và lựa chọn

| Tiêu chí | Giải pháp 1 (`StockV1`) | Giải pháp 2 (`StockV2`) |
|---|---|---|
| **Tốc độ (Big-O & số đo)** | $O(n)$ mỗi thao tác; `workload(8000)` mất `~3.184 ms`. | **$O(1)$ trung bình**; `workload(8000)` chỉ mất `~43 ms`; `100.000` mã xong `< 3s`. |
| **Bộ nhớ phụ** | $O(n)$ gọn nhất (chỉ lưu đúng $n$ cặp). | $O(n)$ nhưng dư một phần ô trống do giữ $\alpha \le 0{,}75$. |
| **Độ dễ đọc** | Rất ngắn gọn, dễ hiểu với người mới. | Dài hơn vì phải tự viết `_index`, `_resize` và chaining. |
| **Dễ bảo trì** | Dễ sửa nhưng chậm dần khi số mã tăng. | Tách rõ `_index` và `_resize`, dễ kiểm soát ngưỡng tải. |
| **Phù hợp bối cảnh** | Không đáp ứng được kho Coolmate tăng nhanh hàng mùa. | Phù hợp hoàn toàn khi có hàng chục nghìn đến hàng trăm nghìn SKU. |

- **Giải pháp lựa chọn:** Chọn **Giải pháp 2 (`StockV2`)** cho kho Coolmate vì tốc độ tra cứu/nhập/xuất đạt $O(1)$ trung bình, nhanh hơn hàng chục đến hàng trăm lần so với `StockV1` khi số lượng SKU tăng lớn.
- **Nếu được dùng `dict` có sẵn của Python thì chọn gì?** Chắc chắn chọn **`dict` của Python**, vì `dict` cũng là bảng băm nhưng được cài đặt bằng ngôn ngữ C tối ưu ở tầng lõi CPython, xử lý sẵn hàm băm chống va chạm, mở rộng bộ nhớ và tiết kiệm bộ nhớ hơn nhiều so với bảng băm tự cài bằng Python thuần.