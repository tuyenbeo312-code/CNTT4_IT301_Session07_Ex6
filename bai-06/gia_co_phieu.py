"""Nghiệp vụ theo dõi giá đóng cửa một mã cổ phiếu trên ứng dụng SSI iBoard (dùng để học phân tích dữ liệu, không phải khuyến nghị đầu tư).

Giá đóng cửa các phiên lưu trong list số nguyên (đồng), phiên cũ trước, phiên mới sau; phiên đánh số từ 1.
"""

import sys
import timeit

SAMPLE = [97500, 98200, 96800, 95400, 99100, 101300, 100200, 102800, 101900, 103500]


def make_prices():
    """Có sẵn. Trả về bản sao giá 10 phiên mẫu của mã FPT."""
    return SAMPLE[:]


def make_big_prices(n):
    """Có sẵn. Giá giả lập n phiên."""
    return [50000 + (k * 7919) % 30000 for k in range(n)]


def money(amount):
    """Có sẵn. 103500 -> "103.500đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def add_price(prices, text):
    """Thêm giá phiên mới vào cuối, trả về số phiên. Giá phải là số nguyên từ 1.000 đến 10.000.000, sai báo
    ValueError("Giá phải là số nguyên từ 1.000 đến 10.000.000")."""
    if not isinstance(text, str):
        raise ValueError("giá phải là số nguyên từ 1.000.000 đến 10.000.000")
    try:
        price = int(text)
    except ValueError:
        raise ValueError("giá phải là số nguyên từ 1.000.000 đến 10.000.000")
    if text.strip() != str(price):
        raise ValueError("giá phải là số nguyên từ 1.000.000 đến 10.000.000")
    if price < 1000 or price > 10000000:
        raise ValueError("giá chỉ từ 1.000.000 - 10.000.000")
    prices.append(price)
    return len(prices)


def recent_average(prices, k):
    """(list k giá gần nhất theo thứ tự phiên, giá trung bình làm tròn xuống); k lớn hơn số phiên thì lấy tất cả; rỗng trả ([], None)."""
    if type(k) is not int or k <= 0:
        raise ValueError("k phải là số nguyên và không được <= 0 ")
    if not prices:
        return [], None
    recent = prices[-k:]
    average = sum(recent) // len(recent)
    return recent, average
def best_trade(prices):
    """Tìm giao dịch có lãi lớn nhất bằng một lượt duyệt, O(n) thời gian, O(1) bộ nhớ phụ."""
    # Cần ít nhất hai phiên mới có thể mua và bán
    if len(prices) < 2:
        return None
    # Giá thấp nhất đã gặp
    min_price = prices[0]
    min_index = 0
    # Giao dịch tốt nhất
    best_profit = 0
    best_buy = None
    best_sell = None
    # Duyệt từ phiên thứ hai
    for i in range(1, len(prices)):
        current_price = prices[i]
        # Tính lãi nếu mua ở giá thấp nhất trước đó
        profit = current_price - min_price
        # Chỉ cập nhật khi lãi lớn hơn
        # Giữ giao dịch cũ nếu lợi nhuận bằng nhau
        if profit > best_profit:
            best_profit = profit
            best_buy = min_index
            best_sell = i
        # Cập nhật giá thấp nhất
        # Dùng < để giữ phiên mua sớm nhất khi giá bằng nhau
        if current_price < min_price:
            min_price = current_price
            min_index = i
    # Không tìm thấy giao dịch có lãi
    if best_buy is None:
        return None
    # Chuyển index từ 0-based sang phiên từ 1
    return best_buy + 1, best_sell + 1, best_profit
def benchmark(sizes, number=5):
    """Đo thời gian best_trade và kích thước list giá."""
    results = []
    for n in sizes:
        # Tạo dữ liệu thử nghiệm
        prices = make_big_prices(n)
        # Đo thời gian chạy trung bình
        elapsed = timeit.timeit(lambda: best_trade(prices), number=number)
        # Chuyển giây sang mili giây
        milliseconds = elapsed * 1000 / number
        # Đo kích thước đối tượng list
        memory = sys.getsizeof(prices)
        # Lưu kết quả
        results.append((n, milliseconds, memory))
    return results