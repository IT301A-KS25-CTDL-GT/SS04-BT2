# Phân tích và thiết kế: tiền điện bậc thang

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1.1 Xem mọi hộ | Lựa chọn menu phụ `1` (chuỗi) | Mỗi hộ một dòng: `<mã> \| <tên> \| <kWh> kWh \| <tiền>` | Hộ 0 kWh: `PE004 \| Đỗ Khánh Vy \| 0 kWh \| 0đ`. Menu phụ sai: `Lựa chọn không hợp lệ.` |
| 1.2 Chi tiết bậc | Lựa chọn `2` + mã khách hàng (chuỗi, không phân biệt hoa/thường, bỏ khoảng trắng hai đầu) | Mỗi bậc có dùng điện một dòng: `Bậc <i>: <kWh> kWh = <tiền>` | 0 kWh: `Tháng này không dùng điện.` Mã không có: `Lỗi: Không có khách hàng <MÃ>` |
| 2. Ghi chỉ số mới | Mã khách hàng (chuỗi) + chỉ số mới (chuỗi) | `Đã ghi <mã>: <kWh> kWh, <tiền>.` | Mã không có: `Lỗi: Không có khách hàng <MÃ>`. Không phải số nguyên không âm (`1o0`, `-5`, rỗng, `3.5`): `Lỗi: Chỉ số phải là số nguyên không âm`. Nhỏ hơn chỉ số cũ: `Lỗi: Chỉ số mới không được nhỏ hơn chỉ số cũ (<cũ>)`. Mọi lỗi: dữ liệu giữ nguyên, chương trình chạy tiếp |
| 3. Tổng tiền cả tổ | Không có | `Tổng tiền điện cả tổ: <tiền>` | Tổ rỗng: tổng 0đ |
| 4. Hộ dùng nhiều nhất | Không có | `Dùng nhiều nhất: <mã> - <tên> (<kWh> kWh)` | Bằng nhau: lấy hộ đứng trước. Tổ rỗng: `Chưa có hộ nào.` |
| 5. Thoát | Lựa chọn `5` | `Đã chốt sổ ghi điện. Tạm biệt!` rồi dừng vòng lặp | Không có |
| Menu chính sai | Bất kỳ chuỗi nào khác `1`–`5` | Không có | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` rồi hiện lại menu |

Các bẫy dữ liệu của hàm `bill`/`breakdown`:

| kWh | Kết quả | Giải thích |
|---|---|---|
| 0 | 0đ, `breakdown` rỗng | Không có bậc nào |
| 50 | 94.650đ, chỉ bậc 1 | 50 kWh nằm gọn trong bậc 1 |
| 51 | 96.606đ | 50 × 1.893 + 1 × 1.956 |
| 400 | 1.025.250đ | Vừa đủ hết bậc 5, chưa chạm bậc 6 |
| 401 | 1.028.552đ | 1 kWh tính bậc 6 (3.302đ) |
| 100.000 | 1.025.250 + 99.600 × 3.302 | Bậc cuối không giới hạn |

## 2. Luồng chương trình

Mã giả của `main()`:

```text
customers = bản sao dữ liệu mẫu
lặp mãi:
    in menu chính, đọc lựa chọn (bỏ khoảng trắng hai đầu)
    nếu "1": mở menu phụ
        "1" -> in mọi hộ
        "2" -> đọc mã; không thấy -> báo lỗi; 0 kWh -> "Tháng này không dùng điện."; còn lại in từng bậc
        khác -> "Lựa chọn không hợp lệ."
    nếu "2": đọc mã, đọc chỉ số; thử update_reading
        thành công -> in "Đã ghi ..."
        gặp ValueError -> in "Lỗi: <thông báo>"   (không dừng chương trình)
    nếu "3": in tổng tiền total_bill
    nếu "4": in hộ top_user (hoặc "Chưa có hộ nào.")
    nếu "5": in lời chào, thoát vòng lặp
    ngược lại: in thông báo lựa chọn sai, quay lại đầu vòng lặp
