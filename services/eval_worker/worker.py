import json
import logging
from uuid import UUID

import pika

from common.mq import (
    EVALUATION_QUEUE,
    EVALUATION_RETRY_QUEUES,
    declare_evaluation_topology,
    get_connection,
    publish_evaluation_retry_message,
)
from services.eval_worker.evaluator import evaluate_verdict

logger = logging.getLogger(__name__)


def handle_message(channel, method, properties, body):
    """Process one evaluation job with bounded retries and manual acknowledgements."""

    try:
        payload = json.loads(body.decode("utf-8"))

        if not isinstance(payload, dict):
            raise ValueError("Evaluation message must be a JSON object.")

        verdict_id = str(UUID(str(payload["verdict_id"])))
        retry_count = int(payload.get("retry_count", 0))

        if retry_count < 0 or retry_count > len(EVALUATION_RETRY_QUEUES):
            raise ValueError("Invalid evaluation retry count.")

    except (UnicodeDecodeError, json.JSONDecodeError, KeyError, TypeError, ValueError):
        logger.exception("Discarding malformed evaluation message.")
        channel.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
        return

    try:
        created = evaluate_verdict(verdict_id)
        logger.info(
            "Evaluation job completed: verdict_id=%s, new_score=%s",
            verdict_id,
            created,
        )
        channel.basic_ack(delivery_tag=method.delivery_tag)

    except Exception:
        logger.exception(
            "Evaluation failed: verdict_id=%s, retry_count=%s",
            verdict_id,
            retry_count,
        )

        if retry_count < len(EVALUATION_RETRY_QUEUES):
            retry_queue = EVALUATION_RETRY_QUEUES[retry_count][0]
            retry_payload = {
                "verdict_id": verdict_id,
                "retry_count": retry_count + 1,
            }

            try:
                publish_evaluation_retry_message(retry_payload, retry_queue)
                channel.basic_ack(delivery_tag=method.delivery_tag)
                logger.warning(
                    "Evaluation retry scheduled: verdict_id=%s, queue=%s",
                    verdict_id,
                    retry_queue,
                )
            except Exception:
                logger.exception("Could not publish evaluation retry.")
                channel.basic_nack(
                    delivery_tag=method.delivery_tag,
                    requeue=True,
                )
        else:
            logger.error(
                "Evaluation retries exhausted; sending to DLQ: verdict_id=%s",
                verdict_id,
            )
            channel.basic_nack(
                delivery_tag=method.delivery_tag,
                requeue=False,
            )


def main():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    connection = get_connection()

    try:
        channel = connection.channel()
        declare_evaluation_topology(channel)
        channel.basic_qos(prefetch_count=1)

        channel.basic_consume(
            queue=EVALUATION_QUEUE,
            on_message_callback=handle_message,
            auto_ack=False,
        )

        logger.info("Evaluation worker listening on %s", EVALUATION_QUEUE)
        channel.start_consuming()

    finally:
        if connection.is_open:
            connection.close()


if __name__ == "__main__":
    main()
