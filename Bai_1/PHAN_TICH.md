# Phân tích và thiết kế: thiết bị dùng chung

## 1. Input / Output

| Hàm                                  | Đầu vào                                                                                | Đầu ra                                                                   |
| ------------------------------------ | -------------------------------------------------------------------------------------- | ------------------------------------------------------------------------ |
| `shared_devices(logins, limit)`      | `logins`: list chứa các tuple (account_id, device_id); `limit`: số nguyên từ 2 trở lên | Dictionary có key là mã thiết bị, value là danh sách tài khoản khác nhau |
| `suspicious_accounts(logins, limit)` | `logins`: list chứa các tuple; `limit`: số nguyên từ 2 trở lên                         | List tài khoản xuất hiện trên các thiết bị đáng ngờ, không trùng nhau    |
| `alert_lines(logins, limit)`         | `logins`: list chứa các tuple; `limit`: số nguyên từ 2 trở lên                         | List chứa các dòng cảnh báo                                              |

### Trường hợp bình thường

- Các mã tài khoản và thiết bị được chuẩn hóa bằng `strip()` và `upper()`.
- Một tài khoản đăng nhập nhiều lần trên cùng thiết bị chỉ được tính một lần.
- Chỉ thiết bị có số tài khoản khác nhau lớn hơn hoặc bằng `limit` mới được đưa vào kết quả.
- Thứ tự thiết bị và tài khoản được giữ theo lần xuất hiện đầu tiên.

### Trường hợp đặc biệt

| Trường hợp                   | Kết quả                                                    |
| ---------------------------- | ---------------------------------------------------------- |
| `limit < 2`                  | Phát sinh `ValueError("Ngưỡng phải từ 2 trở lên")`         |
| `logins` rỗng                | `shared_devices()` trả `{}`                                |
| `logins` rỗng                | `suspicious_accounts()` trả `[]`                           |
| `logins` rỗng                | `alert_lines()` trả `["Không có thiết bị đáng ngờ"]`       |
| Không có thiết bị đạt ngưỡng | Trả kết quả rỗng hoặc thông báo không có thiết bị đáng ngờ |

## 2. Chạy tay shared_devices(logins, 3)

Dữ liệu đầu vào:

```python
logins = [
    ("KH001", "dev-a1"),
    ("KH002", "DEV-B7"),
    ("KH003", "DEV-A1"),
    ("KH001", "DEV-A1"),
    ("KH004", "DEV-A1 "),
    ("KH005", "DEV-C3"),
    ("KH002", "DEV-C3"),
    ("kh006", "DEV-B7"),
    ("KH005", "DEV-B7")
]
```

Ban đầu:

```python
accounts_of = {}
seen_pairs = set()
```

Quá trình thực hiện:

| Lượt | Cặp sau chuẩn hóa | Tài khoản theo thiết bị                                         |
| ---- | ----------------- | --------------------------------------------------------------- |
| 1    | (KH001, DEV-A1)   | DEV-A1: [KH001]                                                 |
| 2    | (KH002, DEV-B7)   | DEV-A1: [KH001]; DEV-B7: [KH002]                                |
| 3    | (KH003, DEV-A1)   | DEV-A1: [KH001, KH003]; DEV-B7: [KH002]                         |
| 4    | (KH001, DEV-A1)   | Không thay đổi vì cặp đã xuất hiện                              |
| 5    | (KH004, DEV-A1)   | DEV-A1: [KH001, KH003, KH004]; DEV-B7: [KH002]                  |
| 6    | (KH005, DEV-C3)   | DEV-A1: [KH001, KH003, KH004]; DEV-B7: [KH002]; DEV-C3: [KH005] |
| 7    | (KH002, DEV-C3)   | DEV-C3: [KH005, KH002]                                          |
| 8    | (KH006, DEV-B7)   | DEV-B7: [KH002, KH006]                                          |
| 9    | (KH005, DEV-B7)   | DEV-B7: [KH002, KH006, KH005]                                   |

Sau khi duyệt hết dữ liệu:

