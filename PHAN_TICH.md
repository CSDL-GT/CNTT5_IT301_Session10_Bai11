# Phân tích và thiết kế: hàng chờ ưu tiên khách TikiNOW

## 1. Input / Output

| Hàm / phương thức | Đầu vào | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `add(code, is_vip=False)` | - `code` (`str`): mã khách hàng<br>- `is_vip` (`bool`, mặc định `False`): phân loại khách TikiNOW (`True`) hay khách thường (`False`) | - `True` (đồng thời thêm `code` vào cuối hàng `vip` hoặc `normal`) | - **Bẫy trùng mã (cùng hàng hoặc chéo giữa hai hàng):** không thêm và trả về `False`<br>- **Bẫy thêm lại sau khi đã phục vụ:** vì mã đã rời khỏi cả hai hàng chờ nên `add` chấp nhận và trả về `True` |
| `serve()` | - Không có tham số (đọc trạng thái `vip`, `normal`, `vip_streak` của `self`) | - `str`: mã khách được phục vụ tiếp theo theo quy tắc ưu tiên 3 VIP – 1 thường | - **Bẫy cả hai hàng đều rỗng:** trả về `None`<br>- **Bẫy đủ 3 VIP liên tiếp nhưng hàng thường rỗng:** không bị kẹt, tiếp tục phục vụ khách VIP tiếp theo<br>- **Bẫy hàng VIP hết sớm giữa chừng:** phục vụ khách thường và đặt lại bộ đếm VIP liên tiếp về `0` |
| `waiting()` | - Không có tham số | - `tuple[int, int]`: `(len(self.vip), len(self.normal))` | - Khi mới khởi tạo hoặc đã phục vụ hết: `(0, 0)` |
| `serve_all(desk)` | - `desk` (`PriorityDesk`): đối tượng quầy chăm sóc khách hàng | - `list[str]`: danh sách mã khách theo đúng thứ tự phục vụ cho tới khi hết cả hai hàng | - Khi `desk` rỗng ngay từ đầu: trả về `[]` |

---

## 2. Thông tin lưu thêm; bảng điều kiện chọn hàng

Ngoài hai hàng đợi `self.vip` và `self.normal`, lớp `PriorityDesk` lưu thêm biến trạng thái **`self.vip_streak` (`int`, khởi tạo bằng `0`)** để đếm số khách VIP đã được phục vụ liên tiếp kể từ lần phục vụ khách thường gần nhất.

| VIP đang chờ | Thường đang chờ | Số VIP liên tiếp (`vip_streak`) | Phục vụ & cập nhật `vip_streak` |
|---|---|---|---|
| Không (`False`) | Không (`False`) | Bất kỳ | Trả về `None` (không đổi `vip_streak`) |
| Có (`True`) | Có (`True`) | `>= 3` (`VIP_STREAK`) | Lấy đầu hàng **thường** (`normal.popleft()`), đặt `vip_streak = 0` |
| Có (`True`) | Có (`True`) | `< 3` | Lấy đầu hàng **VIP** (`vip.popleft()`), tăng `vip_streak += 1` |
| Có (`True`) | Không (`False`) | Bất kỳ (kể cả `>= 3`) | Lấy đầu hàng **VIP** (`vip.popleft()`), tăng `vip_streak += 1` |
| Không (`False`) | Có (`True`) | Bất kỳ | Lấy đầu hàng **thường** (`normal.popleft()`), đặt `vip_streak = 0` |

---

## 3. Chạy tay ví dụ và bẫy 3

### (a) Ví dụ chuẩn: `normal = [T1, T2]`, `vip = [V1, V2, V3, V4, V5]`

| Lượt | Hàng VIP (trước lượt) | Hàng thường (trước lượt) | Số VIP liên tiếp | Phục vụ |
|---|---|---|---|---|
| 1 | `[V1, V2, V3, V4, V5]` | `[T1, T2]` | `0` (`< 3`) | `V1` (`vip_streak` $\rightarrow 1$) |
| 2 | `[V2, V3, V4, V5]` | `[T1, T2]` | `1` (`< 3`) | `V2` (`vip_streak` $\rightarrow 2$) |
| 3 | `[V3, V4, V5]` | `[T1, T2]` | `2` (`< 3`) | `V3` (`vip_streak` $\rightarrow 3$) |
| 4 | `[V4, V5]` | `[T1, T2]` | `3` (`== 3`, có thường) | `T1` (`vip_streak` $\rightarrow 0$) |
| 5 | `[V4, V5]` | `[T2]` | `0` (`< 3`) | `V4` (`vip_streak` $\rightarrow 1$) |
| 6 | `[V5]` | `[T2]` | `1` (`< 3`) | `V5` (`vip_streak` $\rightarrow 2$) |
| 7 | `[]` | `[T2]` | `2` (hết VIP) | `T2` (`vip_streak` $\rightarrow 0$) |
| 8 | `[]` | `[]` | `0` | `None` (kết thúc) |

