# Phân tích và thiết kế: gán đơn cho bưu cục gần nhất

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `nearest` | `posts: list[tuple[float, str]]` (đã xếp tăng dần theo km), `km: float` | `tuple[str, float]` dạng `(tên, khoảng_cách)` | List rỗng `[]` trả `None`. Cách đều hai bưu cục trả bưu cục có km nhỏ hơn. Trước đầu/sau cuối lấy bưu cục đầu/cuối. |
| `within` | `posts: list[tuple[float, str]]`, `km: float`, `radius: float` | `list[str]` tên các bưu cục trong `[km - radius, km + radius]` tăng dần theo km | `radius < 0` trả `"Bán kính không hợp lệ: <radius>"`. `radius == 0` chỉ lấy đúng `km`. Đúng hai biên vẫn được tính. `posts` rỗng trả `[]`. |
| `assign` | `posts: list[tuple[float, str]]`, `orders: list[tuple[str, float]]` | `list[str]` các dòng `"<mã> -> <tên> (<d:g> km)"` | `km < 0` trả `"<mã> -> km không hợp lệ: <km>"`. `posts` rỗng trả `"<mã> -> Chưa có bưu cục"`. Không làm thay đổi list `posts` đầu vào. |

## 2. Vì sao chỉ cần hai ứng viên

Danh sách `posts` đã được sắp xếp tăng dần theo `km`. Khi gọi `i = bisect_left(kms, km)`:
- Mọi bưu cục ở chỉ số `< i` đều có mốc nhỏ hơn `km`. Trong nửa bên trái này, bưu cục lớn nhất (gần `km` nhất) chính là `posts[i - 1]`.
- Mọi bưu cục ở chỉ số `>= i` đều có mốc lớn hơn hoặc bằng `km`. Trong nửa bên phải này, bưu cục nhỏ nhất (gần `km` nhất) chính là `posts[i]`.

Mọi bưu cục khác đều nằm xa `km` hơn một trong hai điểm trên, nên chỉ cần so tối đa `posts[i - 1]` và `posts[i]`.

| Đơn (km) | Vị trí chèn `i` | `posts[i - 1]` | `posts[i]` | Kết quả |
|---|---|---|---|---|
| `GH301` (`5.0`) | `0` | Không có (chặn đọc `posts[-1]`) | `(12.0, "Thủ Đức")` | `("Thủ Đức", 7.0)` |
| `GH302` (`29.5`) | `2` | `(27.5, "Dĩ An")` | `(31.5, "Biên Hòa")` | `("Dĩ An", 2.0)` (cách đều 2 km, chọn km nhỏ hơn) |
| `GH303` (`31.5`) | `2` | `(27.5, "Dĩ An")` | `(31.5, "Biên Hòa")` | `("Biên Hòa", 0.0)` |
| `GH304` (`70.0`) | `4` | `(60.0, "Trảng Bom")` | `(95.0, "Dầu Giây")` | `("Trảng Bom", 10.0)` |
| `GH305` (`140.0`) | `5` | `(95.0, "Dầu Giây")` | Không có | `("Dầu Giây", 45.0)` |
| `GH306` (`-3.0`) | Không xét (`km < 0`) | — | — | `GH306 -> km không hợp lệ: -3.0` |

## 3. Giải thuật `nearest` và lưu đồ

**Các bước thực hiện:**
1. Nếu `posts` rỗng thì trả về `None`.
2. Tách danh sách mốc `kms` và tìm vị trí chèn `insert_idx = bisect_left(kms, km)`.
3. Nếu `insert_idx == 0` -> chọn `posts[0]` (chặn đọc nhầm `posts[-1]`).
4. Nếu `insert_idx == len(posts)` -> chọn `posts[-1]`.
5. Ngược lại, tính khoảng cách tới `left_post = posts[insert_idx - 1]` và `right_post = posts[insert_idx]`. Dùng điều kiện `left_dist <= right_dist` để khi cách đều luôn ưu tiên bưu cục có km nhỏ hơn.
6. Trả về `(chosen[1], abs(chosen[0] - km))`.

