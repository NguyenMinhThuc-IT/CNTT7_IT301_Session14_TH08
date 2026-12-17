"""Chương trình menu dòng lệnh tồn kho Coolmate. Chạy: python main.py"""
from ton_kho import StockV1, StockV2, make_store, parse, switch, benchmark

SIZES = (2000, 4000, 8000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== COOLMATE - TỒN KHO =====")
    print("1. Tra tồn theo mã")
    print("2. Nhập kho")
    print("3. Xuất kho")
    print("4. Chọn giải pháp sổ tồn")
    print("5. Đo so sánh hai giải pháp")
    print("6. Thoát")


def main():
    """Vòng lặp menu dùng match...case: đọc lựa chọn 1-6; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    store = make_store(StockV1)

    while True:
        show_menu()
        choice = input("Chọn chức năng (1-6): ").strip()

        match choice:
            case "1":
                sku = input("Mã SKU: ").strip().upper()
                try:
                    qty = store.stock.qty(sku)
                    print(f"{sku}: tồn {qty}")
                except ValueError as error:
                    print(f"Lỗi: {error}")

            case "2":
                line = input("Hàng nhập: ")
                try:
                    sku, qty = parse(line)
                    new_qty = store.stock.add(sku, qty)
                    print(f"Đã nhập {qty} {sku}. Tồn: {new_qty}")
                except ValueError as error:
                    print(f"Lỗi: {error}")

            case "3":
                line = input("Hàng xuất: ")
                try:
                    sku, qty = parse(line)
                    rem_qty = store.stock.take(sku, qty)
                    print(f"Đã xuất {qty} {sku}. Tồn: {rem_qty}")
                except ValueError as error:
                    print(f"Lỗi: {error}")

            case "4":
                sub = input("Chọn giải pháp (1: list, 2: bảng băm): ").strip()
                match sub:
                    case "1":
                        switch(store, StockV1)
                        print(f"Đang dùng giải pháp 1, giữ {store.stock.size()} mã.")
                    case "2":
                        switch(store, StockV2)
                        print(f"Đang dùng giải pháp 2, giữ {store.stock.size()} mã.")
                    case _:
                        print("Lựa chọn không hợp lệ.")

            case "5":
                rows = benchmark(SIZES)
                print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
                for n, ms1, ms2 in rows:
                    print(f"{n} | {ms1:.1f} | {ms2:.1f}")

            case "6":
                print(f"Sổ tồn có {store.stock.size()} mã. Tạm biệt!")
                break

            case _:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")


if __name__ == "__main__":
    main()