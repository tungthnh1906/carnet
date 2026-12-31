"""Mô phỏng mạng ô tô kết nối: 4 nút và 5 phương pháp tìm kiếm."""
import hashlib

NODES = [3, 9, 17, 25]
M = 5  # không gian khóa Chord: 0..31
DOMAINS = {"D1": [3, 9], "D2": [17, 25]}


def chord_key(car_id):
    return int(hashlib.sha1(car_id.encode()).hexdigest(), 16) % (2 ** M)


def successor(key):
    return next((n for n in NODES if n >= key), NODES[0])


def domain_of(node):
    return next(d for d, ns in DOMAINS.items() if node in ns)


class Network:
    def __init__(self):
        self.reset()

    def reset(self):
        self.cars = {}
        for i, node in enumerate(NODES, 1):
            self.add(f"XE0{i}", node)

    def address(self, node, car_id):
        return f"10.0.{node}.{int(hashlib.md5(car_id.encode()).hexdigest(), 16) % 254 + 1}"

    def add(self, car_id, node):
        if not car_id or car_id in self.cars:
            raise ValueError("Mã xe trống hoặc đã tồn tại")
        self._check(node)
        self.cars[car_id] = {"node": node, "home": node, "forward": {}, "path": [node]}

    def remove(self, car_id):
        self._car(car_id)
        del self.cars[car_id]

    def move(self, car_id, node):
        car = self._car(car_id)
        self._check(node)
        if node == car["node"]:
            raise ValueError("Xe đang ở nút này rồi")
        car["forward"][car["node"]] = node   # con trỏ để lại ở nút cũ
        car["forward"].pop(node, None)       # cắt vòng lặp khi quay lại
        car["node"] = node                   # home, Chord, thư mục đọc giá trị mới
        car["path"].append(node)

    def _car(self, car_id):
        if car_id not in self.cars:
            raise ValueError("Không tìm thấy xe")
        return self.cars[car_id]

    def _check(self, node):
        if node not in NODES:
            raise ValueError("Nút không hợp lệ")

    def state(self):
        return [{"id": cid, "node": c["node"], "home": c["home"], "path": c["path"],
                 "key": chord_key(cid), "owner": successor(chord_key(cid)),
                 "address": self.address(c["node"], cid)}
                for cid, c in self.cars.items()]

    # ---------- Tìm kiếm ----------
    def search(self, car_id, start, group):
        car = self._car(car_id)
        self._check(start)
        results = [self._cast("Broadcast", car, start, NODES),
                   self._cast("Multicast", car, start, group or DOMAINS[domain_of(start)]),
                   self._forwarding(car, start),
                   self._home(car, start),
                   self._chord(car_id, car, start),
                   self._hier(car, start)]
        for r in results:
            r["address"] = self.address(car["node"], car_id)
        return results

    @staticmethod
    def _result(name, start, visited, steps):
        # đếm số nút khác nhau phải liên hệ, không tính nút đang hỏi
        contacted = [n for n in dict.fromkeys(visited) if n != start]
        return {"method": name, "steps": steps, "contacted": contacted, "count": len(contacted)}

    def _cast(self, name, car, start, group):
        here = car["node"]
        if here == start:
            return self._result(name, start, [], [f"Xe ở ngay nút {start}"])
        targets = [n for n in group if n != start]
        steps = [f"Nút {start} gửi yêu cầu đến {targets}"]
        if here not in targets:
            rest = [n for n in NODES if n != start and n not in targets]
            steps.append(f"Nhóm không có xe → mở rộng đến {rest}")
            targets += rest
        steps.append(f"Nút {here} trả lời địa chỉ")
        return self._result(name, start, targets, steps)

    def _forwarding(self, car, start):
        cur = car["home"]
        visited = [cur]
        steps = [f"Nút {start} bắt đầu từ nút đăng ký ban đầu {cur}"]
        while cur != car["node"]:
            nxt = car["forward"][cur]
            steps.append(f"Nút {cur} chuyển tiếp → {nxt}")
            visited.append(nxt)
            cur = nxt
        steps.append(f"Tìm thấy xe tại nút {cur}")
        return self._result("Forwarding Pointers", start, visited, steps)

    def _home(self, car, start):
        home, here = car["home"], car["node"]
        return self._result("Home-based", start, [home, here], [
            f"Nút {start} hỏi nút gốc {home}",
            f"Nút gốc trả về vị trí hiện tại: nút {here}",
            f"Liên hệ xe tại nút {here}"])

    def _chord(self, car_id, car, start):
        key = chord_key(car_id)
        owner = successor(key)
        cur, visited = start, []
        steps = [f"hash({car_id}) = {key}, nút quản lý = successor({key}) = {owner}"]
        while cur != owner:
            nxt = NODES[(NODES.index(cur) + 1) % len(NODES)]
            steps.append(f"Nút {cur} chuyển đến successor {nxt}")
            visited.append(nxt)
            cur = nxt
        steps.append(f"Nút {owner} cho biết xe ở nút {car['node']}")
        visited.append(car["node"])
        return self._result("DHT – Chord", start, visited, steps)

    def _hier(self, car, start):
        here = car["node"]
        if here == start:
            return self._result("Hierarchical", start, [], [f"Xe ở ngay nút {start}"])
        d_start, d_here = domain_of(start), domain_of(here)
        route = [d_start] if d_start == d_here else [d_start, "Root", d_here]
        route.append(here)
        steps = [f"Đi theo cây thư mục: {start} → " + " → ".join(map(str, route))]
        return self._result("Hierarchical", start, route, steps)