```mermaid
flowchart TD
    A["Bắt đầu nearest(posts, km)"] --> B{"posts rỗng?"}
    B -- "Có" --> C["Trả về None"]
    B -- "Không" --> D["insert_idx = bisect_left(kms, km)"]
    D --> E{"insert_idx == 0?"}
    E -- "Có" --> F["chosen = posts[0] (tránh posts[-1])"]
    E -- "Không" --> G{"insert_idx == len(posts)?"}
    G -- "Có" --> H["chosen = posts[-1]"]
    G -- "Không" --> I["So sánh left_dist <= right_dist"]
    I -- "Đúng" --> J["chosen = posts[insert_idx - 1]"]
    I -- "Sai" --> K["chosen = posts[insert_idx]"]
    F --> L["Trả về (chosen[1], abs(chosen[0] - km))"]
    H --> L
    J --> L
    K --> L
```

## 4. Hai biên của `within`

Vì đoạn tìm kiếm `[km - radius, km + radius]` **gồm cả hai biên**:
- **Biên trái (`km - radius`)**: dùng `bisect_left(kms, km - radius)` để lấy chỉ số đầu tiên có mốc `>= km - radius`, không bỏ sót bưu cục nằm đúng biên trái.
- **Biên phải (`km + radius`)**: dùng `bisect_right(kms, km + radius)` để lấy chỉ số đầu tiên có mốc `> km + radius`, nhờ đó lát cắt `posts[left_idx:right_idx]` bao gồm cả các bưu cục nằm đúng biên phải.

## 5. Bộ dữ liệu thử

| Đầu vào | Bẫy kiểm tra | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|---|
| `nearest(POSTS, 5.0)` | Bẫy 1 (trước đầu) | `('Thủ Đức', 7.0)` | `('Thủ Đức', 7.0)` |
| `nearest(POSTS, 140.0)` | Bẫy 1 (sau cuối) | `('Dầu Giây', 45.0)` | `('Dầu Giây', 45.0)` |
| `nearest(POSTS, 29.5)` | Bẫy 2 (cách đều) | `('Dĩ An', 2.0)` | `('Dĩ An', 2.0)` |
| `nearest(POSTS, 31.5)` | Bẫy 2 (đúng km) | `('Biên Hòa', 0.0)` | `('Biên Hòa', 0.0)` |
| `within(POSTS, 30.0, 2.5)` | Bẫy 3 (đúng biên trái) | `['Dĩ An', 'Biên Hòa']` | `['Dĩ An', 'Biên Hòa']` |
| `within(POSTS, 30.0, -1)` | Bẫy 3 (bán kính âm) | `'Bán kính không hợp lệ: -1'` | `'Bán kính không hợp lệ: -1'` |
| `assign([], [("GH307", 10.0)])` | Bẫy 4 (list rỗng) | `['GH307 -> Chưa có bưu cục']` | `['GH307 -> Chưa có bưu cục']` |
| `assign(POSTS, [("GH306", -3.0)])` | Bẫy 4 (km âm) | `['GH306 -> km không hợp lệ: -3.0']` | `['GH306 -> km không hợp lệ: -3.0']` |
| 20.000 bưu cục, 300 lượt `nearest` | Bẫy 5 (dữ liệu lớn) | Đúng kết quả và `< 2 giây` | Passed toàn bộ `pytest -q` trong `0.21s` |

## 6. Độ phức tạp

Gọi $n$ là số bưu cục và $m$ là số đơn hàng:
- `nearest(posts, km)`: tạo list `kms` tốn $O(n)$, `bisect_left` tốn $O(\log n)$ -> tổng thời gian $O(n)$, bộ nhớ phụ $O(n)$.
- `within(posts, km, radius)`: tạo `kms` tốn $O(n)$, 2 lần `bisect` tốn $O(\log n)$, tạo kết quả $k$ tên tốn $O(k)$ -> tổng thời gian $O(n)$, bộ nhớ phụ $O(n)$.
- `assign(posts, orders)`: tách `kms` **một lần** tốn $O(n)$, mỗi đơn tìm nhị phân qua `_nearest_with_kms` tốn $O(\log n)$ -> tổng thời gian $O(n + m \log n)$, bộ nhớ phụ $O(n + m)$.

**Nhận xét và đề xuất:** Việc dựng lại list `kms` trong mỗi lần gọi `nearest` tốn $O(n)$ bước và cấp phát $O(n)$ bộ nhớ; nếu gọi lặp lại cho hàng trăm nghìn đơn sẽ thành $O(m \cdot n)$ rất chậm. Để tránh, ta tách `kms` một lần duy nhất trước vòng lặp (như hàm `assign` đang làm với hàm phụ `_nearest_with_kms`), hoặc dùng `bisect_left(posts, km, key=lambda p: p[0])` để đạt $O(\log n)$ cho từng lượt tra mà không cần tạo list phụ.
