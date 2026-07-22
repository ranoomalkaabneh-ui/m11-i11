"""RAG grounding-rate scoring functions -- testable in isolation.

Per the integration spec methodology paragraph (RAG grounding rate):

- Decline detection:
  A response whose `answer` equals the canonical decline string is excluded
  from the denominator.

- Grounded detection:
  A non-decline response is grounded iff:
    (a) at least one citation exists
    (b) every cited chunk_id exists in the retrieved candidate set

The split between this module and eval_rag.py exists so the scoring logic is
unit-testable.
"""

from typing import Iterable


DECLINE_STRING = (
    "I cannot answer this from the available sources."
)



def is_decline(response: dict) -> bool:
    """Return True iff answer exactly matches decline string."""

    return (
        response.get("answer")
        ==
        DECLINE_STRING
    )



def is_grounded(
    response: dict,
    candidate_ids: Iterable[str],
) -> bool:
    """Return True iff response grounding checks pass.

    Conditions:

    1. citations length >= 1

    2. every cited chunk_id exists in candidate_ids
    """


    citations = response.get(
        "citations",
        [],
    )


    if len(citations) == 0:
        return False



    candidate_ids = set(candidate_ids)



    cited_ids = set()



    for citation in citations:

        # Support:
        # {"chunk_id": "..."}
        # OR
        # "chunk_id"

        if isinstance(
            citation,
            dict,
        ):

            chunk_id = citation.get(
                "chunk_id"
            )

        else:

            chunk_id = citation



        if chunk_id is None:
            return False


        cited_ids.add(
            chunk_id
        )



    return cited_ids.issubset(
        candidate_ids
    )