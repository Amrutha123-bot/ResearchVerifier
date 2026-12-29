
"""End-to-end MCP stdio protocol validation."""
import os
import asyncio
import sys
from pathlib import Path

import pytest
from mcp import ClientSession
from mcp.client.stdio import stdio_client, StdioServerParameters


ROOT = Path(__file__).resolve().parents[1]

CASES = [
    ("search_docs", {"query": ""}),
    ("search_docs", {"query": "   "}),
    ("search_docs", {"query": "valid query", "limit": 0}),
    ("search_docs", {"query": "valid query", "limit": 11}),
    ("search_docs", {"query": "valid query", "document_id": ""}),
    ("web_search", {"query": ""}),
    ("web_search", {"query": "valid query", "limit": 0}),
    ("web_search", {"query": "valid query", "limit": 11}),
    ("verify_claim", {"claim": ""}),
    ("verify_claim", {"claim": "   "}),
    ("verify_claim", {"claim": "valid claim", "limit": 0}),
    ("verify_claim", {"claim": "valid claim", "limit": 11}),
    ("add_document", {"filename": "", "content_base64": ""}),
    ("add_document", {"filename": "test.txt", "content_base64": "YWJj"}),
    ("add_document", {"filename": "test.pdf", "content_base64": "invalid"}),
    ("delete_document", {"document_id": "invalid"}),
    ("correct_verdict", {
        "claim_id": "invalid",
        "label": "refuted",
        "explanation": "Test correction",
    }),
    ("correct_verdict", {
        "claim_id": "invalid",
        "label": "unknown",
        "explanation": "Test correction",
    }),
    ("correct_verdict", {
        "claim_id": "invalid",
        "label": "refuted",
        "explanation": "",
    }),
    ("search_docs", {"query": "x" * 2001}),
]


def test_mcp_stdio_protocol_validation(test_engine):
    asyncio.run(_run_protocol_validation())


async def _run_protocol_validation():
  

    params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "services.mcp_server.server"],
        cwd=ROOT,
        env={
            **os.environ,
            "POSTGRES_URL": os.environ["TEST_POSTGRES_URL"],
            "TEST_POSTGRES_URL": os.environ["TEST_POSTGRES_URL"],
        }
            )

    async with stdio_client(params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()

            tools = await session.list_tools()
            tool_names = {tool.name for tool in tools.tools}

            assert tool_names == {
                "search_docs",
                "web_search",
                "verify_claim",
                "add_document",
                "delete_document",
                "correct_verdict",
            }

            
            passed = 0
            failures = []

            SUCCESS_CASES = [
                (
                    "search_docs",
                    {"query": "Research Verifier test query", "limit": 1},
                ),
                (
                    "add_document",
                    {
                        "filename": "protocol-test.pdf",
                        "content_base64": "JVBERi0xLjQK",
                    },
                ),
                (
                    "delete_document",
                    {
                        "document_id": "00000000-0000-4000-8000-000000000001",
                    },
                ),
                (
                    "correct_verdict",
                    {
                        "claim_id": "00000000-0000-4000-8000-000000000002",
                        "label": "refuted",
                        "explanation": "Protocol test correction.",
                    },
                ),
            ]

            for index, (tool_name, arguments) in enumerate(CASES, start=1):
                try:
                    result = await session.call_tool(
                        tool_name,
                        arguments=arguments,
                    )
                    if result.isError:
                        passed += 1
                    else:
                        failures.append(
                            f"Call {index}: {tool_name} unexpectedly succeeded"
                        )
                except Exception as exc:
                    failures.append(
                        f"Call {index}: {tool_name}: "
                        f"{type(exc).__name__}: {exc}"
                    )

            for index, (tool_name, arguments) in enumerate(
                SUCCESS_CASES, start=len(CASES) + 1
            ):
                try:
                    result = await session.call_tool(
                        tool_name,
                        arguments=arguments,
                    )
                    if not result.isError:
                        passed += 1
                    else:
                        failures.append(
                            f"Call {index}: {tool_name} unexpectedly failed: "
                            f"{result.content}"
                        )
                except Exception as exc:
                    failures.append(
                        f"Call {index}: {tool_name}: "
                        f"{type(exc).__name__}: {exc}"
                    )

            total_calls = len(CASES) + len(SUCCESS_CASES)
            print(f"\nMCP validation: {passed}/{total_calls} checks passed")

            assert not failures, "\n".join(failures)
            assert passed == total_calls
