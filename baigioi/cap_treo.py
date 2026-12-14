"""Nghiệp vụ hàng chờ lên cáp treo Vinpearl có sức chứa giới hạn.

Khu chờ chứa tối đa capacity khách; khách đến trước lên cabin trước, mỗi cabin chở CABIN khách.
Hai cách cài cùng giao diện: QueueV1, QueueV2. Không dùng collections.deque.
"""
import timeit

CABIN = 6
FULL_MESSAGE = "Hàng chờ đã đầy"


class QueueV1:
    """Giải pháp 1. Hàng đợi có sức chứa capacity. enqueue khi đầy báo ValueError(FULL_MESSAGE); dequeue, peek khi rỗng
    báo IndexError("hàng đợi rỗng"); items() trả list từ đầu hàng tới cuối hàng (không làm đổi hàng đợi)."""

    def __init__(self, capacity):
        """Hàng đợi rỗng có sức chứa capacity (giữ trong thuộc tính capacity)."""
        self.capacity = capacity
        self._items = []

    def enqueue(self, value):
        """Thêm vào cuối hàng."""
        if len(self._items) >= self.capacity:
            raise ValueError(FULL_MESSAGE)
        self._items.append(value)

    def dequeue(self):
        """Lấy đầu hàng."""
        if not self._items:
            raise IndexError("hàng đợi rỗng")
        return self._items.pop(0)

    def peek(self):
        """Xem đầu hàng."""
        if not self._items:
            raise IndexError("hàng đợi rỗng")
        return self._items[0]

    def size(self):
        """Số phần tử."""
        return len(self._items)

    def is_full(self):
        """True nếu đã đủ capacity."""
        return len(self._items) >= self.capacity

    def items(self):
        """List từ đầu tới cuối hàng."""
        return list(self._items)


class QueueV2:
    """Giải pháp 2: cùng giao diện, cùng kết quả, cách làm khác, mọi thao tác trừ items() là O(1): khu chờ 100.000 chỗ,
    200.000 lượt thêm và 200.000 lượt lấy trong 1 giây. Chỉ tạo list lưu trữ một lần trong __init__; sau đó không append,
    pop, insert, del, cắt lát trên list đó."""

    def __init__(self, capacity):
        """Hàng đợi rỗng có sức chứa capacity (giữ trong thuộc tính capacity)."""
        self.capacity = capacity
        self._storage = [None] * capacity
        self._head = 0
        self._tail = 0
        self._count = 0

    def enqueue(self, value):
        """Thêm vào cuối hàng."""
        if self._count >= self.capacity:
            raise ValueError(FULL_MESSAGE)
        self._storage[self._tail] = value
        self._tail = (self._tail + 1) % self.capacity
        self._count += 1

    def dequeue(self):
        """Lấy đầu hàng."""
        if self._count == 0:
            raise IndexError("hàng đợi rỗng")
        value = self._storage[self._head]
        self._head = (self._head + 1) % self.capacity
        self._count -= 1
        return value

    def peek(self):
        """Xem đầu hàng."""
        if self._count == 0:
            raise IndexError("hàng đợi rỗng")
        return self._storage[self._head]

    def size(self):
        """Số phần tử."""
        return self._count

    def is_full(self):
        """True nếu đã đủ capacity."""
        return self._count >= self.capacity

    def items(self):
        """List từ đầu tới cuối hàng."""
        result = []
        index = self._head
        for _ in range(self._count):
            result.append(self._storage[index])
            index = (index + 1) % self.capacity
        return result


class Station:
    """Có sẵn. Ga cáp treo: hàng chờ queue và số vé đã cấp."""

    def __init__(self, queue):
        self.queue = queue
        self.issued = 0


def join(station, n_text):
    """n khách (1 đến 10) cùng xếp hàng, cấp vé "CT" + 4 chữ số. Sai báo ValueError("Số khách phải từ 1 đến 10");
    không đủ chỗ cho cả nhóm báo ValueError("Hàng chờ chỉ còn <r> chỗ") và không thêm ai. Trả về list vé."""
    try:
        count = int(str(n_text).strip())
    except (TypeError, ValueError):
        raise ValueError("Số khách phải từ 1 đến 10")
    if count < 1 or count > 10:
        raise ValueError("Số khách phải từ 1 đến 10")
    remaining = station.queue.capacity - station.queue.size()
    if count > remaining:
        raise ValueError(f"Hàng chờ chỉ còn {remaining} chỗ")
    tickets = []
    for _ in range(count):
        station.issued += 1
        code = f"CT{station.issued:04d}"
        station.queue.enqueue(code)
        tickets.append(code)
    return tickets


def board(station):
    """Một cabin rời ga: lấy tối đa CABIN khách đầu hàng, trả về list vé. Hàng trống báo ValueError("Không có khách đang chờ")."""
    if station.queue.size() == 0:
        raise ValueError("Không có khách đang chờ")
    tickets = []
    for _ in range(min(CABIN, station.queue.size())):
        tickets.append(station.queue.dequeue())
    return tickets


def switch(station, cls):
    """Chuyển ga sang hàng chờ lớp cls (cùng capacity), giữ nguyên khách và thứ tự. Trả về hàng chờ mới."""
    current_items = station.queue.items()
    station.queue = cls(station.queue.capacity)
    for value in current_items:
        station.queue.enqueue(value)
    return station.queue


def make_station(cls=QueueV1):
    """Có sẵn. Ga mẫu: sức chứa 12, đã có 8 khách."""
    station = Station(cls(12))
    join(station, "5")
    join(station, "3")
    return station


def workload(cls, n):
    """Có sẵn. Hàng chờ n chỗ: thêm đầy, lấy hết, làm hai vòng."""
    queue = cls(n)
    for _ in range(2):
        for k in range(n):
            queue.enqueue(k)
        while queue.size() > 0:
            queue.dequeue()


def benchmark(sizes):
    """Với từng n: đo (ms) workload trên QueueV1 và QueueV2. Trả về list bộ (n, ms 1, ms 2)."""
    rows = []
    for n in sizes:
        ms_v1 = timeit.timeit(lambda: workload(QueueV1, n), number=1) * 1000
        ms_v2 = timeit.timeit(lambda: workload(QueueV2, n), number=1) * 1000
        rows.append((n, ms_v1, ms_v2))
    return rows