### (b) Bẫy 3 — Chỉ có khách VIP: `normal = []`, `vip = [V0, V1, V2, V3, V4]`

| Lượt | Hàng VIP (trước lượt) | Hàng thường (trước lượt) | Số VIP liên tiếp | Phục vụ |
|---|---|---|---|---|
| 1 | `[V0, V1, V2, V3, V4]` | `[]` | `0` | `V0` (`vip_streak` $\rightarrow 1$) |
| 2 | `[V1, V2, V3, V4]` | `[]` | `1` | `V1` (`vip_streak` $\rightarrow 2$) |
| 3 | `[V2, V3, V4]` | `[]` | `2` | `V2` (`vip_streak` $\rightarrow 3$) |
| 4 | `[V3, V4]` | `[]` | `3` (nhưng `normal` rỗng) | `V3` (`vip_streak` $\rightarrow 4$) |
| 5 | `[V4]` | `[]` | `4` (nhưng `normal` rỗng) | `V4` (`vip_streak` $\rightarrow 5$) |
| 6 | `[]` | `[]` | `5` | `None` (kết thúc) |

---

## 4. Vì sao dùng deque

* **Lấy khách ở đầu hàng đạt $O(1)$:** Hàng chờ hoạt động theo nguyên tắc vào trước – ra trước (FIFO): khách mới xếp vào cuối (`append`) và nhân viên gọi khách ở đầu (`popleft`). `collections.deque` cài đặt bằng danh sách liên kết các khối mảng hai đầu nên cả `append` lẫn `popleft` đều chạy trong **$O(1)$** thời gian thực tế.
* **Tránh chi phí dời phần tử của `list`:** Nếu dùng `list` Python và gọi `pop(0)` khi phục vụ mỗi khách, toàn bộ $n$ phần tử còn lại phải dịch sang trái một ô nhớ, tốn **$O(n)$** cho mỗi lượt phục vụ (và $O(n^2)$ khi phục vụ hết $n$ khách).

---

## 5. Bộ dữ liệu thử

| Dữ liệu | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| Quầy rỗng: gọi `waiting()`, `serve()`, `serve_all()` | `(0, 0)`, `None`, `[]` | `(0, 0)`, `None`, `[]` |
| Thêm trùng mã `V2` (VIP) và thêm `V2` sang hàng thường | `False`, `False`, `waiting() == (5, 2)` | `False`, `False`, `waiting() == (5, 2)` |
| `normal = [T1, T2]`, `vip = [V1..V5]` $\rightarrow$ `serve_all` | `['V1', 'V2', 'V3', 'T1', 'V4', 'V5', 'T2']` | `['V1', 'V2', 'V3', 'T1', 'V4', 'V5', 'T2']` |
| Chỉ có 5 VIP `V0..V4`, không có khách thường $\rightarrow$ `serve_all` | `['V0', 'V1', 'V2', 'V3', 'V4']` | `['V0', 'V1', 'V2', 'V3', 'V4']` |
| Phục vụ 2 VIP, xen 1 thường (`T1`), rồi thêm 3 VIP + `T2` | `['V1', 'V2', 'T1', 'V3', 'V4', 'V5', 'T2']` | `['V1', 'V2', 'T1', 'V3', 'V4', 'V5', 'T2']` |

---

## 6. Độ phức tạp

*(Gọi $n = n_{\text{vip}} + n_{\text{normal}}$ là tổng số khách đang chờ trong hai hàng)*

* **`add(code, is_vip)`:** $O(n)$ trong trường hợp xấu nhất do kiểm tra trùng mã `code in self.vip or code in self.normal` (thao tác `append` ở cuối hàng là $O(1)$).
* **`serve()`:** **$O(1)$** — chỉ kiểm tra rỗng, so sánh biến đếm `vip_streak` và gọi `popleft()` trên một trong hai `deque`.
* **`waiting()`:** **$O(1)$** — hàm `len()` trên `deque` đọc trực tiếp kích thước được lưu sẵn.
* **`serve_all(desk)`:** **$O(n)$** — gọi `serve()` đúng $n + 1$ lần, mỗi lần tốn $O(1)$.