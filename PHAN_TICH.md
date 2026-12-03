# Phân tích và thiết kế: báo cáo chi tiêu theo cây danh mục

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `category_total` | `category`: `tuple[str, list]` gồm `(tên, danh sách phần tử)`, mỗi phần tử là `int`/`float` hoặc `tuple` danh mục con | `int` (hoặc `float`) — tổng tiền của danh mục hiện tại cộng đệ quy toàn bộ danh mục con | - **Hoàn tiền (số âm):** cộng bình thường như số âm (`[45000, 30000, -30000]` $\rightarrow$ `45000`)<br>- **Danh mục rỗng `[]`:** trả về `0`<br>- **Cây sâu 300 cấp:** trả về đúng tổng toàn cây, không lỗi `RecursionError` |
| `report_lines` | `category`: `tuple[str, list]`<br>`level`: `int` (mặc định `0`, cấp lồng nhau) | `list[str]` — danh sách các dòng `<thụt lề><tên>: <tổng>đ`, thụt `2 * level` dấu cách, cha đứng trước con | - **Hoàn tiền:** hiển thị dấu `-` trước số tiền định dạng (vd `Con: -500đ`)<br>- **Danh mục rỗng:** vẫn sinh 1 dòng `<thụt lề><tên>: 0đ`<br>- **Cây sâu 300 cấp:** trả về đủ 300 dòng đúng mức thụt lề |
| `find_path` | `category`: `tuple[str, list]`<br>`name`: `str` (tên danh mục cần tìm) | `str` — chuỗi đường dẫn `"Gốc > ... > Danh mục"` tới danh mục đầu tiên khớp theo thứ tự báo cáo | - **Tên gõ lệch (`" xe  ÔM "`):** khớp nhờ `normalize`, trả về `"Tháng 6 > Di chuyển > Xe ôm"`<br>- **Trùng tên nhiều nhánh:** trả về nhánh xuất hiện trước theo duyệt tiền thứ tự (pre-order)<br>- **Không tồn tại:** trả về `None`<br>- **Cây sâu 300 cấp:** tìm được tới cấp 300 (có 299 dấu `" > "`) |
| `category_report` | `category`: `tuple[str, list]` | `str` — toàn bộ các dòng báo cáo nối với nhau bằng ký tự xuống dòng `"\n"` | - **Danh mục rỗng / âm:** giữ nguyên định dạng từng dòng từ `report_lines`, nối bằng `"\n"` |

## 2. Ba câu hỏi kiểm tra; độ sâu call stack; hàm viết bằng vòng lặp

| Hàm | Cơ sở | Phần ghép | Tiến về cơ sở | Độ sâu lớn nhất |
|---|---|---|---|---|
| `category_total(category)` | Danh mục không có danh mục con nào trong `items` (vòng lặp không gặp `tuple`, hoặc `items == []` trả về `0`) | Cộng dồn từng giao dịch số tiền trực tiếp với kết quả `category_total(sub_cat)` của từng danh mục con | Mỗi lời gọi đệ quy đi sâu xuống một danh mục con ở tầng thấp hơn, chiều cao cây giảm đi `1` | `300` khung gọi (ứng dụng giới hạn 300 cấp danh mục, nhỏ hơn giới hạn mặc định 1000 của Python) |
| `report_lines(category, level)` | Danh mục lá (không chứa danh mục con) chỉ trả về list 1 phần tử `[f"{indent}{name}: {money(...)}đ"]` | Đưa dòng của danh mục cha lên đầu `lines`, sau đó dùng `lines.extend(report_lines(sub_cat, level + 1))` theo đúng thứ tự danh mục con | Đi vào danh mục con ở cấp `level + 1`, cây con có độ sâu giảm `1` cho tới danh mục lá | `300` khung gọi (tương ứng `level` từ `0` đến `299`) |
| `find_path(category, name)` | `normalize(cat_name) == normalize(name)` trả về `cat_name`; hoặc danh mục lá không khớp tên trả về `None` | Nếu danh mục con trả về `sub_path` khác `None`, ghép thành `f"{cat_name} > {sub_path}"` và trả về ngay | Mỗi lần đệ quy xét cây con nhỏ hơn ở tầng dưới cho tới khi gặp nút khớp hoặc chạm lá | `300` khung gọi (nằm dưới ngưỡng đệ quy mặc định của Python) |

