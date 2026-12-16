"""Shared RabbitMQ configuration helpers for the Pub/Sub lab."""

import json
from typing import Callable

import pika

RABBITMQ_HOST = "localhost"
EXCHANGE_NAME = "dang_ky_exchange"
SHARED_QUEUE_NAME = "shared_dang_ky_queue"


def get_connection(host: str = RABBITMQ_HOST) -> pika.BlockingConnection:
    """Create a blocking connection to RabbitMQ."""
    return pika.BlockingConnection(pika.ConnectionParameters(host=host))


def declare_fanout_exchange(channel: pika.adapters.blocking_connection.BlockingChannel) -> None:
    """Declare the durable fanout exchange used by the registration publisher."""
    channel.exchange_declare(
        exchange=EXCHANGE_NAME,
        exchange_type="fanout",
        durable=True,
    )


def start_subscriber(
    service_name: str,
    default_queue: str,
    on_message: Callable[[dict], None],
    *,
    shared_queue: bool = False,
    temp_queue: bool = False,
) -> None:
    """Connect to RabbitMQ, bind a queue to the fanout exchange, and consume messages."""
    connection = get_connection()
    channel = connection.channel()
    declare_fanout_exchange(channel)

    if shared_queue:
        queue_name = SHARED_QUEUE_NAME
        channel.queue_declare(queue=queue_name, durable=True)
    elif temp_queue:
        # Queue tạm thời (exclusive/auto-delete): tắt chương trình là queue bị xóa
        result = channel.queue_declare(queue="", exclusive=True)
        queue_name = result.method.queue
    else:
        # Queue bền vững (durable) có tên cố định: giữ message kể cả khi subscriber tắt
        queue_name = default_queue
        channel.queue_declare(queue=queue_name, durable=True)

    channel.queue_bind(exchange=EXCHANGE_NAME, queue=queue_name)
    channel.basic_qos(prefetch_count=1)

    def _callback(ch, method, properties, body):
        try:
            data = json.loads(body.decode("utf-8"))
            on_message(data)
            ch.basic_ack(delivery_tag=method.delivery_tag)
        except Exception as exc:
            print(f"[{service_name}] Lỗi xử lý message: {exc}")
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)

    print(
        f"[{service_name}] Đang chờ thông báo trên queue='{queue_name}' "
        f"(temp={temp_queue}, shared={shared_queue})... Nhấn Ctrl+C để thoát."
    )
    channel.basic_consume(queue=queue_name, on_message_callback=_callback, auto_ack=False)
    try:
        channel.start_consuming()
    except KeyboardInterrupt:
        print(f"\n[{service_name}] Đã dừng.")
        channel.stop_consuming()
    finally:
        if connection.is_open:
            connection.close()
