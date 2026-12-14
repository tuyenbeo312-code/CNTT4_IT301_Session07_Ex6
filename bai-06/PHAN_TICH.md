# Phân tích và thiết kế: giá cổ phiếu SSI

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **Chọn menu** | Lựa chọn `choice` (`str`, kỳ vọng `"1"`–`"5"`) | Chuyển vào chức năng tương ứng | Nhập ngoài `1`–`5` (ví dụ `x`, `0`, `6`, rỗng): `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` và hiện lại menu |
| **1. Thêm giá phiên mới** | Chuỗi giá đóng cửa (`str`, chuyển sang `int` trong khoảng `1.000`–`10.000.000`) | `Đã thêm phiên <n>.` (với `n` là tổng số phiên sau khi thêm) | Giá `< 1.000`, `> 10.000.000`, số thực (`1.5`), chữ (`abc`), âm (`-5000`), rỗng: `Lỗi: Giá phải là số nguyên từ 1.000 đến 10.000.000` |
| **2. Xem k phiên gần nhất** | Chuỗi số phiên `k` (`str`, chuyển sang `int > 0`) | Dòng 1: các giá gần nhất định dạng `102.800đ, ...`<br>Dòng 2: `Trung bình <m> phiên: <giá>` (làm tròn xuống, `m = min(k, len(prices))`) | `k <= 0`, không phải số nguyên (`0`, `-3`, `abc`, rỗng): `Lỗi: Số phiên phải là số nguyên dương`<br>`k > len(prices)`: lấy tất cả các phiên hiện có<br>Danh sách rỗng: hàm trả `([], None)` |
| **3. Thời điểm mua bán tốt nhất** | Không nhập thêm (dùng danh sách `prices` hiện tại) | `Mua phiên <a>, bán phiên <b>: lãi <tiền> mỗi cổ phiếu.` (cùng lãi chọn phiên bán sớm nhất, rồi phiên mua sớm nhất) | Rỗng, chỉ có 1 phiên, hoặc giá giảm dần / không có lãi: `Không có cách mua bán nào có lãi.`<br>Dữ liệu lớn 500.000 phiên: vẫn chạy trong `< 1` giây nhờ thuật toán `O(n)` |
| **4. Đo hiệu năng** | Không nhập thêm (dùng `SIZES = (50000, 100000, 200000)`) | Bảng `n \| best_trade (ms) \| getsizeof list giá (byte)` kèm hệ số tăng `(x...)` so với mốc trước | Không có bẫy nhập liệu; hàm `best_trade` phải đạt `O(n)` để hoàn thành nhanh |
| **5. Thoát** | Lựa chọn `"5"` | `Lưu ý: số liệu chỉ để học, không phải khuyến nghị đầu tư. Tạm biệt!` và kết thúc chương trình | Không có |

## 2. Luồng chương trình

```text
1. Khởi tạo danh sách giá mẫu: prices = make_prices()
2. Lặp vô hạn (while True):
   a. Gọi show_menu() để in menu 5 chức năng.
   b. Đọc lựa chọn choice = input("Chọn chức năng (1-5): ").strip()
   c. Nếu choice == "1":
      - Đọc text = input("Giá đóng cửa (đồng): ")
      - Thử gọi n = add_price(prices, text)
        + Thành công -> in "Đã thêm phiên <n>."
        + Bắt ValueError as e -> in "Lỗi: <e>"
   d. Nếu choice == "2":
      - Đọc text = input("Số phiên: ").strip()
      - Kiểm tra text là số nguyên dương -> chuyển sang k (sai thì in "Lỗi: Số phiên phải là số nguyên dương" và quay lại menu)
      - Gọi recent, avg = recent_average(prices, k)
      - Nếu recent rỗng -> thông báo chưa có dữ liệu; ngược lại in danh sách giá (dùng money()) và "Trung bình <len(recent)> phiên: <money(avg)>"
   e. Nếu choice == "3":
      - Gọi res = best_trade(prices)
      - Nếu res là None -> in "Không có cách mua bán nào có lãi."
      - Ngược lại giải nén (buy, sell, profit) -> in "Mua phiên <buy>, bán phiên <sell>: lãi <money(profit)> mỗi cổ phiếu."
   f. Nếu choice == "4":
      - Gọi rows = benchmark(SIZES)
      - In tiêu đề bảng và từng dòng (n, thời gian ms kèm hệ số tăng so với dòng trước, bộ nhớ byte)
   g. Nếu choice == "5":
      - In "Lưu ý: số liệu chỉ để học, không phải khuyến nghị đầu tư. Tạm biệt!"
      - Thoát vòng lặp (break)
   h. Trường hợp khác:
      - In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
```

