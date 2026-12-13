"""Bộ kiểm thử cho module cskh_uu_tien."""
from cskh_uu_tien import PriorityDesk, serve_all


def test_empty_desk():
    desk = PriorityDesk()
    assert desk.waiting() == (0, 0)
    assert desk.serve() is None
    assert serve_all(desk) == []


def test_duplicate_code_across_queues():
    desk = PriorityDesk()
    assert desk.add("V1", is_vip=True) is True
    assert desk.add("T1", is_vip=False) is True
    # Trùng trong cùng hàng VIP
    assert desk.add("V1", is_vip=True) is False
    # Trùng chéo sang hàng thường
    assert desk.add("V1", is_vip=False) is False
    # Trùng chéo từ hàng thường sang hàng VIP
    assert desk.add("T1", is_vip=True) is False
    assert desk.waiting() == (1, 1)


def test_read_add_after_serve():
    desk = PriorityDesk()
    assert desk.add("V1", is_vip=True) is True
    assert desk.serve() == "V1"
    # Sau khi đã được phục vụ xong, mã khách có thể thêm lại vào hàng chờ
    assert desk.add("V1", is_vip=False) is True
    assert desk.waiting() == (0, 1)


def test_vip_streak_yields_to_normal():
    desk = PriorityDesk()
    for code in ("T1", "T2"):
        desk.add(code)
    for code in ("V1", "V2", "V3", "V4", "V5"):
        desk.add(code, is_vip=True)

    assert serve_all(desk) == ["V1", "V2", "V3", "T1", "V4", "V5", "T2"]
    assert desk.waiting() == (0, 0)


def test_only_vip_no_starvation_block():
    desk = PriorityDesk()
    for k in range(5):
        desk.add(f"V{k}", is_vip=True)

    # Không có khách thường chờ thì vẫn phục vụ liên tục toàn bộ VIP
    assert serve_all(desk) == ["V0", "V1", "V2", "V3", "V4"]
    assert desk.waiting() == (0, 0)


def test_only_normal():
    desk = PriorityDesk()
    for code in ("T1", "T2", "T3"):
        desk.add(code, is_vip=False)

    assert serve_all(desk) == ["T1", "T2", "T3"]


def test_interleaved_arrivals_reset_streak():
    desk = PriorityDesk()
    desk.add("V1", is_vip=True)
    desk.add("V2", is_vip=True)
    assert desk.serve() == "V1"
    assert desk.serve() == "V2"
    # Hàng VIP tạm rỗng -> phục vụ 1 khách thường và reset chuỗi VIP liên tiếp về 0
    desk.add("T1", is_vip=False)
    assert desk.serve() == "T1"
    # Tiếp theo thêm 3 VIP mới và 1 thường: phải phục vụ đủ cả 3 VIP mới rồi mới tới T2
    for code in ("V3", "V4", "V5"):
        desk.add(code, is_vip=True)
    desk.add("T2", is_vip=False)
    assert serve_all(desk) == ["V3", "V4", "V5", "T2"]