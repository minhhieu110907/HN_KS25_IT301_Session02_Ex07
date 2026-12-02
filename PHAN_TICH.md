# Phân tích và thiết kế: đối soát VNPAY

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1 (Xem tóm tắt)** | Không cần nhập thêm. | Hai dòng:<br>`Hệ thống: <số GD> giao dịch, tổng <tiền>`<br>`Ngân hàng: <số GD> giao dịch, tổng <tiền>` | Sổ rỗng: in `0 giao dịch, tổng 0đ`. |
| **2 (Thêm giao dịch)** | `sub_choice` (`str`: `"1"` hoặc `"2"`), `code_text` (`str`: `VP` + từ 4 chữ số), `amount_text` (`str` chuyển thành `int > 0`). | `Đã thêm <MÃ> <tiền>. Sổ có <số GD> giao dịch.` | - Menu phụ sai (`!= "1","2"`): `Lựa chọn không hợp lệ.`<br>- Mã sai định dạng: `Lỗi: Mã giao dịch phải gồm VP và 4 chữ số trở lên`<br>- Mã trùng trong sổ đã chọn: `Lỗi: Mã <MÃ> đã có trong sổ`<br>- Số tiền sai (`0`, âm, thập phân, chữ, rỗng): `Lỗi: Số tiền phải là số nguyên dương` |
| **3 (Đối soát)** | `sub_choice` (`str`: `"1"` giải pháp 1 hoặc `"2"` giải pháp 2). | Ba dòng (mã xếp tăng dần):<br>`Chỉ có ở hệ thống: ...`<br>`Chỉ có ở ngân hàng: ...`<br>`Lệch số tiền: <MÃ> hệ thống <tiền>, ngân hàng <tiền>` | - Menu phụ sai: `Lựa chọn không hợp lệ.`<br>- Nhóm không có sai lệch hoặc sổ rỗng: in `(không có)` ở nhóm tương ứng (nếu một sổ rỗng thì mọi mã của sổ kia vào nhóm "Chỉ có ở...").<br>- Hai sổ giữ nguyên thứ tự ban đầu. |
| **4 (Đo so sánh)** | Không cần nhập thêm. | Bảng 3 dòng ứng với $n = 1.000, 2.000, 4.000$ gồm: $n$, thời gian giải pháp 1 (ms), thời gian giải pháp 2 (ms) kèm hệ số tăng `(x...)`. | Không có bẫy nhập liệu. |
| **5 (Thoát) & Menu chính** | `choice` (`str`: `"1"`..`"5"`). | Chọn `"5"`: in `Đã lưu biên bản đối soát. Tạm biệt!` và kết thúc. | Nhập ngoài `"1"`..`"5"`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

