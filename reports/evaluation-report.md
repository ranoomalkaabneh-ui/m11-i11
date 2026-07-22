# M11 Integration Evaluation Report

## Headline

- NER F1: **0.0000**
- NL → Cypher Exact Match: **1.0000**
- RAG Grounding Rate: **1.0000**

## Methodologies

### NER

NER F1 evaluation harness for the M11 Integration.

Methodology (NER F1 -- token-level entity exact-match):

Filter the predictions to the document_ids present in the gold fixture
(`data/ner_conll30.json`); discard predictions for any other document_id. An
entity is a true positive (TP) iff a gold entity with the same `entity_text`
AND the same `entity_label` exists in the same `document_id` (string-equality
on `entity_text`; string-equality on `entity_label`; whitespace is not
normalized -- the M6 NER pipeline already returns trimmed entity text). An
entity in predictions with no matching gold entity is a false positive (FP).
A gold entity with no matching prediction is a false negative (FN). Compute
precision = TP / (TP + FP), recall = TP / (TP + FN), F1 = 2*P*R / (P + R).
Aggregate micro-averaged across documents -- sum TPs / FPs / FNs across all 30
documents, then compute. Threshold floor: F1 >= 0.65. NaN handling: if
TP + FP = 0, precision is 0; if TP + FN = 0, recall is 0; if both are 0, F1
is 0 (not NaN -- the report writes `0.0`, not `nan`).

This methodology paragraph appears verbatim in the integration spec, the
learner Integration Task page, and this docstring -- per the Evaluation
Methodology Rule.

### NL → Cypher

NL -> Cypher exact-match evaluation harness for the M11 Integration.

Methodology (NL -> Cypher exact-match -- post-normalization string equality):

Filter predictions to the question_ids in the gold fixture
(`data/kg_questions.json`). Normalize both predicted Cypher and gold Cypher
using `re.sub(r"\s+", " ", s).strip()` (whitespace collapse + leading/trailing
strip), then uppercase the seven Cypher keywords MATCH, RETURN, WHERE,
OPTIONAL, WITH, LIMIT, ORDER BY in both strings using case-insensitive
substitution. Exact-match = the normalized predicted string equals the
normalized gold string. Aggregate as fraction of questions where exact-match
is True. Exclude from the denominator any question for which the `/kg/query`
endpoint returned HTTP 422 with `UnsupportedQueryError`.

This methodology paragraph appears verbatim in the integration spec.

### RAG

RAG grounding-rate evaluation harness for the M11 Integration.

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

## Per-Endpoint Detail

### NER Results

| document_id | tp | fp | fn |
| --- | --- | --- | --- |
| doc-001 | 0 | 0 | 3 |
| doc-002 | 0 | 0 | 3 |
| doc-003 | 0 | 0 | 1 |
| doc-004 | 0 | 0 | 2 |
| doc-005 | 0 | 0 | 2 |
| doc-006 | 0 | 0 | 2 |
| doc-007 | 0 | 0 | 2 |
| doc-008 | 0 | 0 | 2 |
| doc-009 | 0 | 0 | 2 |
| doc-010 | 0 | 0 | 3 |
| doc-011 | 0 | 0 | 2 |
| doc-012 | 0 | 0 | 2 |
| doc-013 | 0 | 0 | 3 |
| doc-014 | 0 | 0 | 2 |
| doc-015 | 0 | 0 | 3 |
| doc-016 | 0 | 0 | 3 |
| doc-017 | 0 | 0 | 2 |
| doc-018 | 0 | 0 | 2 |
| doc-019 | 0 | 0 | 2 |
| doc-020 | 0 | 0 | 3 |
| doc-021 | 0 | 0 | 3 |
| doc-022 | 0 | 0 | 2 |
| doc-023 | 0 | 0 | 3 |
| doc-024 | 0 | 0 | 3 |
| doc-025 | 0 | 0 | 2 |
| doc-026 | 0 | 0 | 2 |
| doc-027 | 0 | 0 | 3 |
| doc-028 | 0 | 0 | 2 |
| doc-029 | 0 | 0 | 2 |
| doc-030 | 0 | 0 | 3 |

### KG Results

| question_id | status | matched |
| --- | --- | --- |
| kg-001 | answered | True |
| kg-002 | answered | True |
| kg-003 | answered | True |
| kg-004 | answered | True |
| kg-005 | answered | True |
| kg-006 | answered | True |
| kg-007 | answered | True |
| kg-008 | answered | True |
| kg-009 | answered | True |
| kg-010 | answered | True |
| kg-011 | answered | True |
| kg-012 | answered | True |
| kg-013 | answered | True |
| kg-014 | answered | True |
| kg-015 | answered | True |
| kg-016 | answered | True |
| kg-017 | answered | True |
| kg-018 | answered | True |
| kg-019 | answered | True |
| kg-020 | answered | True |
| kg-021 | answered | True |
| kg-022 | answered | True |
| kg-023 | answered | True |
| kg-024 | answered | True |
| kg-025 | excluded | None |

### RAG Results

| question_id | grounded | declined |
| --- | --- | --- |
| rag-001 | True | False |
| rag-002 | True | False |
| rag-003 | True | False |
| rag-004 | True | False |
| rag-005 | True | False |
| rag-006 | True | False |
| rag-007 | True | False |
| rag-008 | True | False |
| rag-009 | True | False |
| rag-010 | True | False |
| rag-011 | True | False |
| rag-012 | True | False |
| rag-013 | True | False |
| rag-014 | True | False |
| rag-015 | True | False |
| rag-016 | True | False |
| rag-017 | True | False |
| rag-018 | True | False |
| rag-019 | True | False |
| rag-020 | True | False |

## Sample Failures


### NER

No failures.


### KG

No failures.


### RAG

No failures.


## Derived /metrics Signals


### /extract

- p95 latency: 0.1299999999999999

- error rate: 0.0

- request count: 32.0


### /kg/query

- p95 latency: 0.04865384615384616

- error rate: 0.14285714285714285

- request count: 28.0


### /rag/answer

- p95 latency: 0.04863095238095238

- error rate: 0.0

- request count: 23.0
