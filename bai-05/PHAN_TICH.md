# PHÂN TÍCH BÀI TẬP ZALOPAY

## 1. Input/Output

- Chức năng 1: Hiển thị số dư, phương pháp tính và khoản chi lớn nhất.
- Chức năng 2: Nhập loại giao dịch và số tiền, kiểm tra hợp lệ rồi cập nhật lịch sử.
- Chức năng 3: Thêm 20.000 giao dịch giả lập vào lịch sử.
- Chức năng 4: Đo thời gian chạy của đệ quy và vòng lặp bằng timeit.
- Chức năng 5: Thoát chương trình.

## 2. Luồng chương trình

Khởi tạo lịch sử → Hiển thị menu → Nhập lựa chọn → Thực hiện chức năng → Quay lại menu. Chọn 5 để kết thúc.

## 3. Các hàm xử lý

**net_rec():**
- Dùng đệ quy theo chỉ số để tính số dư.
- Cơ sở: Đến cuối danh sách trả về 0.
- Mỗi lần gọi xử lý một giao dịch rồi chuyển sang chỉ số tiếp theo.
- Dừng khi chỉ số bằng độ dài danh sách.

**net_loop():**
- Dùng vòng lặp để tính tổng tiền nạp trừ tiền chi.
- Không sử dụng đệ quy.

**largest_spend():**
- Tìm khoản chi lớn nhất bằng đệ quy.
- Cơ sở: Hết danh sách trả về None nếu chưa có khoản chi.
- Nếu có hai khoản bằng nhau thì lấy khoản xuất hiện trước.

## 4. Call stack của net_rec()

Với 3 giao dịch:

```text
net_rec(txs, 0)
  net_rec(txs, 1)
    net_rec(txs, 2)
      net_rec(txs, 3)
        Trả về 0
```

Với n giao dịch, có tối đa n + 1 khung gọi trên stack.

- Bộ nhớ phụ: O(n).
- Thời gian: O(n).

## 5. Lỗi RecursionError

Khi có 5.000 giao dịch, số lần gọi đệ quy vượt giới hạn cho phép của Python nên có thể gây lỗi `RecursionError`.

Kiểm tra giới hạn bằng:

```python
import sys
print(sys.getrecursionlimit())
```

Không nên tăng giới hạn đệ quy vì có thể gây tràn stack và ảnh hưởng đến độ ổn định của chương trình. Dùng vòng lặp an toàn hơn với lịch sử dài.

## 6. So sánh hiệu năng

| Tiêu chí | Đệ quy | Vòng lặp |
|---|---|---|
| Thời gian | Thường chậm hơn | Thường nhanh hơn |
| Bộ nhớ phụ | O(n) | O(1) |
| Lịch sử dài | Có thể lỗi | An toàn hơn |

Bảng đo thực tế cần lấy từ chức năng 4 trên máy chạy chương trình.

## 7. Các trường hợp biên

- Lịch sử rỗng: Số dư bằng 0.
- Không có khoản chi: `largest_spend()` trả về None.
- Hai khoản chi bằng nhau: Lấy khoản đứng trước.
- Chi vượt số dư: Báo lỗi.
- Chi đúng bằng số dư: Cho phép giao dịch.
- Nhập sai loại giao dịch hoặc số tiền: Báo lỗi.
- 20.000–100.000 giao dịch: Tự động dùng vòng lặp.
- Menu ngoài 1–5: Thông báo không hợp lệ và yêu cầu nhập lại.
