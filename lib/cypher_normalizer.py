"""Cypher normalization for the NL -> Cypher exact-match harness.

Per the integration spec methodology paragraph (NL -> Cypher exact-match):
collapse whitespace, strip leading/trailing whitespace, then
case-insensitively uppercase the seven Cypher keywords:

MATCH, RETURN, WHERE, OPTIONAL, WITH, LIMIT, ORDER BY.

After normalization, two strings are exact-match iff they are byte-equal.

The split between this module and eval_kg.py exists so the normalization logic
is unit-testable without a live backend.
"""

from __future__ import annotations

import re


KEYWORDS = (
    "MATCH",
    "RETURN",
    "WHERE",
    "OPTIONAL",
    "WITH",
    "LIMIT",
    "ORDER BY",
)



def normalize_cypher(s: str) -> str:
    """Return Cypher normalized according to the evaluation methodology."""

    if not isinstance(s, str):
        return ""


    # 1. Collapse whitespace
    normalized = re.sub(
        r"\s+",
        " ",
        s,
    ).strip()



    # 2. Uppercase Cypher keywords
    # Use word boundaries so we do not modify identifiers
    # such as MATCHING or RETURN_VALUE.

    for keyword in KEYWORDS:

        pattern = re.compile(
            r"\b"
            +
            re.escape(keyword)
            +
            r"\b",
            flags=re.IGNORECASE,
        )

        normalized = pattern.sub(
            keyword,
            normalized,
        )


    return normalized