**Hàm viết bằng vòng lặp (`category_report`):**
* Hàm `category_report(category)` chỉ làm nhiệm vụ ghép danh sách chuỗi đã có sẵn từ `report_lines(category)` thành một chuỗi duy nhất bằng `"\n".join(report_lines(category))` (bản chất duyệt tuần tự danh sách dòng). Dùng phương thức vòng lặp có sẵn của chuỗi (`join`) đơn giản, rõ ràng, tránh tạo thêm khung gọi đệ quy không cần thiết.

## 3. Cây danh mục tháng 6 và thứ tự lời gọi report_lines

Sơ đồ cây danh mục tháng 6 kèm số thứ tự lời gọi `report_lines` (từ `(1)` đến `(8)`):

```text
(1) Tháng 6 (level=0)
 ├── (2) Ăn uống (level=1)
 │    ├── 120000
 │    ├── (3) Cà phê (level=2)
 │    │    └── [45000, 30000, -30000]
 │    └── 85000
 ├── (4) Di chuyển (level=1)
 │    ├── (5) Xe ôm (level=2)
 │    │    └── [25000, 40000]
 │    └── (6) Xăng (level=2)
 │         └── [100000]
 ├── (7) Hóa đơn (level=1)
 │    └── [350000, 220000]
 └── (8) Giải trí (level=1)
      └── []
```

**Vì sao thứ tự lời gọi chính là thứ tự dòng của báo cáo?**
* Hàm `report_lines` thực hiện duyệt cây theo **tiền thứ tự (Pre-order Traversal)**: tại mỗi nút danh mục, hàm luôn ghi dòng tiêu đề của **danh mục cha** vào danh sách `lines` trước, sau đó mới duyệt lần lượt các **danh mục con** từ trái sang phải theo đúng thứ tự lưu trong `items`. Do đó, thứ tự bắt đầu của các lời gọi đệ quy `(1) -> (2) -> (3) -> (4) -> (5) -> (6) -> (7) -> (8)` khớp hoàn toàn với thứ tự từ trên xuống dưới của các dòng trong báo cáo.

## 4. Giá trị trả về của find_path được truyền lên thế nào

* **Khi gặp nhánh không chứa danh mục cần tìm (`None`):**
  * Ở danh mục lá không trùng tên, vòng lặp không chạy và hàm trả về `None`.
  * Ở tầng cha, điều kiện `if sub_path is not None:` không thỏa nên tầng cha tiếp tục kiểm tra các danh mục con kế tiếp trong `items`. Nếu duyệt hết tất cả nhánh con mà mọi nhánh đều trả về `None`, tầng cha cũng trả về `None` lên tầng trên nữa (và về `None` ở gốc nếu toàn cây không có).
* **Khi tìm thấy danh mục khớp tên (dừng sớm và truyền ngược lên gốc):**
  * Ngay tại nút có `normalize(cat_name) == normalize(name)`, hàm trả về chính tên gốc `cat_name` mà không cần duyệt sâu xuống con của nút đó nữa.
  * Tầng cha ngay phía trên nhận được chuỗi `sub_path` (khác `None`), lập tức ghép tên của mình vào phía trước theo dạng `f"{cat_name} > {sub_path}"` và `return` ngay lập tức (thoát khỏi vòng lặp, bỏ qua toàn bộ các nhánh anh em đứng sau).
  * Quá trình ghép ngược này lặp lại liên tiếp qua từng tầng cho tới nút gốc, tạo thành đường dẫn đầy đủ `"Gốc > ... > Danh mục"`.

## 5. Độ phức tạp

Gọi $N$ là tổng số phần tử (tổng số giao dịch số tiền và nút danh mục) trong cây, và $D$ là độ sâu (số cấp) lớn nhất của cây.

| Hàm | Thời gian | Bộ nhớ (kể cả call stack) |
|---|---|---|
| `category_total` | $O(N)$ — mỗi nút danh mục và phần tử giao dịch được thăm đúng 1 lần | $O(D)$ — chiều sâu tối đa của call stack đệ quy |
| `report_lines` | $O(N \cdot D)$ trong trường hợp cây lệch sâu $D$ cấp (do mỗi danh mục gọi lại `category_total` tính tổng cây con bên dưới) | $O(N + D)$ — lưu danh sách $M \le N$ chuỗi dòng báo cáo và $O(D)$ call stack |
| `find_path` | $O(N)$ — trường hợp xấu nhất duyệt qua toàn bộ $N$ phần tử trong cây (dừng sớm ngay khi thấy) | $O(D)$ — chiều sâu call stack tối đa và độ dài chuỗi đường dẫn trả về |
| `category_report` | $O(N \cdot D)$ (chi phối bởi lời gọi `report_lines(category)`, còn phép `"\n".join(...)` tốn $O(N)$) | $O(N + D)$ — lưu danh sách dòng và chuỗi báo cáo kết quả |

