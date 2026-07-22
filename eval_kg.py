"""NL -> Cypher exact-match evaluation harness for the M11 Integration.

Methodology (NL -> Cypher exact-match -- post-normalization string equality):

Filter predictions to the question_ids in the gold fixture
(`data/kg_questions.json`). Normalize both predicted Cypher and gold Cypher
using `re.sub(r"\\s+", " ", s).strip()` (whitespace collapse + leading/trailing
strip), then uppercase the seven Cypher keywords MATCH, RETURN, WHERE,
OPTIONAL, WITH, LIMIT, ORDER BY in both strings using case-insensitive
substitution. Exact-match = the normalized predicted string equals the
normalized gold string. Aggregate as fraction of questions where exact-match
is True. Exclude from the denominator any question for which the `/kg/query`
endpoint returned HTTP 422 with `UnsupportedQueryError`.

This methodology paragraph appears verbatim in the integration spec.
"""

from __future__ import annotations

import json
import os
from typing import Tuple

import httpx

from lib.cypher_normalizer import normalize_cypher


API_URL = os.environ.get(
    "API_URL",
    "http://localhost:8000",
)


FIXTURE_PATH = os.path.join(
    os.path.dirname(__file__),
    "data",
    "kg_questions.json",
)



def load_fixture():
    """Return KG fixture."""

    with open(
        FIXTURE_PATH,
        "r",
    ) as fh:
        return json.load(fh)



def run() -> Tuple[float, list]:
    """Run the harness end-to-end.

    Returns:
        exact_match_rate,
        per_question_results
    """

    fixture = load_fixture()

    results = []

    matched = 0
    supported = 0


    timeout = httpx.Timeout(
        60.0
    )


    with httpx.Client(timeout=timeout) as client:


        for item in fixture:

            question_id = item["question_id"]

            question = item["question"]

            gold_cypher = item["gold_cypher"]


            response = client.post(
                f"{API_URL}/kg/query",
                json={
                    "question": question
                },
            )


            # UnsupportedQueryError
            if response.status_code == 422:

                results.append(
                    {
                        "question_id": question_id,
                        "status": "excluded",
                        "matched": None,
                        "gold": gold_cypher,
                        "prediction": None,
                    }
                )

                continue



            if response.status_code >= 500:

                results.append(
                    {
                        "question_id": question_id,
                        "status": "error",
                        "matched": False,
                        "gold": gold_cypher,
                        "prediction": None,
                    }
                )

                supported += 1
                continue



            response.raise_for_status()


            body = response.json()


            predicted_cypher = body.get(
                "cypher",
                "",
            )


            normalized_prediction = normalize_cypher(
                predicted_cypher
            )


            normalized_gold = normalize_cypher(
                gold_cypher
            )


            is_match = (
                normalized_prediction
                ==
                normalized_gold
            )


            supported += 1


            if is_match:
                matched += 1



            results.append(
                {
                    "question_id": question_id,
                    "status": "answered",
                    "matched": is_match,
                    "gold": gold_cypher,
                    "prediction": predicted_cypher,
                    "normalized_gold": normalized_gold,
                    "normalized_prediction": normalized_prediction,
                }
            )



    if supported == 0:

        exact_match_rate = 0.0

    else:

        exact_match_rate = (
            matched
            /
            supported
        )


    return (
        exact_match_rate,
        results,
    )