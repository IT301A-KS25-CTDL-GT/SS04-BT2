"""Chương trình menu dòng lệnh tiền điện tổ dân phố. Chạy: python main.py"""
from tien_dien import (TIERS, make_customers, money, usage, bill, breakdown, total_bill,
                       top_user, update_reading, find_customer)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== EVN HÀ NỘI - TIỀN ĐIỆN TỔ DÂN PHỐ 12 =====")
    print("1. Xem tiền điện")
    print("2. Ghi chỉ số mới")
    print("3. Tổng tiền cả tổ")
    print("4. Hộ dùng nhiều điện nhất")
    print("5. Thoát")


def show_all(customers):
    """In mọi hộ: <mã> | <tên> | <kWh> kWh | <tiền>."""
    for customer in customers:
        kwh = usage(customer)
        print(f"{customer[0]} | {customer[1]} | {kwh} kWh | {money(bill(kwh, TIERS))}")


def show_detail(customers):
    """Hỏi mã khách hàng rồi in chi tiết từng bậc của hộ đó."""
    code = input("Mã khách hàng: ")
    customer = find_customer(customers, code)
    if customer is None:
        print(f"Lỗi: Không có khách hàng {code.strip().upper()}")
        return
    rows = breakdown(usage(customer), TIERS)
    if not rows:  # danh sách rỗng nghĩa là 0 kWh
        print("Tháng này không dùng điện.")
        return
    for level, kwh, amount in rows:
        print(f"Bậc {level}: {kwh} kWh = {money(amount)}")


def view_menu(customers):
    """Chức năng 1, menu phụ: 1 mọi hộ "<mã> | <tên> | <kWh> kWh | <tiền>"; 2 chi tiết từng bậc của một hộ."""
    print("1. Tất cả các hộ  2. Chi tiết bậc của một hộ")
    choice = input("Chọn cách xem: ").strip()
    match choice:
        case "1":
            show_all(customers)
        case "2":
            show_detail(customers)
        case _:
            print("Lựa chọn không hợp lệ.")


def record_reading(customers):
    """Chức năng 2: nhập mã và chỉ số mới, báo kết quả hoặc lỗi (không dừng chương trình)."""
    code = input("Mã khách hàng: ")
    reading_text = input("Chỉ số mới: ")
    try:
        customer = update_reading(customers, code, reading_text)
    except ValueError as error:
        print(f"Lỗi: {error}")
        return
    kwh = usage(customer)
    print(f"Đã ghi {customer[0]}: {kwh} kWh, {money(bill(kwh, TIERS))}.")


def show_total(customers):
    """Chức năng 3: tổng tiền cả tổ."""
    print(f"Tổng tiền điện cả tổ: {money(total_bill(customers, TIERS))}")


def show_top(customers):
    """Chức năng 4: hộ dùng nhiều điện nhất."""
    customer = top_user(customers)
    if customer is None:
        print("Chưa có hộ nào.")
        return
    print(f"Dùng nhiều nhất: {customer[0]} - {customer[1]} ({usage(customer)} kWh)")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lựa chọn sai in thông báo và hỏi lại."""
    customers = make_customers()
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()
        match choice:
            case "1":
                view_menu(customers)
            case "2":
                record_reading(customers)
            case "3":
                show_total(customers)
            case "4":
                show_top(customers)
            case "5":
                print("Đã chốt sổ ghi điện. Tạm biệt!")
                break
            case _:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
