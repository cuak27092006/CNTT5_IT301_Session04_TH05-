"""Chương trình CLI lịch sử giao dịch ví ZaloPay."""

from __future__ import annotations

from vi_dien_tu import (
    RECURSION_SAFE,
    add_tx,
    balance,
    benchmark,
    largest_spend,
    make_big_txs,
    make_txs,
    recursion_fails,
)


def format_vnd(amount: int) -> str:
    """Định dạng số nguyên thành chuỗi tiền tệ kiểu 411.000đ."""
    return f"{amount:,}".replace(",", ".") + "đ"


def parse_positive_int(raw: str) -> int | None:
    """Chuyển chuỗi nhập thành số nguyên dương; trả về None nếu không hợp lệ."""
    cleaned = raw.strip()
    if not cleaned.isdigit():
        return None
    value = int(cleaned)
    return value if value > 0 else None


def print_menu() -> None:
    """In menu chính của chương trình."""
    print("===== ZALOPAY - LỊCH SỬ VÍ =====")
    print("1. Xem số dư và khoản chi lớn nhất")
    print("2. Nạp hoặc chi")
    print("3. Nạp lịch sử dài (giả lập)")
    print("4. Đo đệ quy và vòng lặp")
    print("5. Thoát")


def handle_view_summary(txs: list) -> None:
    """Chức năng 1: Xem số dư và khoản chi lớn nhất (khi <= RECURSION_SAFE)."""
    total_balance, method = balance(txs)
    count = len(txs)
    print(f"Số dư: {format_vnd(total_balance)} (tính bằng {method}, {count} giao dịch)")

    if count <= RECURSION_SAFE:
        top_spend = largest_spend(txs)
        if top_spend is None:
            print("Chưa có khoản chi nào.")
        else:
            print(f"Khoản chi lớn nhất: {top_spend[0]} {format_vnd(int(top_spend[2]))}")


def handle_add_transaction(txs: list) -> None:
    """Chức năng 2: Nhập loại giao dịch và số tiền để nạp hoặc chi."""
    tx_type = input("Loại (NAP/CHI): ").strip()
    raw_amount = input("Số tiền (đồng): ").strip()
    amount = parse_positive_int(raw_amount)
    if amount is None:
        print("Lỗi: Số tiền phải là số nguyên dương.")
        return
    _, message = add_tx(txs, tx_type, amount)
    print(message)


def handle_load_long_history(txs: list) -> None:
    """Chức năng 3: Nạp thêm 20.000 giao dịch giả lập."""
    txs.extend(make_big_txs(20000))
    print(f"Đã nạp thêm 20.000 giao dịch giả lập (tổng {len(txs)} giao dịch).")


def handle_benchmark() -> None:
    """Chức năng 4: Đo hiệu năng đệ quy và vòng lặp."""
    rows = benchmark([200, 400, 800])
    print("n | đệ quy (ms) | vòng lặp (ms)")
    for n, rec_ms, loop_ms in rows:
        print(f"{n} | {rec_ms:.3f} | {loop_ms:.3f}")

    fails = recursion_fails(5000)
    status = "gặp RecursionError" if fails else "không gặp RecursionError"
    print(f"Đệ quy với 5000 giao dịch: {status}")


def main() -> None:
    """Vòng lặp điều khiển chính của ZaloPay Wallet History CLI."""
    txs = make_txs()
    while True:
        print_menu()
        choice = input("Chọn chức năng (1-5): ").strip()
        if choice == "1":
            handle_view_summary(txs)
        elif choice == "2":
            handle_add_transaction(txs)
        elif choice == "3":
            handle_load_long_history(txs)
        elif choice == "4":
            handle_benchmark()
        elif choice == "5":
            print("Cảm ơn quý khách. Hẹn gặp lại!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()