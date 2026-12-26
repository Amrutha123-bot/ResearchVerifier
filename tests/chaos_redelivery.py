import uuid
import pika

from common.mq import get_connection


def main():
    queue = f"chaos_test_{uuid.uuid4().hex}"
    publisher = get_connection()

    try:
        channel = publisher.channel()
        channel.queue_declare(queue=queue, durable=True)

        channel.basic_publish(
            exchange="",
            routing_key=queue,
            body=b"crash-test",
        )

        worker = get_connection()
        worker_channel = worker.channel()

        method, _, body = worker_channel.basic_get(
            queue=queue,
            auto_ack=False,
        )

        assert method is not None
        print("1. Worker received message.")

        # Simulate connection loss without ACK.
        worker.close()
        print("2. Worker disconnected without ACK.")

        method, _, body = channel.basic_get(
            queue=queue,
            auto_ack=False,
        )

        assert method is not None
        assert method.redelivered
        assert body == b"crash-test"

        channel.basic_ack(method.delivery_tag)
        print("3. Message redelivered and acknowledged.")
        print("PASS: RabbitMQ redelivery verified.")

    finally:
        if publisher.is_open:
            channel.queue_delete(queue=queue)
            publisher.close()


if __name__ == "__main__":
    main()