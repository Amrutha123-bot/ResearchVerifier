
"""Research Verifier command-line interface."""
import argparse
import json
import sys
from pathlib import Path

# Make the project root importable when this file is run directly.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

def index_command(args):
    from common.database import SessionLocal, init_db
    from services.ingest_worker.indexer import index_pdf

    init_db()
    db = SessionLocal()
    try:
        result = index_pdf(args.pdf, db)
        print(json.dumps(result, indent=2, default=str))
    finally:
        db.close()


def search_command(args):
    from common.retrieval import semantic_search

    results = semantic_search(
        query=args.query,
        limit=args.limit,
        document_id=args.document_id,
    )

    if not results:
        print("No matching passages found.")
        return

    for number, result in enumerate(results, start=1):
        print(f"\n--- Result {number} | Score: {result['score']:.4f} ---")
        print(f"Document: {result['document_id']}")
        print(f"Page: {result['page']} | Chunk: {result['chunk_index']}")
        print(result["text"])


def main():
    parser = argparse.ArgumentParser(
        description="Research Verifier CLI"
    )
    commands = parser.add_subparsers(dest="command", required=True)

    index_parser = commands.add_parser("index", help="Index a PDF")
    index_parser.add_argument("pdf", help="Path to PDF file")
    index_parser.set_defaults(func=index_command)

    search_parser = commands.add_parser("search", help="Search indexed PDFs")
    search_parser.add_argument("query", help="Natural-language search query")
    search_parser.add_argument("--limit", type=int, default=5)
    search_parser.add_argument("--document-id", default=None)
    search_parser.set_defaults(func=search_command)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
