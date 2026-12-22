# Phân tích và thiết kế: bảng xếp hạng shop

## 1. Input / Output

| Phương thức | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `add` | `code: str`, `rating: int \| float` | `"Đã thêm <MÃ>: <rating> sao"` | Mã sai: `"Mã không hợp lệ: <MÃ>"`; Điểm sai: `"Điểm không hợp lệ: <rating>"`; Trùng mã (kể cả khác hoa/thường, khoảng trắng): `"Shop đã có: <MÃ>"` |
| `update` | `code: str`, `rating: int \| float` | `"Đã cập nhật <MÃ>: <old> -> <new> sao"` | Điểm sai (kiểm tra trước): `"Điểm không hợp lệ: <rating>"`; Không tồn tại mã: `"Không có shop <MÃ>"` |
| `top` | `k: int` | `list[str]` tối đa `k` phần tử dạng `"<hạng>. <MÃ> <rating> sao"` (`k > n` trả cả bảng) | `k <= 0` hoặc bảng rỗng: `[]` |
| `rank_of` | `code: str` | `"<MÃ> đứng thứ <hạng>/<n>"` | Không tìm thấy mã (hoặc mã chưa có): `"Không có shop <MÃ>"` |

## 2. Thiết kế dữ liệu và hàm so sánh

- **Cấu trúc lưu trữ**:
  - `self._ranking`: `list` các tuple `(code, rating)` luôn duy trì ở trạng thái đã sắp xếp đúng quy tắc.
  - `self._scores`: `dict` ánh xạ `code -> rating` để kiểm tra "shop đã có" trong `add` và tồn tại/điểm cũ trong `update` ở $O(1)$.
- **Quy tắc so sánh ("cặp `a` đứng trước cặp `b`")**:
  - Bằng lời: `a` đứng trước `b` nếu điểm của `a` lớn hơn điểm của `b`; nếu điểm bằng nhau thì mã của `a` nhỏ hơn mã của `b` theo thứ tự từ điển.
  - Mã giả:
    ```text
    function comes_before(a, b):
        return a.rating > b.rating OR (a.rating == b.rating AND a.code < b.code)
    ```

## 3. Giải thuật update từng bước và lưu đồ

- **Các bước `update(code, rating)`**:
  - **B1**: Chuẩn hóa `norm = normalize(code)`.
  - **B2**: Kiểm tra `rating` hợp lệ (`0 <= rating <= 5`, là `int`/`float`, không phải `bool`). Sai → trả `"Điểm không hợp lệ: <rating>"`.
  - **B3**: Kiểm tra `norm` có trong `_scores`. Không có → trả `"Không có shop <norm>"`.
  - **B4**: Lưu `old_rating = _scores[norm]`, cập nhật `_scores[norm] = rating`.
  - **B5**: Tìm vị trí `idx` của `norm` trong `_ranking`, dịch các phần tử sau sang trái và `pop()` để bỏ bản cũ khỏi bảng.
  - **B6**: Chèn `(norm, rating)` vào cuối `_ranking` rồi đẩy ngược lên bằng vòng `while` theo `comes_before` (một lượt Insertion sort).
  - **B7**: Trả `"Đã cập nhật <norm>: <old_rating> -> <rating> sao"`.
- **Vì sao phải bỏ shop khỏi bảng trước khi chèn lại**: Nếu chỉ chèn thêm bản mới mà không xóa bản cũ, shop sẽ xuất hiện 2 lần ở hai thứ hạng khác nhau, làm sai số lượng shop và đẩy các shop khác xuống sai hạng.

```mermaid
flowchart TD
    S(["Bắt đầu update(code, rating)"]) --> N["norm = normalize(code)"]
    N --> VR{"rating hợp lệ?"}
    VR -- Không --> E1(["Trả Điểm không hợp lệ"])
    VR -- Có --> EX{"norm in _scores?"}
    EX -- Không --> E2(["Trả Không có shop"])
    EX -- Có --> UP["Lưu old_rating; _scores[norm] = rating"]
    UP --> RM["Tìm idx trong _ranking, dịch trái và pop()"]
    RM --> INS["append((norm, rating)) và đẩy ngược theo comes_before"]
    INS --> OK(["Trả Đã cập nhật"])
```

## 4. Chạy tay bảy lệnh add

