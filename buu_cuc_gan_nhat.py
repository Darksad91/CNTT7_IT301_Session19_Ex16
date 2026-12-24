"""Gán đơn cho bưu cục gần nhất dọc quốc lộ (GHN): vị trí chèn rồi so hai bưu cục hai bên."""
from bisect import bisect_left, bisect_right


def _nearest_with_kms(posts, kms, km):
    """Hàm phụ tìm bưu cục gần nhất dựa trên danh sách mốc km đã tách sẵn."""
    if not posts:
        return None

    insert_idx = bisect_left(kms, km)

    # Bẫy 1: vị trí chèn ở đầu (0) hoặc cuối (len(posts)) chỉ có 1 ứng viên, tránh đọc posts[-1].
    if insert_idx == 0:
        chosen = posts[0]
    elif insert_idx == len(posts):
        chosen = posts[-1]
    else:
        left_post = posts[insert_idx - 1]
        right_post = posts[insert_idx]
        left_dist = abs(left_post[0] - km)
        right_dist = abs(right_post[0] - km)
        # Bẫy 2: dùng <= để khi cách đều hai bưu cục thì ưu tiên bưu cục có km nhỏ hơn (bên trái).
        chosen = left_post if left_dist <= right_dist else right_post

    return chosen[1], abs(chosen[0] - km)


def nearest(posts, km):
    """(tên, khoảng cách km) của bưu cục gần km nhất; cách đều thì chọn bưu cục km nhỏ hơn; list rỗng trả None."""
    if not posts:
        return None
    kms = [post[0] for post in posts]
    return _nearest_with_kms(posts, kms, km)


def within(posts, km, radius):
    """List tên bưu cục trong đoạn [km - radius, km + radius], theo km tăng dần; bán kính âm trả thông báo."""
    if radius < 0:
        return f"Bán kính không hợp lệ: {radius}"
    if not posts:
        return []

    kms = [post[0] for post in posts]
    # Dùng bisect_left cho biên trái và bisect_right cho biên phải để lấy cả hai biên.
    left_idx = bisect_left(kms, km - radius)
    right_idx = bisect_right(kms, km + radius)
    return [post[1] for post in posts[left_idx:right_idx]]


def assign(posts, orders):
    """Dòng gán cho từng đơn (mã, km): "<mã> -> <bưu cục> (<d> km)"; dữ liệu sai in lý do."""
    # Tách list mốc km một lần cho toàn bộ lô đơn hàng.
    kms = [post[0] for post in posts]
    results = []
    for order_id, km in orders:
        if km < 0:
            results.append(f"{order_id} -> km không hợp lệ: {km}")
            continue
        match = _nearest_with_kms(posts, kms, km)
        if match is None:
            results.append(f"{order_id} -> Chưa có bưu cục")
        else:
            post_name, dist = match
            results.append(f"{order_id} -> {post_name} ({dist:g} km)")
    return results


if __name__ == "__main__":
    posts = [(12.0, "Thủ Đức"), (27.5, "Dĩ An"), (31.5, "Biên Hòa"), (60.0, "Trảng Bom"), (95.0, "Dầu Giây")]
    orders = [("GH301", 5.0), ("GH302", 29.5), ("GH303", 31.5), ("GH304", 70.0), ("GH305", 140.0), ("GH306", -3.0)]
    for line in assign(posts, orders):
        print(line)
    print(within(posts, 30.0, 4.0))
    print(within(posts, 30.0, 1.5))
    print(within(posts, 30.0, -1))
    print(assign([], [("GH307", 10.0)]))
