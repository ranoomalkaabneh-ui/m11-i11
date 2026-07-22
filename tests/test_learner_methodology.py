import pytest

from lib.ner_scorer import compute_micro_f1
from lib.cypher_normalizer import normalize_cypher
from lib.grounding_scorer import is_decline


def test_ner_scorer_handles_perfect_match():
    """
    compute_micro_f1 returns 1.0 when predictions exactly match gold.
    """

    gold_by_doc = {
        "doc1": [
            {
                "entity_text": "Jordan",
                "entity_label": "LOC"
            }
        ],
        "doc2": [
            {
                "entity_text": "OpenAI",
                "entity_label": "ORG"
            }
        ],
        "doc3": [
            {
                "entity_text": "Raneem",
                "entity_label": "PER"
            }
        ],
    }


    predictions_by_doc = {
        "doc1": [
            {
                "entity_text": "Jordan",
                "entity_label": "LOC"
            }
        ],
        "doc2": [
            {
                "entity_text": "OpenAI",
                "entity_label": "ORG"
            }
        ],
        "doc3": [
            {
                "entity_text": "Raneem",
                "entity_label": "PER"
            }
        ],
    }


    precision, recall, f1, _ = compute_micro_f1(
        predictions_by_doc,
        gold_by_doc
    )


    assert precision == 1.0
    assert recall == 1.0
    assert f1 == 1.0