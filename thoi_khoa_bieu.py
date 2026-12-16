"""Subscriber 3: Service Thời khóa biểu.

Thêm môn vào danh sách của sinh viên và in toàn bộ danh sách môn.
"""

import argparse

from config import start_subscriber


class TimetableState:
    def __init__(self) -> None:
        self.courses: list[str] = []

    def handle_message(self, data: dict) -> None:
        entry = f"{data['course_id']} ({data['credits']} TC)"
        self.courses.append(entry)
        print(
            f"[Thời khóa biểu] Đã thêm môn {data['course_id']} cho SV {data['student_id']} "
            f"[msg_id={data['message_id']}]. Danh sách môn hiện tại: {self.courses}"
        )


def main() -> None:
    parser = argparse.ArgumentParser(description="Service Thời khóa biểu (Subscriber)")
    parser.add_argument("--shared-queue", action="store_true", help="Dùng chung 1 queue (test câu 2)")
    parser.add_argument("--temp-queue", action="store_true", help="Dùng queue tạm (mất message khi tắt)")
    args = parser.parse_args()

    state = TimetableState()
    start_subscriber(
        service_name="Thời khóa biểu",
        default_queue="tkb_queue",
        on_message=state.handle_message,
        shared_queue=args.shared_queue,
        temp_queue=args.temp_queue,
    )


if __name__ == "__main__":
    main()