```python
accounts_of = {
    "DEV-A1": ["KH001", "KH003", "KH004"],
    "DEV-B7": ["KH002", "KH006", "KH005"],
    "DEV-C3": ["KH005", "KH002"]
}
```

Với `limit = 3`, chỉ DEV-A1 và DEV-B7 có ít nhất 3 tài khoản khác nhau.

Kết quả:

```python
{
    "DEV-A1": ["KH001", "KH003", "KH004"],
    "DEV-B7": ["KH002", "KH006", "KH005"]
}
```

## 3. Khóa tuple và kiểm tra đăng nhập lại

Trong chương trình, mỗi lần đăng nhập được biểu diễn bằng một tuple:

```python
pair = (account_id, device_id)
```

Ví dụ:

```python
("KH001", "DEV-A1")
```

Tuple có thể được sử dụng làm phần tử của `set` vì tuple chứa các giá trị có thể băm được.

Ngược lại, list không thể làm phần tử của set hoặc key của dictionary vì list có thể thay đổi nội dung.

Ví dụ:

```python
# Sử dụng tuple: hợp lệ
seen_pairs = set()
seen_pairs.add(("KH001", "DEV-A1"))

# Sử dụng list: không hợp lệ
# seen_pairs.add(["KH001", "DEV-A1"])
```

Khi gặp một cặp đăng nhập, chương trình kiểm tra:

```python
if pair in seen_pairs:
    continue
```

Nếu cặp đã xuất hiện thì bỏ qua, nếu chưa thì thêm vào set.

Nhờ vậy, một tài khoản đăng nhập nhiều lần trên cùng thiết bị chỉ được tính một lần.

## 4. So sánh list và set các cặp

Có hai cách kiểm tra tài khoản đã xuất hiện trên thiết bị hay chưa.

### Cách 1: Kiểm tra trong list

```python
if account_id not in accounts_of[device_id]:
    accounts_of[device_id].append(account_id)
```

Với một thiết bị có m tài khoản, việc tìm kiếm trong list có độ phức tạp O(m) trong trường hợp xấu nhất.

Nếu có nhiều lượt đăng nhập trên cùng thiết bị, chương trình phải duyệt list nhiều lần.

### Cách 2: Kiểm tra bằng set chứa tuple

```python
pair = (account_id, device_id)

if pair not in seen_pairs:
    seen_pairs.add(pair)
    accounts_of[device_id].append(account_id)
```

Set sử dụng bảng băm nên thao tác kiểm tra và thêm phần tử có độ phức tạp trung bình O(1).

Vì vậy, cách dùng set phù hợp hơn khi dữ liệu có nhiều lượt đăng nhập.

Trong bài này, chương trình sử dụng set để kiểm tra cặp đăng nhập và dict để lưu danh sách tài khoản theo thiết bị.

## 5. Vị trí kiểm tra limit

Chương trình kiểm tra `limit` ngay đầu hàm `shared_devices()`:

```python
if limit < 2:
    raise ValueError("Ngưỡng phải từ 2 trở lên")
```

Việc kiểm tra ngay từ đầu có các lợi ích:

- Phát hiện dữ liệu đầu vào không hợp lệ sớm.
- Không cần duyệt danh sách đăng nhập khi ngưỡng sai.
- Tránh thực hiện các thao tác không cần thiết.
- Giúp chương trình dễ đọc và dễ kiểm tra hơn.

Hai hàm `suspicious_accounts()` và `alert_lines()` gọi `shared_devices()`, do đó cũng nhận được kết quả kiểm tra ngưỡng này.

## 6. Bộ dữ liệu thử

