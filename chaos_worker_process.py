import os
import sys
import time
import json
import uuid
import tempfile
import subprocess
from pathlib import Path
from datetime import timedelta

from sqlalchemy.engine import make_url

os.environ["POSTGRES_URL"] = make_url(
    os.environ["TEST_POSTGRES_URL"]
).set(database="verifier_chaos").render_as_string(hide_password=False)

from sqlalchemy import text
from common.database import SessionLocal
from common.models import Document
from common.mq import get_connection
from services.ingest_worker import worker
from services.ingest_worker.errors import ActiveLeaseError

DOC_ID = uuid.UUID("211a539e-6fff-4bad-98f7-6fb7dcaa1f9b")
PDF = Path("data/uploads") / f"chaos_test_{DOC_ID}.pdf"
PDF = PDF.resolve()


def child(queue, marker):
    connection = get_connection()
    channel = connection.channel()
    method, _, body = channel.basic_get(queue, auto_ack=False)

    if method is None:
        raise RuntimeError("No test message received")

    def pause_indexing(*args, **kwargs):
        Path(marker).write_text("lease acquired")
        while True:
            time.sleep(1)

    worker.index_pdf = pause_indexing
    worker.process_job(body)


def main():
    queue = "chaos_test_" + uuid.uuid4().hex
    payload = json.dumps({
        "document_id": str(DOC_ID),
        "file_path": str(PDF),
    }).encode()

    connection = get_connection()
    channel = connection.channel()
    process = None

    with tempfile.TemporaryDirectory() as temp:
        marker = Path(temp) / "claimed"

        try:
            channel.queue_declare(queue=queue, durable=True)
            channel.confirm_delivery()
            channel.basic_publish(
                exchange="",
                routing_key=queue,
                body=payload,
                mandatory=True,
            )

            process = subprocess.Popen([
                sys.executable, __file__,
                "--child", queue, str(marker)
            ])

            deadline = time.monotonic() + 30
            while not marker.exists():
                if process.poll() is not None:
                    raise RuntimeError("Child exited early")
                if time.monotonic() > deadline:
                    raise TimeoutError("Worker claim timed out")
                time.sleep(0.2)

            print("1. Worker acquired lease.", flush=True)

            process.kill()
            process.wait(timeout=10)
            print("2. Worker forcibly terminated.", flush=True)

            deadline = time.monotonic() + 15
            while True:
                method, _, body = channel.basic_get(
                    queue, auto_ack=False
                )
                if method is not None:
                    break
                if time.monotonic() > deadline:
                    raise TimeoutError("Redelivery timed out")
                time.sleep(0.2)

            assert method.redelivered
            assert body == payload
            print("3. RabbitMQ redelivered message.", flush=True)

            try:
                worker.process_job(body)
            except ActiveLeaseError:
                print("4. Active lease correctly protected.")
            else:
                raise AssertionError("Active lease not protected")

            with SessionLocal() as db:
                db.execute(text("""
                    UPDATE documents
                    SET processing_lease_expires_at =
                        clock_timestamp() - interval '1 second'
                    WHERE id = :id AND status = 'indexing'
                """), {"id": DOC_ID})
                db.commit()

            print("5. Test lease expired.", flush=True)

            # Stub indexing to isolate worker recovery logic.
            worker.index_pdf = lambda *a, **kw: None
            worker.process_job(body)

            with SessionLocal() as db:
                doc = db.get(Document, DOC_ID)
                assert doc.status == "indexed"
                assert doc.processing_attempts == 2
                assert doc.processing_owner is None
                assert doc.processing_lease_expires_at is None

                print("6. Recovery status:", doc.status)
                print("7. Processing attempts:", doc.processing_attempts)

            channel.basic_ack(method.delivery_tag)
            print("PASS: Worker crash recovery verified.")

        finally:
            if process is not None and process.poll() is None:
                process.kill()
                process.wait(timeout=10)

            if connection.is_open:
                if channel.is_open:
                    channel.queue_delete(queue=queue)
                connection.close()


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--child":
        child(sys.argv[2], sys.argv[3])
    else:
        main()
