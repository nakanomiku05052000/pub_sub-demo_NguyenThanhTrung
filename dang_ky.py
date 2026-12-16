"""Publisher: Service Đăng ký môn học.

Gửi thông báo đăng ký môn lên RabbitMQ fanout exchange.
Hỗ trợ lưu lịch sử thông báo để có thể gửi lại thông báo cũ (test idempotency).
"""

import argparse
import json
import uuid
from pathlib import Path

import pika

from config import EXCHANGE_NAME, declare_fanout_exchange, get_connection

HISTORY_FILE = Path(__file__).with_name("sent_messages.json")


def load_history() -> list[dict]:
    if not HISTORY_FILE.exists():
        return []
    return json.loads(HISTORY_FILE.read_text(encoding="utf-8"))


def save_history(history: list[dict]) -> None:
    HISTORY_FILE.write_text(
        json.dumps(history, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def publish_message(message: dict, persistent: bool = True) -> None:
    connection = get_connection()
    channel = connection.channel()
    declare_fanout_exchange(channel)

    delivery_mode = (
        pika.DeliveryMode.Persistent if persistent else pika.DeliveryMode.Transient
    )
    channel.basic_publish(
        exchange=EXCHANGE_NAME,
        routing_key="",
        body=json.dumps(message, ensure_ascii=False),
        properties=pika.BasicProperties(
            delivery_mode=delivery_mode,
            content_type="application/json",
            message_id=message["message_id"],
        ),
    )
    connection.close()
    print(f"[Đăng ký] Đã gửi thông báo: {message}")


def register_course(student_id: str, course_id: str, credits: int, persistent: bool = True) -> dict:
    message = {
        "message_id": f"MSG-{uuid.uuid4().hex[:8].upper()}",
        "student_id": student_id,
        "course_id": course_id,
        "credits": credits,
    }
    publish_message(message, persistent=persistent)

    history = load_history()
    history.append(message)
    save_history(history)
    return message


def resend_message(message_id: str | None = None, persistent: bool = True) -> None:
    history = load_history()
    if not history:
        print("[Đăng ký] Chưa có thông báo nào trong lịch sử để gửi lại.")
        return

    if message_id is None:
        target = history[-1]
    else:
        target = next((m for m in history if m["message_id"] == message_id), None)
        if target is None:
            print(f"[Đăng ký] Không tìm thấy message_id={message_id} trong lịch sử.")
            return

    print(f"[Đăng ký] Đang gửi lại thông báo cũ: {target['message_id']}")
    publish_message(target, persistent=persistent)


def interactive_mode(persistent: bool = True) -> None:
    print("=== SERVICE ĐĂNG KÝ MÔN HỌC (Publisher) ===")
    print("Lệnh:")
    print("  1. Đăng ký môn mới: <ma_sv> <ma_mon> <so_tin_chi>  (VD: SV001 IT001 3)")
    print("  2. Gửi 5 môn mẫu (test câu 3): batch")
    print("  3. Gửi lại thông báo gần nhất: resend")
    print("  4. Gửi lại theo mã: resend <message_id>")
    print("  5. Xem lịch sử: list")
    print("  6. Thoát: exit")

    while True:
        try:
            raw = input("\n> ").strip()
        except (EOFError, KeyboardInterrupt):
            break

        if not raw:
            continue
        if raw.lower() in {"exit", "quit", "q"}:
            break
        if raw.lower() == "list":
            for item in load_history():
                print(" ", item)
            continue
        if raw.lower() == "batch":
            sample_courses = [
                ("SV001", "IT001", 3),
                ("SV001", "IT002", 4),
                ("SV001", "IT003", 3),
                ("SV001", "IT004", 2),
                ("SV001", "IT005", 3),
            ]
            for sv, mon, tc in sample_courses:
                register_course(sv, mon, tc, persistent=persistent)
            continue
        if raw.lower() == "resend":
            resend_message(persistent=persistent)
            continue
        if raw.lower().startswith("resend "):
            _, msg_id = raw.split(maxsplit=1)
            resend_message(msg_id.strip(), persistent=persistent)
            continue

        parts = raw.split()
        if len(parts) != 3:
            print("Sai cú pháp. Nhập: <ma_sv> <ma_mon> <so_tin_chi>")
            continue
        student_id, course_id, credits_str = parts
        try:
            credits = int(credits_str)
        except ValueError:
            print("Số tín chỉ phải là số nguyên.")
            continue
        register_course(student_id, course_id, credits, persistent=persistent)


def main() -> None:
    parser = argparse.ArgumentParser(description="Service Đăng ký môn học (Publisher)")
    parser.add_argument("--student", help="Mã sinh viên")
    parser.add_argument("--course", help="Mã môn học")
    parser.add_argument("--credits", type=int, help="Số tín chỉ")
    parser.add_argument("--resend", nargs="?", const="__LAST__", help="Gửi lại thông báo cũ (mặc định: gần nhất)")
    parser.add_argument("--batch", action="store_true", help="Gửi nhanh 5 môn mẫu")
    parser.add_argument("--transient", action="store_true", help="Gửi message không persistent")
    args = parser.parse_args()

    persistent = not args.transient

    if args.batch:
        for i in range(1, 6):
            register_course("SV001", f"IT00{i}", 3, persistent=persistent)
    elif args.resend is not None:
        msg_id = None if args.resend == "__LAST__" else args.resend
        resend_message(msg_id, persistent=persistent)
    elif args.student and args.course and args.credits is not None:
        register_course(args.student, args.course, args.credits, persistent=persistent)
    else:
        interactive_mode(persistent=persistent)


if __name__ == "__main__":
    main()
