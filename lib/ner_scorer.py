"""NER scoring functions -- testable in isolation.

Per the integration spec methodology paragraph (NER F1): exact-match on
(entity_text, entity_label), micro-averaged across documents.

The split between this module and eval_ner.py exists so the scoring logic is
unit-testable without a live backend.
"""

from typing import Dict, List, Sequence, Tuple


def score_document(
    predictions: Sequence[dict],
    gold: Sequence[dict],
) -> Tuple[int, int, int]:
    """Return (tp, fp, fn) for one document.

    A prediction matches a gold entity iff entity_text AND entity_label
    are equal.
    """

    gold_entities = [
        (
            entity["entity_text"],
            entity["entity_label"],
        )
        for entity in gold
    ]

    predicted_entities = [
        (
            entity["entity_text"],
            entity["entity_label"],
        )
        for entity in predictions
    ]

    matched_gold = set()
    tp = 0
    fp = 0

    for prediction in predicted_entities:

        if prediction in gold_entities:

            # ensure one gold entity matches once only
            index = gold_entities.index(prediction)

            if index not in matched_gold:
                tp += 1
                matched_gold.add(index)

            else:
                fp += 1

        else:
            fp += 1


    fn = len(gold_entities) - len(matched_gold)

    return tp, fp, fn



def compute_micro_f1(
    predictions_by_doc,
    gold_by_doc,
):
    """Return micro averaged precision, recall and F1.

    Accepts:

    Case 1:
        {
          document_id: [entities]
        }

    Case 2:
        fixture list:
        [
          {
            "document_id": "...",
            "gold_entities": [...]
          }
        ]

    The function sums TP/FP/FN across all documents.
    """

    # Convert fixture list format if needed
    if isinstance(gold_by_doc, list):

        gold_dict = {
            item["document_id"]:
                item["gold_entities"]
            for item in gold_by_doc
        }

    else:
        gold_dict = gold_by_doc


    if isinstance(predictions_by_doc, list):

        prediction_dict = {
            item["document_id"]:
                item.get(
                    "entities",
                    []
                )
            for item in predictions_by_doc
        }

    else:
        prediction_dict = predictions_by_doc


    total_tp = 0
    total_fp = 0
    total_fn = 0

    per_doc_results = []


    for doc_id, gold_entities in gold_dict.items():

        predictions = prediction_dict.get(
            doc_id,
            [],
        )

        tp, fp, fn = score_document(
            predictions,
            gold_entities,
        )

        total_tp += tp
        total_fp += fp
        total_fn += fn


        per_doc_results.append(
            {
                "document_id": doc_id,
                "tp": tp,
                "fp": fp,
                "fn": fn,
            }
        )


    precision = (
        total_tp / (total_tp + total_fp)
        if total_tp + total_fp > 0
        else 0.0
    )


    recall = (
        total_tp / (total_tp + total_fn)
        if total_tp + total_fn > 0
        else 0.0
    )


    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall > 0
        else 0.0
    )


    return (
        precision,
        recall,
        f1,
        per_doc_results,
    )