"""RAG grounding-rate evaluation harness for the M11 Integration.

Methodology (RAG grounding rate -- citation-resolves-to-retrieved-chunk):

Filter to the question_ids in the gold fixture (`data/rag_questions.json`).
For each question: (i) call POST /rag/answer; (ii) read the candidate set
from the response's `retrieved` field (each entry carries a `chunk_id`).
A response is grounded iff (a) `response.citations` has length >= 1, AND
(b) every `chunk_id` in `response.citations` is in the candidate set for
the same question. Decline-exclusion: if
`response.answer` is exactly the canonical decline string (case-sensitive,
punctuation-sensitive, exact match against "I cannot answer this from the
available sources."), the question is excluded from the denominator.

Aggregate as grounding rate = grounded / (total - declined).

This methodology paragraph appears verbatim in the integration spec.
"""

from __future__ import annotations

import json
import os
from typing import Tuple

import httpx

from lib.grounding_scorer import (
    is_decline,
    is_grounded,
)


API_URL = os.environ.get(
    "API_URL",
    "http://localhost:8000",
)


FIXTURE_PATH = os.path.join(
    os.path.dirname(__file__),
    "data",
    "rag_questions.json",
)



def load_fixture():
    """Return RAG evaluation fixture."""

    with open(
        FIXTURE_PATH,
        "r",
    ) as fh:
        return json.load(fh)



def run() -> Tuple[float, list]:
    """Run RAG grounding evaluation.

    Returns:
        grounding_rate,
        per_question_results
    """


    fixture = load_fixture()

    results = []

    timeout = httpx.Timeout(
        60.0
    )


    with httpx.Client(timeout=timeout) as client:


        for item in fixture:

            question_id = item["question_id"]


            response = client.post(
                f"{API_URL}/rag/answer",
                json={
                    "question": item["question"],
                    "k": item.get(
                        "k",
                        4,
                    ),
                },
            )


            response.raise_for_status()


            body = response.json()



            retrieved = body.get(
                "retrieved",
                [],
            )


            candidate_ids = {
                chunk["chunk_id"]
                for chunk in retrieved
            }



            grounded = is_grounded(
                body,
                candidate_ids,
            )


            declined = is_decline(
                body,
            )


            results.append(
                {
                    "question_id": question_id,
                    "grounded": grounded,
                    "declined": declined,
                    "answer": body.get(
                        "answer",
                        "",
                    ),
                    "citations": body.get(
                        "citations",
                        [],
                    ),
                    "retrieved": list(
                        candidate_ids
                    ),
                }
            )



    grounded_count = sum(
        1
        for r in results
        if r["grounded"]
    )


    declined_count = sum(
        1
        for r in results
        if r["declined"]
    )


    answered_count = (
        len(results)
        -
        declined_count
    )


    if answered_count == 0:

        grounding_rate = 0.0

    else:

        grounding_rate = (
            grounded_count
            /
            answered_count
        )


    return (
        grounding_rate,
        results,
    )