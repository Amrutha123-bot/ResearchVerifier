import asyncio
import logging
import os
from uuid import UUID

from openai import OpenAI
from ragas.llms import llm_factory
from ragas.metrics.collections import (
    ContextPrecisionWithoutReference,
    Faithfulness,
)
from sqlalchemy import select

from common.database import SessionLocal
from common.llm_client import get_model_name
from common.models import Claim, EvalScore, Evidence, Verdict

logger = logging.getLogger(__name__)


def _build_metrics():
    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("GROQ_API_KEY is not configured.")

    model_name = get_model_name()
    client = OpenAI(
        api_key=api_key,
        base_url="https://api.groq.com/openai/v1",
    )
    llm = llm_factory(model_name, client=client, max_completion_tokens=4096)

    return (
        Faithfulness(llm=llm),
        ContextPrecisionWithoutReference(llm=llm),
        model_name,
    )


async def _score(claim_text, explanation, contexts, faithfulness, context_precision):
    faithfulness_result = await faithfulness.ascore(
        user_input=claim_text,
        response=explanation,
        retrieved_contexts=contexts,
    )
    precision_result = await context_precision.ascore(
        user_input=claim_text,
        response=explanation,
        retrieved_contexts=contexts,
    )

    return faithfulness_result.value, precision_result.value


def evaluate_verdict(verdict_id: str, session_factory=SessionLocal) -> bool:
    """Evaluate one verdict and persist at most one score.

    Returns True when a new score is stored, or False when already evaluated.
    """
    verdict_uuid = UUID(str(verdict_id))

    # Read the inputs without holding a database transaction during LLM calls.
    with session_factory() as db:
        verdict = db.get(Verdict, verdict_uuid)
        if verdict is None:
            raise ValueError(f"Verdict {verdict_uuid} does not exist.")

        existing = db.scalar(
            select(EvalScore.id).where(EvalScore.verdict_id == verdict_uuid)
        )
        if existing is not None:
            logger.info("Verdict %s already has an evaluation.", verdict_uuid)
            return False

        claim = db.get(Claim, verdict.claim_id)
        if claim is None:
            raise ValueError(f"Claim for verdict {verdict_uuid} does not exist.")

        evidence_rows = db.scalars(
            select(Evidence)
            .where(
                Evidence.verdict_id == verdict_uuid,
                Evidence.snippet.is_not(None),
                Evidence.snippet != "",
            )
            .order_by(Evidence.relevance_score.desc().nullslast(), Evidence.id)
        ).all()

        contexts = [
            (
                f"Evidence {index} | "
                f"Title: {item.title or 'Untitled'} | "
                f"Source: {item.source_url or item.source_ref or item.source_type.value}\n"
                f"{item.snippet}"
            )
            for index, item in enumerate(evidence_rows, 1)
        ]

        claim_text = claim.text
        explanation = verdict.explanation or ""

    faithfulness_score = None
    precision_score = None
    model_name = get_model_name()

    # No retrieved context means these two RAGAS metrics cannot be meaningfully
    # evaluated. Persist an explicit null score rather than inventing evidence.
    if contexts:
        faithfulness, context_precision, model_name = _build_metrics()
        faithfulness_score, precision_score = asyncio.run(
            _score(
                claim_text,
                explanation,
                list(contexts),
                faithfulness,
                context_precision,
            )
        )
    else:
        logger.warning(
            "Verdict %s has no evidence snippets; storing null evaluation scores.",
            verdict_uuid,
        )

    # Lock the verdict row to serialize duplicate deliveries for this verdict.
    with session_factory.begin() as db:
        locked_verdict = db.scalar(
            select(Verdict)
            .where(Verdict.id == verdict_uuid)
            .with_for_update()
        )
        if locked_verdict is None:
            raise ValueError(f"Verdict {verdict_uuid} no longer exists.")

        existing = db.scalar(
            select(EvalScore.id).where(EvalScore.verdict_id == verdict_uuid)
        )
        if existing is not None:
            logger.info(
                "Another worker already evaluated verdict %s.",
                verdict_uuid,
            )
            return False

        db.add(
            EvalScore(
                verdict_id=verdict_uuid,
                faithfulness=faithfulness_score,
                context_precision=precision_score,
                judge_model=model_name,
            )
        )

    logger.info("Persisted RAGAS evaluation for verdict %s.", verdict_uuid)
    return True