```

Thiết kế: hàm nghiệp vụ (`tien_dien.py`) không gọi `input()`/`print()`, chỉ nhận dữ liệu và trả về kết quả hoặc ném `ValueError`. Toàn bộ nhập/xuất nằm ở `main.py`, nên dễ kiểm tra tự động.

## 3. Bốn hàm đệ quy

| Hàm | Trường hợp cơ sở | Bước đệ quy | Vì sao dừng |
|---|---|---|---|
| bill | `kwh <= 0` (hoặc hết bậc): trả 0. Bậc cuối (`None`) hoặc `kwh <= số kWh của bậc`: trả `kwh * giá` | `size * giá + bill(kwh - size, tiers[1:])` | Mỗi lần gọi bỏ đi 1 bậc nên bảng giá ngắn dần; chắc chắn gặp bậc cuối hoặc kWh còn lại nằm gọn trong 1 bậc |
| breakdown | `kwh <= 0` hoặc hết bậc: trả `[]` | `[(bậc, kWh dùng ở bậc, tiền)] + breakdown(kwh - kWh dùng, tiers[1:], bậc + 1)` | Cũng bỏ 1 bậc mỗi lần; hoặc kWh còn lại về 0 |
| total_bill | `customers` rỗng: trả 0 | `bill(usage(hộ đầu)) + total_bill(customers[1:], tiers)` | Mỗi lần gọi bớt 1 hộ nên danh sách ngắn dần về rỗng |
| top_user | `customers` rỗng: trả `None` | Tìm hộ nhiều nhất của phần còn lại, rồi so với hộ đầu bằng `>=` (bằng nhau thì hộ đầu thắng) | Mỗi lần gọi bớt 1 hộ nên danh sách ngắn dần về rỗng |

Chạy tay `bill(230, TIERS)` (đi xuống từng tầng gọi):

| Tầng | kWh còn lại | Bậc | kWh tính ở bậc | Tiền bậc |
|---|---|---|---|---|
| 1 | 230 | 1 (50, 1.893) | 50 (vì 230 > 50) | 50 × 1.893 = 94.650 |
| 2 | 180 | 2 (50, 1.956) | 50 (vì 180 > 50) | 50 × 1.956 = 97.800 |
| 3 | 130 | 3 (100, 2.271) | 100 (vì 130 > 100) | 100 × 2.271 = 227.100 |
| 4 | 30 | 4 (100, 2.860) | 30 (vì 30 <= 100, trường hợp cơ sở) | 30 × 2.860 = 85.800 |

Đi ngược lên (cộng dồn): tầng 4 trả 85.800; tầng 3 trả 227.100 + 85.800 = 312.900; tầng 2 trả 97.800 + 312.900 = 410.700; tầng 1 trả 94.650 + 410.700 = **505.350đ**.

## 4. Độ sâu đệ quy

- **`bill`**: phụ thuộc vào **số bậc**, không phụ thuộc số kWh. Mỗi tầng gọi xử lý trọn một bậc nên tối đa 6 tầng (bảng có 6 bậc). Dù 230 hay 100.000 kWh, độ sâu vẫn tối đa 6. Điều này an toàn vì khác với cách trừ từng 1 kWh (khi đó độ sâu bằng số kWh).
- **`breakdown`**: giống `bill`, tối đa 6 tầng.
- **`total_bill`**: phụ thuộc vào **số hộ**, mỗi hộ một tầng. Tổ 4 hộ thì sâu 4–5 tầng; tổ 400 hộ thì khoảng 400 tầng.
- **`top_user`**: cũng bằng số hộ (mỗi hộ một tầng).
- **Tổ 2.000 hộ**: Python mặc định giới hạn độ sâu đệ quy khoảng 1.000 tầng, nên `total_bill` và `top_user` sẽ gặp `RecursionError`. Hướng khắc phục: (1) tăng giới hạn bằng `sys.setrecursionlimit(...)` (nhanh nhưng có rủi ro tràn bộ nhớ ngăn xếp nếu danh sách quá lớn); (2) chia đôi danh sách, đệ quy trên nửa trái và nửa phải rồi gộp kết quả, độ sâu chỉ khoảng log2(2000) ≈ 11 tầng; (3) dùng vòng lặp (bị cấm trong đề này, nhưng là cách thực tế nhất với dữ liệu lớn).