1. Khởi tạo `system, bank = make_books()` (mỗi sổ là bản sao gồm 5 giao dịch mẫu).
2. Lặp vô hạn `while True`:
   - Gọi `show_menu()` in ra menu chính 5 chức năng.
   - Đọc `choice = input("Chọn chức năng (1-5): ").strip()`.
   - Nếu `choice == "1"`: gọi `summary(system)` và `summary(bank)`, in tổng số giao dịch và tổng tiền của hai sổ.
   - Nếu `choice == "2"`: gọi `add_menu(system, bank)` — hỏi sổ (`1`/`2`), nhập mã và số tiền, gọi `add_tx(...)`; nếu có `ValueError` thì bắt lỗi và in `Lỗi: <thông báo>`.
   - Nếu `choice == "3"`: gọi `reconcile_menu(system, bank)` — hỏi giải pháp (`1`/`2`), gọi `reconcile_v1` hoặc `reconcile_v2`, in ba dòng kết quả qua `print_result(...)`.
   - Nếu `choice == "4"`: gọi `benchmark_menu()` — chạy `benchmark((1000, 2000, 4000))` bằng `timeit` và in bảng thời gian kèm hệ số tăng.
   - Nếu `choice == "5"`: in `Đã lưu biên bản đối soát. Tạm biệt!` và `break` thoát vòng lặp.
   - Ngược lại: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`.

## 3. Hai giải pháp đối soát

### Giải pháp 1 (`reconcile_v1` — So khớp vét cạn hai vòng lặp lồng nhau)

- **Ý tưởng**: Giữ nguyên hai list gốc. Với mỗi giao dịch trong `system`, duyệt tuần tự toàn bộ `bank` để kiểm tra xem mã có tồn tại không và số tiền có khớp không. Sau đó duyệt từng giao dịch trong `bank`, kiểm tra tuần tự trong `system` để tìm những mã chỉ có ở ngân hàng. Cuối cùng sắp xếp 3 danh sách kết quả tăng dần theo mã.
- **Minh họa trên dữ liệu mẫu**:
  - `system`: `VP1001 (150k)`, `VP1002 (2300k)`, `VP1003 (89k)`, `VP1005 (560k)`, `VP1006 (1200k)`
  - `bank`: `VP1006 (1200k)`, `VP1001 (150k)`, `VP1003 (98k)`, `VP1004 (45k)`, `VP1002 (2300k)`
  - Lượt 1 (duyệt `system` tìm trong `bank`):
    - `VP1001` $\rightarrow$ gặp ở vị trí 1 của `bank`, khớp `150k`.
    - `VP1002` $\rightarrow$ gặp ở vị trí 4 của `bank`, khớp `2300k`.
    - `VP1003` $\rightarrow$ gặp ở vị trí 2 của `bank`, lệch `89k != 98k` $\rightarrow$ thêm `("VP1003", 89000, 98000)` vào `mismatched`.
    - `VP1005` $\rightarrow$ duyệt hết `bank` không thấy $\rightarrow$ thêm `"VP1005"` vào `only_system`.
    - `VP1006` $\rightarrow$ gặp ở vị trí 0 của `bank`, khớp `1200k`.
  - Lượt 2 (duyệt `bank` tìm trong `system`):
    - Chỉ `VP1004` duyệt hết `system` không thấy $\rightarrow$ thêm `"VP1004"` vào `only_bank`.
- **Mã giả**:

```text
HÀM reconcile_v1(system, bank):
    only_system = [], only_bank = [], mismatched = []
    VỚI MỖI (sys_code, sys_amt) TRONG system:
        found = False
        VỚI MỖI (bank_code, bank_amt) TRONG bank:
            NẾU bank_code == sys_code:
                found = True
                NẾU bank_amt != sys_amt:
                    thêm (sys_code, sys_amt, bank_amt) vào mismatched
                DỪNG vòng trong
        NẾU KHÔNG found:
            thêm sys_code vào only_system
    VỚI MỖI (bank_code, _) TRONG bank:
        NẾU bank_code KHÔNG có trong system (duyệt tuần tự):
            thêm bank_code vào only_bank
    Sắp xếp only_system, only_bank, mismatched tăng dần theo mã
    TRẢ VỀ (only_system, only_bank, mismatched)
```

### Giải pháp 2 (`reconcile_v2` — Dùng bảng băm `dict` tra cứu $O(1)$)

- **Ý tưởng**: Xây dựng hai từ điển (`dict`) `sys_map` và `bank_map` ánh xạ `mã giao dịch -> số tiền` cho từng sổ (mỗi sổ chỉ duyệt đúng 1 lượt). Nhờ cấu trúc bảng băm của `dict`, phép kiểm tra tồn tại `code in bank_map` và lấy số tiền `bank_map[code]` có chi phí trung bình $O(1)$, loại bỏ hoàn toàn vòng lặp lồng nhau. Không làm thay đổi hai list gốc.
- **Minh họa trên dữ liệu mẫu**:
  - Tạo `sys_map = {"VP1001": 150000, "VP1002": 2300000, "VP1003": 89000, "VP1005": 560000, "VP1006": 1200000}`
  - Tạo `bank_map = {"VP1006": 1200000, "VP1001": 150000, "VP1003": 98000, "VP1004": 45000, "VP1002": 2300000}`
  - Duyệt 1 lượt các khóa trong `sys_map`: tra `bank_map` thấy `VP1005` thiếu (`only_system`), `VP1003` lệch `89k != 98k` (`mismatched`), còn lại khớp.
  - Duyệt 1 lượt các khóa trong `bank_map`: tra `sys_map` thấy `VP1004` thiếu (`only_bank`).
- **Mã giả**:

```text
HÀM reconcile_v2(system, bank):
    sys_map = từ điển {code: amount} từ system
    bank_map = từ điển {code: amount} từ bank
    only_system = [], only_bank = [], mismatched = []
    VỚI MỖI (code, sys_amt) TRONG sys_map:
        NẾU code KHÔNG TRONG bank_map:
            thêm code vào only_system
        NGƯỢC LẠI NẾU bank_map[code] != sys_amt:
            thêm (code, sys_amt, bank_map[code]) vào mismatched
    VỚI MỖI code TRONG bank_map:
        NẾU code KHÔNG TRONG sys_map:
            thêm code vào only_bank
    Sắp xếp only_system, only_bank, mismatched tăng dần theo mã
    TRẢ VỀ (only_system, only_bank, mismatched)
