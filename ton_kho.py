"""Sổ tồn kho theo mã SKU của Coolmate, hai giải pháp cùng giao diện."""
import timeit


class StockV1:
    """Giải pháp 1. Lỗi: "Không có mã <SKU>", "Không đủ hàng <SKU> (còn <k>)"."""

    def __init__(self):
        self._rows = []                        # list các cặp [sku, số lượng]

    def add(self, sku, qty):
        """Nhập kho qty cái; trả tồn mới. Duyệt tuyến tính list: O(n)."""
        code = sku.strip().upper()
        for row in self._rows:
            if row[0] == code:
                row[1] += qty
                return row[1]
        self._rows.append([code, qty])
        return qty

    def take(self, sku, qty):
        """Xuất kho qty cái; trả tồn còn lại. Duyệt tuyến tính list: O(n)."""
        code = sku.strip().upper()
        for row in self._rows:
            if row[0] == code:
                if row[1] < qty:
                    raise ValueError(f"Không đủ hàng {code} (còn {row[1]})")
                row[1] -= qty
                return row[1]
        raise ValueError(f"Không có mã {code}")

    def qty(self, sku):
        """Tồn của mã; mã chưa từng nhập thì báo lỗi. Duyệt tuyến tính list: O(n)."""
        code = sku.strip().upper()
        for row in self._rows:
            if row[0] == code:
                return row[1]
        raise ValueError(f"Không có mã {code}")

    def size(self):
        """Số mã SKU khác nhau."""
        return len(self._rows)

    def pairs(self):
        """List (sku, tồn) theo thứ tự bất kỳ."""
        return [(row[0], row[1]) for row in self._rows]


class StockV2:
    """Giải pháp 2: bảng băm chaining tự cài (không dùng dict, set), giữ hệ số tải không quá 0,75."""

    def __init__(self):
        self._capacity = 8
        self._buckets = [[] for _ in range(8)]
        self._size = 0

    def _index(self, sku):
        """Hàm băm đa thức (nhân 31) rồi chia lấy dư cho _capacity: O(độ dài sku)."""
        h = 0
        for ch in sku:
            h = h * 31 + ord(ch)
        return h % self._capacity

    def _resize(self):
        """Gấp đôi số ô và băm lại toàn bộ cặp [sku, qty] khi hệ số tải > 0,75."""
        old_buckets = self._buckets
        self._capacity *= 2
        self._buckets = [[] for _ in range(self._capacity)]
        for bucket in old_buckets:
            for item in bucket:
                idx = self._index(item[0])
                self._buckets[idx].append(item)

    def add(self, sku, qty):
        """Nhập kho qty cái; trả tồn mới. Trung bình O(1)."""
        code = sku.strip().upper()
        idx = self._index(code)
        bucket = self._buckets[idx]
        for item in bucket:
            if item[0] == code:
                item[1] += qty
                return item[1]
        # Kiểm tra trước khi thêm để đảm bảo hệ số tải luôn <= 0,75
        if (self._size + 1) / self._capacity > 0.75:
            self._resize()
            idx = self._index(code)
            bucket = self._buckets[idx]
        bucket.append([code, qty])
        self._size += 1
        return qty

    def take(self, sku, qty):
        """Xuất kho qty cái; trả tồn còn lại. Trung bình O(1)."""
        code = sku.strip().upper()
        bucket = self._buckets[self._index(code)]
        for item in bucket:
            if item[0] == code:
                if item[1] < qty:
                    raise ValueError(f"Không đủ hàng {code} (còn {item[1]})")
                item[1] -= qty
                return item[1]
        raise ValueError(f"Không có mã {code}")

    def qty(self, sku):
        """Tồn của mã; mã chưa từng nhập thì báo lỗi. Trung bình O(1)."""
        code = sku.strip().upper()
        bucket = self._buckets[self._index(code)]
        for item in bucket:
            if item[0] == code:
                return item[1]
        raise ValueError(f"Không có mã {code}")

    def size(self):
        """Số mã SKU khác nhau."""
        return self._size

    def pairs(self):
        """List (sku, tồn) theo thứ tự bất kỳ."""
        result = []
        for bucket in self._buckets:
            for item in bucket:
                result.append((item[0], item[1]))
        return result


class Store:
    """Có sẵn. Kho: sổ tồn đang dùng."""

    def __init__(self, stock):
        self.stock = stock


def make_store(cls=StockV1):
    """Có sẵn. Kho mẫu: 6 mã."""
    stock = cls()
    for sku, qty in (("AT-BASIC-M", 120), ("AT-BASIC-L", 80), ("QJ-SHORT-M", 45), ("TAT-COTTON", 300), ("AK-GIO-XL", 12), ("QL-JOG-L", 0)):
        stock.add(sku, qty)
    return Store(stock)


def parse(text):
    """(SKU in hoa, số lượng) từ "SKU xSỐ"; SKU 3 đến 15 ký tự chữ, số, gạch ngang; số lượng 1 đến 10000."""
    raw = text.strip()
    err_msg = f"Dòng hàng sai dạng: {raw}"

    parts = raw.split()
    if len(parts) != 2:
        raise ValueError(err_msg)

    raw_sku, raw_qty = parts[0], parts[1]
    sku = raw_sku.upper()

    if not (3 <= len(sku) <= 15):
        raise ValueError(err_msg)
    for ch in sku:
        if not (ch.isalnum() or ch == "-"):
            raise ValueError(err_msg)

    if not (raw_qty.startswith("x") or raw_qty.startswith("X")):
        raise ValueError(err_msg)
    num_str = raw_qty[1:]
    if not num_str.isdigit():
        raise ValueError(err_msg)
    qty = int(num_str)
    if not (1 <= qty <= 10000):
        raise ValueError(err_msg)

    return sku, qty


def switch(store, cls):
    """Đổi giải pháp, giữ nguyên mọi mã và tồn."""
    new_stock = cls()
    for sku, qty in store.stock.pairs():
        new_stock.add(sku, qty)
    store.stock = new_stock


def workload(cls, n):
    """Có sẵn. Nhập n mã, rồi n lần xuất kho và n lần tra."""
    s = cls()
    for i in range(n):
        s.add("SKU%06d" % i, 5)
    for i in range(n):
        s.take("SKU%06d" % ((i * 7919) % n), 1)
        s.qty("SKU%06d" % ((i * 104729) % n))


def benchmark(sizes):
    """Mỗi n: (n, ms giải pháp 1, ms giải pháp 2) của workload."""
    results = []
    for n in sizes:
        t1 = min(timeit.repeat(lambda: workload(StockV1, n), repeat=3, number=1)) * 1000
        t2 = min(timeit.repeat(lambda: workload(StockV2, n), repeat=3, number=1)) * 1000
        results.append((n, round(t1, 1), round(t2, 1)))
    return results