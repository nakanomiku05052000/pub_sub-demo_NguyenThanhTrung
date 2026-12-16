"""Subscriber 4 (Câu 4): Service Thống kê sĩ số từng môn.

Thêm mới hoàn toàn độc lập, chỉ cần bind một queue mới vào `dang_ky_exchange`
mà KHÔNG cần sửa bất kỳ dòng code nào ở `dang_ky.py`.
"""

from collections import Counter

from config import start_subscriber


class CourseStatsState:
    def __init__(self) -> None:
        self.counts: Counter[str] = Counter()

    def handle_message(self, data: dict) -> None:
        course_id = data["course_id"]
        self.counts[course_id] += 1
        print(
            f"[Thống kê sĩ số] Môn {course_id}: {self.counts[course_id]} SV "
            f"| Toàn bộ: {dict(self.counts)} [msg_id={data['message_id']}]"
        )


def main() -> None:
    state = CourseStatsState()
    start_subscriber(
        service_name="Thống kê sĩ số",
        default_queue="thong_ke_queue",
        on_message=state.handle_message,
    )


if __name__ == "__main__":
    main()