| Lệnh | Thông báo | Bảng sau lệnh |
|---|---|---|
| `add("SL101", 4.6)` | `Đã thêm SL101: 4.6 sao` | `[("SL101", 4.6)]` |
| `add("SL102", 4.9)` | `Đã thêm SL102: 4.9 sao` | `[("SL102", 4.9), ("SL101", 4.6)]` |
| `add(" sl103 ", 4.6)` | `Đã thêm SL103: 4.6 sao` | `[("SL102", 4.9), ("SL101", 4.6), ("SL103", 4.6)]` |
| `add("SL1A4", 4.0)` | `Mã không hợp lệ: SL1A4` | `[("SL102", 4.9), ("SL101", 4.6), ("SL103", 4.6)]` |
| `add("SL104", 5.3)` | `Điểm không hợp lệ: 5.3` | `[("SL102", 4.9), ("SL101", 4.6), ("SL103", 4.6)]` |
| `add("SL101", 3.0)` | `Shop đã có: SL101` | `[("SL102", 4.9), ("SL101", 4.6), ("SL103", 4.6)]` |
| `add("SL105", 3.8)` | `Đã thêm SL105: 3.8 sao` | `[("SL102", 4.9), ("SL101", 4.6), ("SL103", 4.6), ("SL105", 3.8)]` |

## 5. Bộ dữ liệu thử

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| `add(" sl103 ", 4.6)` rồi `add("SL103", 3.0)` | `Đã thêm SL103: 4.6 sao` \| `Shop đã có: SL103` | `Đã thêm SL103: 4.6 sao` \| `Shop đã có: SL103` |
| `add("SL10", 4.0)`, `add("SL1A4", 4.0)`, `add("SL1001", 4.0)` | Đều báo `Mã không hợp lệ: <MÃ>` | `Mã không hợp lệ: SL10` \| `Mã không hợp lệ: SL1A4` \| `Mã không hợp lệ: SL1001` |
| `add` `SL109`, `SL101`, `SL105` cùng `4.6` sao, gọi `top(3)` | `['1. SL101 4.6 sao', '2. SL105 4.6 sao', '3. SL109 4.6 sao']` | `['1. SL101 4.6 sao', '2. SL105 4.6 sao', '3. SL109 4.6 sao']` |
| `add("SL104", -0.1)`, `update("SL101", 5.3)` | Báo `Điểm không hợp lệ`, bảng giữ nguyên | `Điểm không hợp lệ: -0.1` \| `Điểm không hợp lệ: 5.3`, bảng giữ nguyên |
| `update("SL109", 5.0)`, `update("SL101", 2.0)`, gọi `top(5)` | `SL109` lên hạng 1, `SL101` xuống hạng 3, vẫn 3 shop | `['1. SL109 5.0 sao', '2. SL105 4.6 sao', '3. SL101 2.0 sao']` |
| `top(0)`, `top(-2)`, `rank_of("SL777")` | `[]`, `[]`, `Không có shop SL777` | `[]`, `[]`, `Không có shop SL777` |
| `test_2000_shop_va_2000_cap_nhat` (1.000 shop + 2.000 `update`) | Xong dưới 3s, bảng đúng thứ tự | 6/6 test trong `test_xep_hang_shop.py` đạt trong `1.24s` |

## 6. Độ phức tạp

| Phương thức | Thời gian | Bộ nhớ phụ |
|---|---|---|
| `add` | $O(n)$ (chèn đúng vị trí vào list đang xếp bằng một lượt đẩy ngược; tra trùng $O(1)$) | $O(1)$ cho mỗi lần gọi (tổng lưu trữ $O(n)$) |
| `update` | $O(n)$ (tìm & dịch xóa phần tử cũ $O(n)$, chèn lại vào đúng vị trí $O(n)$) | $O(1)$ |
| `top` | $O(\min(k, n))$ (cắt lát và định dạng tối đa `k` dòng) | $O(\min(k, n))$ (list kết quả trả về) |
| `rank_of` | $O(n)$ (kiểm tra tồn tại $O(1)$, duyệt tìm vị trí trong `_ranking` $O(n)$) | $O(1)$ |

So với cách xếp lại toàn bộ bảng bằng Insertion sort sau mỗi lần `add`/`update` ($O(n^2)$ nếu bảng chưa có thứ tự, hoặc $O(n)$ nếu bảng đã xếp nhưng vẫn tốn chi phí duyệt lại toàn bộ phần tử không liên quan), cách bỏ đúng shop thay đổi và chèn một lượt chỉ xử lý đúng 1 phần tử thay đổi trong $O(n)$, giúp 1.000 shop + 2.000 lần cập nhật chạy xong trong ~1,24s (nhỏ hơn giới hạn 3s).
