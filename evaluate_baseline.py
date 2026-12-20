import csv
import time
from pathlib import Path
from collections import Counter

from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    precision_recall_fscore_support,
)

from common.database import SessionLocal
from common.models import Document
from services.agent_service.verification import verify_claim


DATASET = Path("data/golden_set.csv")
OUTPUT_DIR = Path("results")
OUTPUT_CSV = OUTPUT_DIR / "baseline_document_only.csv"
OUTPUT_SUMMARY = OUTPUT_DIR / "baseline_summary.txt"

LABEL_MAP = {
    "SUPPORTED": "supported",
    "REFUTED": "refuted",
    "NOT_ENOUGH_INFORMATION": "not_enough_info",
}

CLASSES = ["supported", "refuted", "not_enough_info"]
METRIC_LABELS = CLASSES + ["ERROR"]


def main():
    if not DATASET.exists():
        raise FileNotFoundError(f"Dataset not found: {DATASET}")

    with DATASET.open("r", encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))

    if not rows:
        raise ValueError("The golden dataset is empty.")

    required = {"id", "claim", "expected_verdict", "source_document", "pdf_page"}
    missing = required - set(rows[0].keys())
    if missing:
        raise ValueError(f"Missing CSV columns: {sorted(missing)}")

    filenames = {row["source_document"].strip() for row in rows}
    if len(filenames) != 1:
        raise ValueError(f"Expected one source PDF, found: {filenames}")

    filename = filenames.pop()

    db = SessionLocal()
    try:
        documents = (
            db.query(Document)
            .filter(
                Document.filename == filename,
                Document.status == "indexed",
            )
            .all()
        )

        if len(documents) != 1:
            raise RuntimeError(
                f"Expected exactly one indexed {filename}; found {len(documents)}."
            )

        document_id = str(documents[0].id)
        print(f"Source PDF: {filename}")
        print(f"Document ID: {document_id}")
        print(f"Claims to evaluate: {len(rows)}")
    finally:
        db.close()

    results = []

    for index, row in enumerate(rows, start=1):
        claim_id = row["id"].strip()
        claim = row["claim"].strip()
        expected_raw = row["expected_verdict"].strip().upper()

        if expected_raw not in LABEL_MAP:
            raise ValueError(
                f"Unknown expected verdict for {claim_id}: {expected_raw}"
            )

        expected = LABEL_MAP[expected_raw]
        started = time.perf_counter()

        prediction = "ERROR"
        explanation = ""
        confidence = ""
        evidence_count = 0
        retrieved_pages = []
        error_message = ""

        try:
            result = verify_claim(
                claim=claim,
                limit=5,
                document_id=document_id,
            )

            prediction = result["verdict"]
            if prediction not in CLASSES:
                raise ValueError(f"Unexpected prediction: {prediction}")

            explanation = result.get("explanation", "")
            confidence_value = result.get("confidence")
            confidence = (
                "" if confidence_value is None else confidence_value
            )

            evidence = result.get("evidence", [])
            evidence_count = len(evidence)

            retrieved_pages = sorted({
                str(item["page"])
                for item in evidence
                if item.get("page") is not None
            })

        except Exception as exc:
            error_message = f"{type(exc).__name__}: {exc}"

        elapsed_ms = round((time.perf_counter() - started) * 1000, 2)

        expected_page = row["pdf_page"].strip()
        page_found = expected_page in retrieved_pages

        results.append({
            "id": claim_id,
            "claim": claim,
            "expected": expected,
            "predicted": prediction,
            "correct": prediction == expected,
            "confidence": confidence,
            "elapsed_ms": elapsed_ms,
            "evidence_count": evidence_count,
            "expected_page": expected_page,
            "retrieved_pages": ";".join(retrieved_pages),
            "expected_page_retrieved": page_found,
            "explanation": explanation,
            "error": error_message,
        })

        status = "PASS" if prediction == expected else "MISMATCH"
        if prediction == "ERROR":
            status = "ERROR"

        print(
            f"[{index}/{len(rows)}] {claim_id}: "
            f"{status} | expected={expected} | predicted={prediction} "
            f"| {elapsed_ms} ms"
        )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with OUTPUT_CSV.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(results[0].keys()))
        writer.writeheader()
        writer.writerows(results)

    y_true = [item["expected"] for item in results]
    y_pred = [item["predicted"] for item in results]

    accuracy = accuracy_score(y_true, y_pred)

    precision, recall, f1, support = precision_recall_fscore_support(
        y_true,
        y_pred,
        labels=CLASSES,
        zero_division=0,
    )

    macro_f1 = sum(f1) / len(f1)
    matrix = confusion_matrix(
        y_true,
        y_pred,
        labels=METRIC_LABELS,
    )

    correct = sum(item["correct"] for item in results)
    errors = sum(item["predicted"] == "ERROR" for item in results)
    page_hits = sum(item["expected_page_retrieved"] for item in results)
    latencies = [item["elapsed_ms"] for item in results]

    summary = [
        "DOCUMENT-ONLY BASELINE EVALUATION",
        "==================================",
        f"Dataset: {DATASET}",
        f"Source document: {filename}",
        f"Total claims: {len(results)}",
        f"Correct predictions: {correct}",
        f"Failed predictions: {errors}",
        f"Accuracy: {accuracy:.4f} ({accuracy * 100:.2f}%)",
        f"Macro-F1: {macro_f1:.4f}",
        f"Mean latency: {sum(latencies) / len(latencies):.2f} ms",
        f"Expected-page retrieval hits: {page_hits}/{len(results)}",
        "",
        "PER-CLASS METRICS",
        "-----------------",
    ]

    for label, p, r, score, count in zip(
        CLASSES, precision, recall, f1, support
    ):
        summary.append(
            f"{label}: precision={p:.4f}, recall={r:.4f}, "
            f"f1={score:.4f}, support={count}"
        )

    summary.extend([
        "",
        "CONFUSION MATRIX",
        "----------------",
        f"Label order: {METRIC_LABELS}",
        str(matrix),
        "",
        "Prediction counts:",
        str(dict(Counter(y_pred))),
        "",
        "Latency values are end-to-end per-claim measurements.",
        "ERROR predictions count as incorrect for accuracy.",
        "Expected-page hits measure retrieval presence, not answer correctness.",
    ])

    report = "\n".join(summary)

    OUTPUT_SUMMARY.write_text(report, encoding="utf-8")

    print("\n" + report)
    print(f"\nDetailed results saved to: {OUTPUT_CSV}")
    print(f"Summary saved to: {OUTPUT_SUMMARY}")


if __name__ == "__main__":
    main()
