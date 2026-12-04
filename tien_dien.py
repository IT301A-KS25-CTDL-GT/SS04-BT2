"""Nghiệp vụ tính tiền điện bậc thang cho một tổ dân phố, Điện lực EVN Hà Nội.

Mỗi hộ là một list: [mã khách hàng, tên chủ hộ, chỉ số cũ, chỉ số mới] (kWh). Điện tiêu thụ = chỉ số mới - chỉ số cũ.
Bảng giá bậc thang (minh họa, chưa gồm VAT) là list các bộ (số kWh của bậc, đơn giá đồng/kWh); bậc cuối có số kWh None (không giới hạn).
Các hàm tính toán viết bằng ĐỆ QUY, không dùng vòng lặp.
"""

TIERS = [(50, 1893), (50, 1956), (100, 2271), (100, 2860), (100, 3197), (None, 3302)]
SAMPLE_CUSTOMERS = [
    ["PE001", "Nguyễn Văn Hòa", 1200, 1430],
    ["PE002", "Trần Thị Lan", 880, 920],
    ["PE003", "Lê Minh Tâm", 5040, 5440],
    ["PE004", "Đỗ Khánh Vy", 300, 300],
]


def make_customers():
    """Có sẵn. Trả về bản sao danh sách hộ mẫu."""
    return [c[:] for c in SAMPLE_CUSTOMERS]


def money(amount):
    """Có sẵn. 505350 -> "505.350đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def usage(customer):
    """Có sẵn. Số kWh tiêu thụ của một hộ."""
    return customer[3] - customer[2]


def find_customer(customers, code):
    """Tìm hộ theo mã (bỏ khoảng trắng hai đầu, không phân biệt hoa thường). Không thấy trả về None."""
    code = code.strip().upper()
    for customer in customers:  # hàm này không thuộc nhóm 4 hàm đệ quy nên được dùng vòng lặp
        if customer[0] == code:
            return customer
    return None


def bill(kwh, tiers):
    """Tiền điện (đồng) của kwh kWh theo bảng tiers. Đệ quy trên các bậc, không vòng lặp."""
    # Trường hợp cơ sở 1: không còn điện để tính
    if kwh <= 0 or not tiers:
        return 0
    tier_size, price = tiers[0]
    # Trường hợp cơ sở 2: bậc cuối (không giới hạn) hoặc số kWh nằm gọn trong bậc này
    if tier_size is None or kwh <= tier_size:
        return kwh * price
    # Bước đệ quy: đủ tier_size kWh ở bậc này + tính phần còn lại với các bậc sau
    return tier_size * price + bill(kwh - tier_size, tiers[1:])


def breakdown(kwh, tiers, level=1):
    """List bộ (bậc, số kWh, tiền) cho các bậc có dùng điện, bậc 1 trước. Đệ quy, không vòng lặp."""
    # Trường hợp cơ sở: hết điện hoặc hết bậc
    if kwh <= 0 or not tiers:
        return []
    tier_size, price = tiers[0]
    # Số kWh thực sự tính ở bậc này
    if tier_size is None or kwh <= tier_size:
        used_kwh = kwh
    else:
        used_kwh = tier_size
    # Bước đệ quy: dòng của bậc này + các dòng của những bậc sau
    return [(level, used_kwh, used_kwh * price)] + breakdown(kwh - used_kwh, tiers[1:], level + 1)


def total_bill(customers, tiers):
    """Tổng tiền điện của mọi hộ. Đệ quy trên list hộ, không vòng lặp."""
    # Trường hợp cơ sở: không còn hộ nào
    if not customers:
        return 0
    # Bước đệ quy: tiền hộ đầu + tổng tiền các hộ còn lại
    return bill(usage(customers[0]), tiers) + total_bill(customers[1:], tiers)


def top_user(customers):
    """Hộ dùng nhiều kWh nhất; bằng nhau lấy hộ đứng trước; rỗng trả None. Đệ quy, không vòng lặp, không max()."""
    # Trường hợp cơ sở: danh sách rỗng
    if not customers:
        return None
    first = customers[0]
    best_of_rest = top_user(customers[1:])  # hộ nhiều nhất trong phần còn lại
    # Dùng >= để khi bằng nhau thì hộ đứng trước (first) thắng
    if best_of_rest is None or usage(first) >= usage(best_of_rest):
        return first
    return best_of_rest


def update_reading(customers, code, reading_text):
    """Ghi chỉ số mới cho hộ có mã code, trả về hộ đó. Lỗi (dữ liệu giữ nguyên): "Không có khách hàng <MÃ>",
    "Chỉ số phải là số nguyên không âm", "Chỉ số mới không được nhỏ hơn chỉ số cũ (<cũ>)"."""
    customer = find_customer(customers, code)
    if customer is None:
        raise ValueError(f"Không có khách hàng {code.strip().upper()}")
    text = reading_text.strip()
    # isascii() loại các chữ số lạ; isdigit() loại rỗng, dấu âm, dấu chấm, chữ cái
    if not (text.isascii() and text.isdigit()):
        raise ValueError("Chỉ số phải là số nguyên không âm")
    new_reading = int(text)
    if new_reading < customer[2]:
        raise ValueError(f"Chỉ số mới không được nhỏ hơn chỉ số cũ ({customer[2]})")
    customer[3] = new_reading  # chỉ ghi khi mọi kiểm tra đã qua
    return customer
