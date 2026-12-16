"""Subscriber 1: Service Email.

Nhận sự kiện đăng ký môn và in thông báo đã gửi email cho sinh viên.
"""

import argparse

from config import start_subscriber


def handle_message(data: dict) -> None:
    print(
        f"[Email] Đã gửi email cho SV {data['student_id']} "
        f"xác nhận đăng ký môn {data['course_id']} ({data['credits']} tín chỉ) "
        f"[msg_id={data['message_id']}]"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Service Email (Subscriber)")
    parser.add_argument("--shared-queue", action="store_true", help="Dùng chung 1 queue (test câu 2)")
    parser.add_argument("--temp-queue", action="store_true", help="Dùng queue tạm (mất message khi tắt)")
    args = parser.parse_args()

    start_subscriber(
        service_name="Email",
        default_queue="email_queue",
        on_message=handle_message,
        shared_queue=args.shared_queue,
        temp_queue=args.temp_queue,
    )


if __name__ == "__main__":
    main()
