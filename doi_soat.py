"""Nghiệp vụ đối soát giao dịch cuối ngày giữa hệ thống cổng thanh toán VNPAY và sao kê ngân hàng.

Mỗi giao dịch là một list: [mã giao dịch, số tiền (đồng)]. Trong mỗi sổ, mã không trùng nhau;
thứ tự trong sổ là thứ tự ghi nhận, không xếp theo mã.
"""
import re
import timeit

SAMPLE_SYSTEM = [["VP1001", 150000], ["VP1002", 2300000], ["VP1003", 89000], ["VP1005", 560000], ["VP1006", 1200000]]
SAMPLE_BANK = [["VP1006", 1200000], ["VP1001", 150000], ["VP1003", 98000], ["VP1004", 45000], ["VP1002", 2300000]]

_CODE_PATTERN = re.compile(r"^VP[0-9]{4,}$")


def make_books():
    """Có sẵn. Trả về (bản sao sổ hệ thống, bản sao sao kê ngân hàng)."""
    return [tx[:] for tx in SAMPLE_SYSTEM], [tx[:] for tx in SAMPLE_BANK]


def make_big_books(n):
    """Có sẵn. Hai sổ giả lập khoảng n giao dịch, có vài giao dịch thiếu và lệch tiền, thứ tự xáo trộn."""
    system = [[f"VP{(k * 7919) % (n + 17):07d}", 10000 + k] for k in range(n)]
    bank = [[code, amount + (1 if k % 97 == 0 else 0)] for k, (code, amount) in enumerate(system) if k % 50]
    bank.reverse()
    return system, bank


def money(amount):
    """Có sẵn. 2300000 -> "2.300.000đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def add_tx(book, code_text, amount_text):
    """Thêm giao dịch vào cuối sổ, trả về giao dịch. Lỗi (sổ giữ nguyên):
    "Mã giao dịch phải gồm VP và 4 chữ số trở lên", "Mã <MÃ> đã có trong sổ", "Số tiền phải là số nguyên dương"."""
    code = str(code_text).strip().upper()
    if not _CODE_PATTERN.fullmatch(code):
        raise ValueError("Mã giao dịch phải gồm VP và 4 chữ số trở lên")

    if any(tx[0] == code for tx in book):
        raise ValueError(f"Mã {code} đã có trong sổ")

    raw_amount = str(amount_text).strip()
    if not (raw_amount.isascii() and raw_amount.isdigit()):
        raise ValueError("Số tiền phải là số nguyên dương")

    amount = int(raw_amount)
    if amount <= 0:
        raise ValueError("Số tiền phải là số nguyên dương")

    tx = [code, amount]
    book.append(tx)
    return tx


def summary(book):
    """(số giao dịch, tổng tiền)."""
    total_amount = sum(tx[1] for tx in book)
    return (len(book), total_amount)


def reconcile_v1(system, bank):
    """Giải pháp 1. Trả về bộ (mã chỉ có ở hệ thống, mã chỉ có ở ngân hàng, list bộ (mã, tiền hệ thống, tiền ngân hàng)
    của các giao dịch lệch tiền); ba list đều xếp tăng dần theo mã; không làm đổi system, bank."""
    only_system = []
    only_bank = []
    mismatched = []

    # Duyệt từng giao dịch của hệ thống và tìm tuyến tính trong sao kê ngân hàng
    for sys_code, sys_amount in system:
        found = False
        for bank_code, bank_amount in bank:
            if bank_code == sys_code:
                found = True
                if bank_amount != sys_amount:
                    mismatched.append((sys_code, sys_amount, bank_amount))
                break
        if not found:
            only_system.append(sys_code)

    # Tìm các giao dịch chỉ có ở sao kê ngân hàng
    for bank_code, _ in bank:
        if not any(sys_code == bank_code for sys_code, _ in system):
            only_bank.append(bank_code)

    only_system.sort()
    only_bank.sort()
    mismatched.sort(key=lambda item: item[0])
    return (only_system, only_bank, mismatched)


def reconcile_v2(system, bank):
    """Giải pháp 2: cùng đầu ra với reconcile_v1, cách làm khác và nhanh hơn rõ rệt khi sổ lớn."""
    # Lập bảng băm (dict) ánh xạ mã giao dịch -> số tiền để tra cứu O(1) trung bình
    sys_map = {code: amount for code, amount in system}
    bank_map = {code: amount for code, amount in bank}

    only_system = []
    only_bank = []
    mismatched = []

    for code, sys_amount in sys_map.items():
        if code not in bank_map:
            only_system.append(code)
        elif bank_map[code] != sys_amount:
            mismatched.append((code, sys_amount, bank_map[code]))

    for code in bank_map:
        if code not in sys_map:
            only_bank.append(code)

    only_system.sort()
    only_bank.sort()
    mismatched.sort(key=lambda item: item[0])
    return (only_system, only_bank, mismatched)


def benchmark(sizes, number=1):
    """Với từng n trong sizes, trên make_big_books(n): đo bằng timeit thời gian một lần reconcile_v1 và reconcile_v2 (ms).
    Trả về list bộ (n, ms giải pháp 1, ms giải pháp 2)."""
    results = []
    for n in sizes:
        system, bank = make_big_books(n)
        ms_v1 = (timeit.timeit(lambda: reconcile_v1(system, bank), number=number) / number) * 1000
        ms_v2 = (timeit.timeit(lambda: reconcile_v2(system, bank), number=number) / number) * 1000
        results.append((n, ms_v1, ms_v2))
    return results