## 3. Thử mọi cặp và một lượt duyệt

| Cách | Số phép so sánh | Big-O | Ước tính 500.000 phiên |
|---|---|---|---|
| Thử mọi cặp | $\frac{n(n-1)}{2}$ cặp (khoảng $\frac{n(n-1)}{2}$ phép so sánh lãi) | $O(n^2)$ thời gian, $O(1)$ bộ nhớ phụ | $\approx 1{,}25 \times 10^{11}$ phép toán $\rightarrow$ mất khoảng **3,5 giờ** trong Python (quá giới hạn 1 giây) |
| Một lượt | $2(n-1)$ phép so sánh (`profit > best_profit` và `price < min_price`) | $O(n)$ thời gian, $O(1)$ bộ nhớ phụ | $\approx 10^6$ phép so sánh $\rightarrow$ mất khoảng **12–15 ms** (~0,012 giây, đạt chuẩn `< 1` giây) |

Chạy tay trên 10 phiên mẫu `[97500, 98200, 96800, 95400, 99100, 101300, 100200, 102800, 101900, 103500]`:

| Phiên | Giá | Phiên thấp nhất đến đây | Lãi tốt nhất |
|---|---|---|---|
| 1 | 97.500đ | Phiên 1 (97.500đ) | Chưa có (0đ) |
| 2 | 98.200đ | Phiên 1 (97.500đ) | 700đ (Mua phiên 1, bán phiên 2) |
| 3 | 96.800đ | Phiên 3 (96.800đ) | 700đ (Mua phiên 1, bán phiên 2) |
| 4 | 95.400đ | Phiên 4 (95.400đ) | 700đ (Mua phiên 1, bán phiên 2) |
| 5 | 99.100đ | Phiên 4 (95.400đ) | 3.700đ (Mua phiên 4, bán phiên 5) |
| 6 | 101.300đ | Phiên 4 (95.400đ) | 5.900đ (Mua phiên 4, bán phiên 6) |
| 7 | 100.200đ | Phiên 4 (95.400đ) | 5.900đ (Mua phiên 4, bán phiên 6) |
| 8 | 102.800đ | Phiên 4 (95.400đ) | 7.400đ (Mua phiên 4, bán phiên 8) |
| 9 | 101.900đ | Phiên 4 (95.400đ) | 7.400đ (Mua phiên 4, bán phiên 8) |
| 10 | 103.500đ | Phiên 4 (95.400đ) | **8.100đ (Mua phiên 4, bán phiên 10)** |

## 4. Số đo trên máy của bạn

Phiên bản Python, máy đo: **Python 3.15.2**, **Windows 11 (64-bit, Intel64)**.

| n | best_trade (ms) | getsizeof (byte) |
|---|---|---|
| 50.000 | 1.22 | 444.376 |
| 100.000 | 2.51 (x2.1) | 800.984 (x1.8) |
| 200.000 | 4.95 (x2.0) | 1.624.056 (x2.0) |

**Nhận xét:**
- **Thời gian chạy:** Khi `n` tăng gấp đôi, thời gian chạy `best_trade` tăng xấp xỉ **2,0 lần** (`x2.1` và `x2.0`), chứng minh thuật toán một lượt duyệt có độ phức tạp tuyến tính $O(n)$.
- **Bộ nhớ (`sys.getsizeof`):** Khi `n` tăng gấp đôi, kích thước đối tượng `list` tăng khoảng **1,8–2,0 lần** (không tròn đúng 2,0 lần do cơ chế cấp phát dư *over-allocation* của `list` trong CPython).
- **`getsizeof` có tính bộ nhớ của các số bên trong không?** **Không.** `sys.getsizeof(prices)` chỉ đo kích thước cấu trúc `list` (phần header + mảng các con trỏ 8 byte trên hệ 64-bit trỏ tới các phần tử), không cộng thêm bộ nhớ của từng đối tượng số nguyên `int` bên trong (mỗi số `int` trong Python chiếm thêm khoảng 28 byte).