**Số lần cộng của `report_lines` với cây sâu $D$ cấp (mỗi cấp 1 danh mục); cách giảm:**
* **Số lần cộng:** Giả sử cây có $D$ cấp, mỗi cấp có 1 danh mục chứa 1 giao dịch ở cấp sâu nhất (hoặc mỗi cấp 1 phần tử). Lời gọi `report_lines` ở cấp 1 gọi `category_total` duyệt qua $D$ cấp; ở cấp 2 duyệt qua $D - 1$ cấp; ...; ở cấp $D$ duyệt qua $1$ cấp. Tổng số bước duyệt/cộng là:
  $$D + (D - 1) + \dots + 1 = \frac{D(D + 1)}{2} = O(D^2)$$
  *(Nếu mỗi cấp có $k$ phần tử thì tổng số lần cộng là $O(D^2)$ theo số cấp, thay vì tuyến tính $O(D)$).*
* **Cách giảm xuống $O(N)$:** Dùng một hàm đệ quy phụ trả về đồng thời cặp `(tổng_tiền_nút, danh_sách_dòng_cây_con)` (tính từ dưới lên — bottom-up). Khi đó mỗi danh mục chỉ cộng tổng tiền trực tiếp của nó với tổng tiền đã tính sẵn của các danh mục con, chỉ mất đúng **1 lần duyệt duy nhất** trên toàn cây ($O(N)$).

## Nghiên cứu mở rộng

**JSON và module `json`:**
* **JSON (JavaScript Object Notation)** là định dạng trao đổi dữ liệu văn bản nhẹ, biểu diễn dữ liệu lồng nhau thông qua hai cấu trúc chính: **object** (cặp khóa–giá trị trong `{...}`, khóa là chuỗi) và **array** (danh sách có thứ tự trong `[...]`). Nhờ array có thể chứa object và object lại có thuộc tính chứa array, JSON mô tả tự nhiên các cấu trúc cây nhiều cấp như danh mục chi tiêu.
* **JSON có kiểu `tuple` không?** Không. Chuẩn JSON chỉ có 6 kiểu dữ liệu: `object`, `array`, `string`, `number`, `boolean` (`true`/`false`), và `null`. Khi chuyển đổi qua module `json` của Python:
  * `json.dumps(obj)` chuyển cả `list` lẫn `tuple` của Python thành mảng JSON `[...]`.
  * `json.loads(s)` đọc mảng JSON `[...]` thành kiểu `list` của Python và đọc object `{...}` thành `dict`. Vì vậy, sau khi `json.loads` đọc cây danh mục, ta cần viết hàm đệ quy chuyển từng object `{"name": ..., "items": [...]}` về đúng cấu trúc `tuple` `(tên, list)` mà chương trình yêu cầu.

**Chuỗi JSON đã dùng và báo cáo in ra:**
* Chuỗi JSON trong `nghien_cuu.py` mô tả cây `"Tháng 7"` gồm 4 nhóm `"Ăn uống"` (có danh mục con `"Trà sữa"` kèm khoản hoàn tiền `-15000`), `"Di chuyển"` (có `"GrabBike"`, `"Gửi xe"`), `"Mua sắm"` và danh mục rỗng `"Du lịch"`.
* Kết quả khi chạy `python nghien_cuu.py`:
```text
Tháng 7: 845.000đ
  Ăn uống: 320.000đ
    Trà sữa: 75.000đ
  Di chuyển: 95.000đ
    GrabBike: 75.000đ
    Gửi xe: 20.000đ
  Mua sắm: 420.000đ
  Du lịch: 0đ
```

**Nguồn đã đọc:**
1. Tài liệu chuẩn Python — Module `json` (`json.loads`, `json.dumps` và bảng ánh xạ kiểu dữ liệu): https://docs.python.org/3/library/json.html
2. Đặc tả định dạng dữ liệu JSON (Introducing JSON): https://www.json.org/json-en.html