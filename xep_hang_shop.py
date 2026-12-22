"""Bảng xếp hạng shop theo điểm đánh giá trên Lazada."""


def normalize(code):
    """Có sẵn. Bỏ khoảng trắng hai đầu, đổi sang chữ hoa."""
    return code.strip().upper()


def is_valid_code(code):
    """Có sẵn. Mã shop hợp lệ: SL và đúng 3 chữ số, ví dụ SL101."""
    return len(code) == 5 and code[:2] == "SL" and code[2:].isdigit()


class SellerRanking:
    def __init__(self):
        self._ranking = []
        self._scores = {}

    @staticmethod
    def _is_valid_rating(rating):
        return isinstance(rating, (int, float)) and not isinstance(rating, bool) and 0 <= rating <= 5

    @staticmethod
    def _comes_before(a, b):
        return a[1] > b[1] or (a[1] == b[1] and a[0] < b[0])

    def _insert_sorted(self, item):
        """Chèn item vào _ranking đang có thứ tự bằng một lượt dịch kiểu Insertion sort."""
        self._ranking.append(item)
        i = len(self._ranking) - 1
        while i > 0 and self._comes_before(self._ranking[i], self._ranking[i - 1]):
            self._ranking[i], self._ranking[i - 1] = self._ranking[i - 1], self._ranking[i]
            i -= 1

    def add(self, code, rating):
        """Thêm shop mới với điểm rating (0 đến 5); trả về thông báo."""
        norm = normalize(code)
        if not is_valid_code(norm):
            return f"Mã không hợp lệ: {norm}"
        if not self._is_valid_rating(rating):
            return f"Điểm không hợp lệ: {rating}"
        if norm in self._scores:
            return f"Shop đã có: {norm}"
        self._scores[norm] = rating
        self._insert_sorted((norm, rating))
        return f"Đã thêm {norm}: {rating} sao"

    def update(self, code, rating):
        """Đổi điểm của shop đã có, giữ bảng đúng thứ tự; trả về thông báo."""
        norm = normalize(code)
        if not self._is_valid_rating(rating):
            return f"Điểm không hợp lệ: {rating}"
        if norm not in self._scores:
            return f"Không có shop {norm}"
        old_rating = self._scores[norm]
        self._scores[norm] = rating
        # Bỏ shop khỏi vị trí cũ trước khi chèn lại để không trùng và giữ thứ tự.
        idx = 0
        while idx < len(self._ranking) and self._ranking[idx][0] != norm:
            idx += 1
        for i in range(idx, len(self._ranking) - 1):
            self._ranking[i] = self._ranking[i + 1]
        self._ranking.pop()
        self._insert_sorted((norm, rating))
        return f"Đã cập nhật {norm}: {old_rating} -> {rating} sao"

    def top(self, k):
        """List k dòng đầu bảng dạng "1. SL103 4.9 sao"; k <= 0 trả về []."""
        if k <= 0:
            return []
        return [f"{i + 1}. {c} {r} sao" for i, (c, r) in enumerate(self._ranking[:k])]

    def rank_of(self, code):
        """Thông báo hạng của shop dạng "SL103 đứng thứ 2/4"."""
        norm = normalize(code)
        if norm not in self._scores:
            return f"Không có shop {norm}"
        total = len(self._ranking)
        for i, (c, _) in enumerate(self._ranking):
            if c == norm:
                return f"{norm} đứng thứ {i + 1}/{total}"
        return f"Không có shop {norm}"


if __name__ == "__main__":
    ranking = SellerRanking()
    for code, rating in (("SL101", 4.6), ("SL102", 4.9), (" sl103 ", 4.6), ("SL1A4", 4.0),
                         ("SL104", 5.3), ("SL101", 3.0), ("SL105", 3.8)):
        print(ranking.add(code, rating))
    print("\n".join(ranking.top(3)))
    print(ranking.update("SL105", 4.95))
    print(ranking.update("SL999", 4.0))
    print(ranking.rank_of("sl103"), "|", ranking.rank_of("SL105"))
    print(ranking.top(0), len(ranking.top(10)))
