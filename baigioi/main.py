"""Chương trình menu dòng lệnh hàng chờ cáp treo Vinpearl. Chạy: python main.py"""
from cap_treo import QueueV1, QueueV2, make_station, join, board, switch, benchmark

SIZES = (20000, 40000, 80000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VINPEARL - CÁP TREO =====")
    print("1. Xem hàng chờ")
    print("2. Khách xếp hàng")
    print("3. Cabin rời ga")
    print("4. Chọn giải pháp hàng chờ")
    print("5. Đo so sánh hai giải pháp")
    print("6. Thoát")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-6; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    station = make_station(QueueV2)
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-6): ").strip()
        if choice == "1":
            items = station.queue.items()
            if items:
                print(", ".join(items))
            print(
                f"Đang chờ {station.queue.size()}/{station.queue.capacity} khách"
                + (" (đầy)" if station.queue.is_full() else "")
            )
        elif choice == "2":
            n_text = input("Số khách: ").strip()
            try:
                tickets = join(station, n_text)
                print(f"Đã cấp vé {tickets[0]} đến {tickets[-1]}.")
            except ValueError as error:
                print(f"Lỗi: {error}")
        elif choice == "3":
            try:
                tickets = board(station)
                print("Cabin chở: " + ", ".join(tickets))
            except ValueError as error:
                print(f"Lỗi: {error}")
        elif choice == "4":
            print("1. Giải pháp 1  2. Giải pháp 2")
            solution = input("Chọn giải pháp: ").strip()
            if solution == "1":
                switch(station, QueueV1)
                print(f"Đang dùng giải pháp 1, giữ {station.queue.size()} khách.")
            elif solution == "2":
                switch(station, QueueV2)
                print(f"Đang dùng giải pháp 2, giữ {station.queue.size()} khách.")
            else:
                print("Lựa chọn không hợp lệ.")
        elif choice == "5":
            print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
            for n, ms_v1, ms_v2 in benchmark(SIZES):
                print(f"{n} | {ms_v1:.1f} | {ms_v2:.1f}")
        elif choice == "6":
            print("Cáp treo dừng hoạt động. Tạm biệt!")
            return
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")


if __name__ == "__main__":
    main()
