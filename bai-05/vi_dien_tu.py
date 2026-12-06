"""Module xử lý lịch sử giao dịch và tính số dư ví ZaloPay."""

from __future__ import annotations

import timeit
from typing import Any

RECURSION_SAFE: int = 500


def make_txs() -> list[list[Any]]:
    """Trả về 6 giao dịch mẫu có tổng số dư 411.000đ."""
    return [
        ["ZP001", "NAP", 500000],
        ["ZP002", "CHI", 80000],
        ["ZP003", "CHI", 120000],
        ["ZP004", "NAP", 200000],
        ["ZP005", "CHI", 39000],
        ["ZP006", "CHI", 50000],
    ]


def make_big_txs(n: int) -> list[list[Any]]:
    """Tạo danh sách n giao dịch giả lập với số dư luôn dương."""
    txs: list[list[Any]] = []
    running_balance = 0
    for idx in range(1, n + 1):
        code = f"ZP{idx:05d}"
        if idx % 3 != 0 or running_balance < 10000:
            amount = 20000
            txs.append([code, "NAP", amount])
            running_balance += amount
        else:
            amount = 10000
            txs.append([code, "CHI", amount])
            running_balance -= amount
    return txs


def net_rec(txs: list[list[Any]], i: int = 0) -> int:
    """Tính số dư ròng bằng đệ quy theo chỉ số (không cắt list, không vòng lặp)."""
    if i >= len(txs):
        return 0
    _, tx_type, amount = txs[i]
    delta = int(amount) if tx_type == "NAP" else -int(amount)
    return delta + net_rec(txs, i + 1)


def net_loop(txs: list[list[Any]]) -> int:
    """Tính số dư ròng bằng vòng lặp (không đệ quy)."""
    total = 0
    for _, tx_type, amount in txs:
        if tx_type == "NAP":
            total += int(amount)
        elif tx_type == "CHI":
            total -= int(amount)
    return total


def balance(txs: list[list[Any]]) -> tuple[int, str]:
    """Tự động chọn net_rec khi len(txs) <= RECURSION_SAFE, ngược lại dùng net_loop."""
    if len(txs) <= RECURSION_SAFE:
        return net_rec(txs, 0), "đệ quy"
    return net_loop(txs), "vòng lặp"


def _largest_spend_rec(
    txs: list[list[Any]],
    i: int,
    best: list[Any] | None,
) -> list[Any] | None:
    """Hàm đệ quy phụ theo chỉ số tìm khoản CHI lớn nhất (bằng nhau giữ khoản trước)."""
    if i >= len(txs):
        return best
    current_tx = txs[i]
    _, tx_type, amount = current_tx
    if tx_type == "CHI":
        if best is None or int(amount) > int(best[2]):
            best = current_tx
    return _largest_spend_rec(txs, i + 1, best)


def largest_spend(txs: list[list[Any]]) -> list[Any] | None:
    """Tìm giao dịch CHI lớn nhất bằng đệ quy theo chỉ số; None nếu không có khoản chi."""
    return _largest_spend_rec(txs, 0, None)


def _format_money(amount: int) -> str:
    """Định dạng số nguyên thành chuỗi kiểu 411.000đ."""
    return f"{amount:,}".replace(",", ".") + "đ"


def add_tx(txs: list[list[Any]], tx_type: str, amount: Any) -> tuple[bool, str]:
    """Thêm giao dịch NAP hoặc CHI hợp lệ vào danh sách txs.

    - Loại giao dịch hợp lệ: 'NAP' hoặc 'CHI' (không phân biệt hoa/thường).
    - Số tiền phải là số nguyên dương (> 0).
    - Giao dịch CHI không được vượt quá số dư hiện tại (bằng số dư thì hợp lệ).
    Trả về (thành_công, thông_báo).
    """
    normalized_type = str(tx_type).strip().upper()
    if normalized_type not in ("NAP", "CHI"):
        return False, "Lỗi: Loại giao dịch phải là NAP hoặc CHI."

    if isinstance(amount, bool) or not isinstance(amount, int) or amount <= 0:
        return False, "Lỗi: Số tiền phải là số nguyên dương."

    current_balance, _ = balance(txs)
    if normalized_type == "CHI" and amount > current_balance:
        return False, f"Lỗi: Số dư không đủ: còn {_format_money(current_balance)}"

    next_number = len(txs) + 1
    code = f"ZP{next_number:03d}"
    txs.append([code, normalized_type, amount])
    new_balance, _ = balance(txs)
    return True, f"Đã ghi {code}. Số dư: {_format_money(new_balance)}"


def recursion_fails(n: int = 5000) -> bool:
    sample = make_big_txs(n)
    try:
        net_rec(sample, 0)
        return False
    except RecursionError:
        return True


def benchmark(sizes: list[int] | None = None) -> list[tuple[int, float, float]]:
    if sizes is None:
        sizes = [200, 400, 800]

    measurements: list[tuple[int, float, float]] = []
    for n in sizes:
        sample = make_big_txs(n)
        rec_ms = (timeit.timeit(lambda: net_rec(sample, 0), number=100) / 100) * 1000
        loop_ms = (timeit.timeit(lambda: net_loop(sample), number=100) / 100) * 1000
        measurements.append((n, round(rec_ms, 3), round(loop_ms, 3)))
    return measurements