```

## 4. So sánh

Giả sử hai sổ có kích thước $n$ và $m$ (với $n \approx m$), số phần tử sai lệch là $d$ ($d \le n + m$, thực tế $d \ll n$).

| Tiêu chí | Giải pháp 1 (`reconcile_v1`) | Giải pháp 2 (`reconcile_v2`) |
|---|---|---|
| Tốc độ (Big-O, số đo) | $O(n \cdot m + d \log d) \approx O(n^2)$. Khi $n$ tăng gấp đôi, thời gian tăng ~4 lần ($n=4000$ mất **443.0 ms**). | Trung bình $O(n + m + d \log d)$ (tuyến tính theo $n$ khi $d$ nhỏ). Khi $n$ tăng gấp đôi, thời gian tăng ~2 lần ($n=4000$ mất **0.7 ms**, $100.000$ giao dịch dưới **0.1 giây**). |
| Bộ nhớ phụ | $O(d)$ cho các danh sách kết quả (không tạo bảng ánh xạ phụ). | $O(n + m)$ để lưu hai bảng băm `sys_map` và `bank_map` (đánh đổi bộ nhớ lấy tốc độ). |
| Độ dễ đọc | Dễ hiểu ngay với người mới học vì mô phỏng trực tiếp thao tác dò từng dòng bằng tay. | Ngắn gọn, rõ ràng, sát với tư duy ánh xạ khóa-giá trị của Python. |
| Dễ bảo trì | Dễ sửa logic so sánh từng cặp nhưng khó mở rộng nếu thêm điều kiện gom nhóm hoặc tổng hợp nhiều chiều vì bị ràng buộc tốc độ. | Rất dễ bảo trì và mở rộng (ví dụ kiểm tra thêm phí, trạng thái, ngày giờ theo khóa `code`) mà không ảnh hưởng hiệu năng. |
| Phù hợp ngày sale | **Không phù hợp**: với $> 100.000$ giao dịch, $O(n^2)$ đòi hỏi hàng tỷ phép so sánh, chạy hàng chục phút đến hàng giờ, trễ giờ chốt sổ. | **Rất phù hợp**: hoàn tất đối soát $100.000$ giao dịch chỉ trong tích tắc, đáp ứng tốt áp lực chốt sổ ngày sale. |

Phiên bản Python, máy đo: Python 3.14.2 (AMD64, Windows), đo qua `doi_soat.benchmark((1000, 2000, 4000))`:

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|
| 1.000 | 28.2 | 0.2 |
| 2.000 | 111.2 (x3.9) | 0.3 (x2.0) |
| 4.000 | 443.0 (x4.0) | 0.7 (x2.0) |

**Lựa chọn và lý do:** Chọn **Giải pháp 2 (`reconcile_v2`)** cho hệ thống đối soát ngày sale. Thực nghiệm cho thấy Giải pháp 1 tăng theo cấp số nhân bậc hai (tăng $n$ gấp 2 lần thì thời gian tăng ~4 lần: $28.2 \to 111.2 \to 443.0$ ms), nếu ngoại suy lên $n = 100.000$ (gấp 25 lần 4.000) sẽ mất khoảng $0.443 \times 25^2 \approx 277$ giây ($\approx 4.6$ phút, chưa kể bản sao kê phức tạp hơn). Trong khi đó Giải pháp 2 tăng tuyến tính (x2 khi $n$ tăng x2), xử lý $100.000$ giao dịch chỉ trong vài chục mili-giây (vượt xa yêu cầu dưới 2 giây), đảm bảo chốt sổ đúng hạn mà chi phí bộ nhớ phụ cho 100.000 bản ghi chỉ vài chục MB — hoàn toàn khả thi trên máy chủ hiện đại.
