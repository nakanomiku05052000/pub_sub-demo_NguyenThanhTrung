"""Subscriber 2: Service Học phí.

Cộng (số tín chỉ * đơn giá) và in tổng tiền.
Hỗ trợ chế độ --idempotent để chống cộng trùng khi nhận 1 message_id nhiều lần (câu 5).
"""

import argparse
import json
from pathlib import Path

from config import start_subscriber

UNIT_PRICE = 500_000  # 500,000 VNĐ / tín chỉ
STATE_FILE = Path(__file__).with_name("hoc_phi_state.json")


class HocPhiState:
    def __init__(self, idempotent: bool) -> None:
        self.idempotent = idempotent
        self.total_fee = 0
        self.processed_ids: set[str] = set()
        if STATE_FILE.exists():
            saved = json.loads(STATE_FILE.read_text(encoding="utf-8"))
            self.total_fee = saved.get("total_fee", 0)
            self.processed_ids = set(saved.get("processed_ids", []))

    def save(self) -> None:
        STATE_FILE.write_text(
            json.dumps(
                {
                    "total_fee": self.total_fee,
                    "processed_ids": sorted(self.processed_ids),
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )

    def handle_message(self, data: dict) -> None:
        msg_id = data["message_id"]
        if self.idempotent and msg_id in self.processed_ids:
            print(
                f"[Học phí] Bỏ qua thông báo trùng {msg_id} "
                f"(môn {data['course_id']}). Tổng tiền giữ nguyên: {self.total_fee:,} VNĐ"
            )
            return

        fee = data["credits"] * UNIT_PRICE
        self.total_fee += fee
        self.processed_ids.add(msg_id)
        self.save()

        print(
            f"[Học phí] SV {data['student_id']} - Môn {data['course_id']} "
            f"({data['credits']} TC × {UNIT_PRICE:,} = {fee:,} VNĐ) "
            f"=> Tổng tiền: {self.total_fee:,} VNĐ [msg_id={msg_id}]"
        )


def main() -> None:
    parser = argparse.ArgumentParser(description="Service Học phí (Subscriber)")
    parser.add_argument("--shared-queue", action="store_true", help="Dùng chung 1 queue (test câu 2)")
    parser.add_argument("--temp-queue", action="store_true", help="Dùng queue tạm (test câu 3 - mất message)")
    parser.add_argument(
        "--idempotent",
        action="store_true",
        help="Bật kiểm tra trùng message_id để không cộng 2 lần (câu 5)",
    )
    parser.add_argument("--reset", action="store_true", help="Xóa trạng thái tổng tiền cũ trước khi chạy")
    args = parser.parse_args()

    if args.reset and STATE_FILE.exists():
        STATE_FILE.unlink()
        print("[Học phí] Đã reset tổng tiền về 0.")

    state = HocPhiState(idempotent=args.idempotent)
    start_subscriber(
        service_name="Học phí",
        default_queue="hoc_phi_queue",
        on_message=state.handle_message,
        shared_queue=args.shared_queue,
        temp_queue=args.temp_queue,
    )


if __name__ == "__main__":
    main()