| STT | Trường hợp kiểm thử                                                    | Kết quả mong đợi                               | Kết quả chạy thật     |
| --- | ---------------------------------------------------------------------- | ---------------------------------------------- | --------------------- |
| 1   | Nhiều tài khoản dùng chung thiết bị                                    | DEV-A1 và DEV-B7 được phát hiện                | Đối chiếu bằng pytest |
| 2   | Một tài khoản đăng nhập nhiều lần cùng thiết bị                        | Chỉ tính một tài khoản                         | Đối chiếu bằng pytest |
| 3   | Mã tài khoản và thiết bị khác chữ hoa, chữ thường hoặc có khoảng trắng | Được chuẩn hóa trước khi so sánh               | Đối chiếu bằng pytest |
| 4   | Một tài khoản xuất hiện trên nhiều thiết bị đáng ngờ                   | Chỉ xuất hiện một lần trong danh sách          | Đối chiếu bằng pytest |
| 5   | limit bằng 1, 0 hoặc số âm                                             | Phát sinh ValueError đúng thông báo            | Đối chiếu bằng pytest |
| 6   | Danh sách đăng nhập rỗng                                               | {}, [] và thông báo không có thiết bị đáng ngờ | Đối chiếu bằng pytest |
| 7   | Dữ liệu lớn gồm 400.000 lượt đăng nhập                                 | Hoàn thành trong 3 giây, có 50.000 thiết bị    | Đối chiếu bằng pytest |

Lệnh kiểm thử:

```powershell
python -m pytest -q
```

Lệnh chạy chương trình:

```powershell
python thiet_bi_chung.py
```

Kết quả mong đợi khi chạy chương trình:

```text
Thiết bị DEV-A1: 3 tài khoản (KH001, KH003, KH004)
Thiết bị DEV-B7: 3 tài khoản (KH002, KH006, KH005)
Khóa khuyến mãi (ngưỡng 2): ['KH001', 'KH003', 'KH004', 'KH002', 'KH006', 'KH005']
Ngưỡng 1: Ngưỡng phải từ 2 trở lên
```

## 7. Độ phức tạp

Gọi:

- n là tổng số lượt đăng nhập.
- p là số cặp tài khoản và thiết bị khác nhau.
- d là số thiết bị khác nhau.
- a là tổng số tài khoản được lưu trong các thiết bị đáng ngờ.

### Hàm shared_devices()

- Duyệt danh sách đăng nhập một lần: O(n).
- Kiểm tra và thêm tuple vào set: trung bình O(1) mỗi lượt.
- Lọc các thiết bị đạt ngưỡng: O(d).

Tổng thời gian trung bình:

**O(n + d) = O(n)**

Bộ nhớ phụ:

- Dictionary lưu tài khoản theo thiết bị.
- Set lưu các cặp đăng nhập khác nhau.

Độ phức tạp bộ nhớ: **O(p + d) = O(n)**.

### Hàm suspicious_accounts()

Hàm gọi `shared_devices()` nên cần O(n) thời gian trung bình.

Sau đó duyệt các tài khoản trong kết quả để loại bỏ tài khoản trùng nhau bằng set.

Độ phức tạp thời gian: **O(n + a) = O(n)**.

Bộ nhớ phụ: **O(n)** do lưu kết quả và set kiểm tra tài khoản.

### Hàm alert_lines()

Hàm gọi `shared_devices()` để tìm các thiết bị đáng ngờ.

Sau đó duyệt các thiết bị và tạo chuỗi cảnh báo.

Độ phức tạp thời gian: **O(n + a) = O(n)**, chưa tính chi phí tạo chuỗi theo tổng số ký tự đầu ra; nếu tính đầy đủ, chi phí tạo chuỗi tỷ lệ với kích thước nội dung được xuất.

Bộ nhớ phụ: **O(n)** do lưu dictionary kết quả và danh sách chuỗi cảnh báo.

### Bảng tổng kết

| Hàm                     | Thời gian trung bình | Bộ nhớ phụ |
| ----------------------- | -------------------- | ---------- |
| `shared_devices()`      | O(n)                 | O(n)       |
| `suspicious_accounts()` | O(n)                 | O(n)       |
| `alert_lines()`         | O(n)                 | O(n)       |

Nhận xét:

Chương trình sử dụng dictionary và set để giảm thời gian tìm kiếm. Việc dùng tuple làm khóa giúp nhận diện chính xác một cặp tài khoản và thiết bị, tránh đếm trùng lượt đăng nhập.

Giải pháp phù hợp với dữ liệu lớn vì các thao tác tra cứu và thêm phần tử trong set, dictionary có độ phức tạp trung bình O(1).
