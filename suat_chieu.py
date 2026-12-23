"""Lịch suất chiếu Galaxy Cinema: xếp theo giờ hoặc theo ghế trống, thêm suất, đặt vé."""


def make_shows():
    """Có sẵn. Dữ liệu mẫu: list các suất [mã suất, tên phim, giờ HH:MM, số ghế trống]."""
    return [["S1", "Mắt Biếc 2", "19:30", 42], ["S2", "Lật Mặt 8", "09:15", 120], ["S3", "Mắt Biếc 2", "14:00", 5],
            ["S4", "Hoạt hình Tí Hon", "10:45", 0], ["S5", "Lật Mặt 8", "21:50", 42]]


def check_time(text):
    """Giờ dạng HH:MM từ 08:00 đến 23:59; trả chuỗi đã bỏ khoảng trắng."""
    err_msg = "Giờ chiếu phải có dạng HH:MM từ 08:00 đến 23:59"
    if not isinstance(text, str):
        raise ValueError(err_msg)

    cleaned = text.strip()
    if len(cleaned) != 5 or cleaned[2] != ":":
        raise ValueError(err_msg)

    hour_str = cleaned[0:2]
    minute_str = cleaned[3:5]
    if not (hour_str.isdigit() and minute_str.isdigit()):
        raise ValueError(err_msg)

    hour = int(hour_str)
    minute = int(minute_str)
    if not (8 <= hour <= 23 and 0 <= minute <= 59):
        raise ValueError(err_msg)

    return cleaned


def find_show(shows, code):
    """Suất có mã code (không phân biệt hoa thường); không có thì ValueError."""
    clean_code = str(code).strip().upper()
    for show in shows:
        if show[0].upper() == clean_code:
            return show
    raise ValueError(f"Không có suất {clean_code}")


def add_show(shows, code, film, time_text, seats_text):
    """Thêm suất; trả mã suất."""
    clean_code = str(code).strip().upper()
    if not clean_code or any(show[0].upper() == clean_code for show in shows):
        raise ValueError(f"Mã suất trống hoặc đã có: {clean_code}")

    clean_film = str(film).strip()
    if not clean_film:
        raise ValueError("Tên phim không được để trống")

    clean_time = check_time(time_text)

    if isinstance(seats_text, bool):
        raise ValueError("Số ghế phải là số nguyên từ 0 đến 200")
    try:
        seats = int(str(seats_text).strip())
    except ValueError:
        raise ValueError("Số ghế phải là số nguyên từ 0 đến 200")
    if not (0 <= seats <= 200):
        raise ValueError("Số ghế phải là số nguyên từ 0 đến 200")

    shows.append([clean_code, clean_film, clean_time, seats])
    return clean_code


def _comes_before(show_a, show_b, mode):
    """Trả True nếu show_a đứng trước show_b theo chế độ xếp mode."""
    if mode == "gio":
        return (show_a[2], show_a[0]) < (show_b[2], show_b[0])
    if mode == "ghe":
        return (-show_a[3], show_a[0]) < (-show_b[3], show_b[0])
    raise ValueError("Chế độ sắp xếp không hợp lệ")


def sort_shows(shows, mode):
    """(list MỚI đã xếp, số lượt) bằng Bubble sort có cờ; mode "gio": giờ tăng dần, "ghe": ghế trống giảm dần; cùng khóa theo mã."""
    result = [show[:] for show in shows]
    n = len(result)
    passes = 0

    # Bubble sort có cờ dừng sớm khi cả lượt không có phép hoán đổi nào
    for i in range(n - 1):
        swapped = False
        passes += 1
        for j in range(n - 1 - i):
            if _comes_before(result[j + 1], result[j], mode):
                result[j], result[j + 1] = result[j + 1], result[j]
                swapped = True
        if not swapped:
            break

    return result, passes


def book(shows, code, qty_text):
    """Đặt qty vé (1 đến 10) cho suất code; trả số ghế còn lại."""
    show = find_show(shows, code)

    if isinstance(qty_text, bool):
        raise ValueError("Số vé phải từ 1 đến 10")
    try:
        qty = int(str(qty_text).strip())
    except ValueError:
        raise ValueError("Số vé phải từ 1 đến 10")
    if not (1 <= qty <= 10):
        raise ValueError("Số vé phải từ 1 đến 10")

    if qty > show[3]:
        raise ValueError(f"Suất {show[0]} chỉ còn {show[3]} ghế")

    show[3] -= qty
    return show[3]
