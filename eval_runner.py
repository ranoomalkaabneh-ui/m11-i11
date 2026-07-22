"""Orchestrator -- runs the three eval harnesses, reads /metrics, writes report.

Usage:
    python eval_runner.py --output reports/evaluation-report.md
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

import eval_ner
import eval_kg
import eval_rag

from lib import metrics_reader


API_URL = os.environ.get(
    "API_URL",
    "http://localhost:8000",
)



def _methodology(docstring: str) -> str:
    """Extract methodology text from module docstring."""

    return docstring.strip() if docstring else ""



def _format_table(
    rows,
    columns,
):
    """Create markdown table."""

    if not rows:
        return "No results.\n"


    output = []

    output.append(
        "| "
        + " | ".join(columns)
        + " |"
    )

    output.append(
        "| "
        + " | ".join(
            ["---"] * len(columns)
        )
        + " |"
    )


    for row in rows:

        output.append(
            "| "
            +
            " | ".join(
                str(row.get(c, ""))
                for c in columns
            )
            +
            " |"
        )


    return "\n".join(output)



def assemble_report(
    ner_result,
    kg_result,
    rag_result,
    metrics_signals,
) -> str:
    """Return Markdown evaluation report."""

    ner_precision, ner_recall, ner_f1, ner_docs = ner_result

    kg_accuracy, kg_results = kg_result

    rag_rate, rag_results = rag_result



    report = []

    report.append(
        "# M11 Integration Evaluation Report\n"
    )


    # ----------------------------
    # Headline
    # ----------------------------

    report.append(
        "## Headline\n"
    )

    report.append(
        f"- NER F1: **{ner_f1:.4f}**"
    )

    report.append(
        f"- NL → Cypher Exact Match: **{kg_accuracy:.4f}**"
    )

    report.append(
        f"- RAG Grounding Rate: **{rag_rate:.4f}**\n"
    )



    # ----------------------------
    # Methodologies
    # ----------------------------

    report.append(
        "## Methodologies\n"
    )


    report.append(
        "### NER\n"
    )

    report.append(
        _methodology(
            eval_ner.__doc__
        )
    )


    report.append(
        "\n### NL → Cypher\n"
    )

    report.append(
        _methodology(
            eval_kg.__doc__
        )
    )


    report.append(
        "\n### RAG\n"
    )

    report.append(
        _methodology(
            eval_rag.__doc__
        )
    )



    # ----------------------------
    # Details
    # ----------------------------

    report.append(
        "\n## Per-Endpoint Detail\n"
    )


    report.append(
        "### NER Results\n"
    )


    report.append(
        _format_table(
            ner_docs,
            [
                "document_id",
                "tp",
                "fp",
                "fn",
            ],
        )
    )



    report.append(
        "\n### KG Results\n"
    )


    report.append(
        _format_table(
            kg_results,
            [
                "question_id",
                "status",
                "matched",
            ],
        )
    )



    report.append(
        "\n### RAG Results\n"
    )


    report.append(
        _format_table(
            rag_results,
            [
                "question_id",
                "grounded",
                "declined",
            ],
        )
    )



    # ----------------------------
    # Sample failures
    # ----------------------------

    report.append(
        "\n## Sample Failures\n"
    )


    for name, results in [
        ("NER", ner_docs),
        ("KG", kg_results),
        ("RAG", rag_results),
    ]:

        report.append(
            f"\n### {name}\n"
        )

        failures = [
            r
            for r in results
            if (
                r.get("matched") is False
                or
                r.get("grounded") is False
            )
        ]


        if failures:

            report.append(
                _format_table(
                    failures[:3],
                    list(
                        failures[0].keys()
                    )[:4],
                )
            )

        else:

            report.append(
                "No failures.\n"
            )



    # ----------------------------
    # Metrics
    # ----------------------------

    report.append(
        "\n## Derived /metrics Signals\n"
    )


    for endpoint, values in metrics_signals.items():

        report.append(
            f"\n### {endpoint}\n"
        )

        report.append(
            f"- p95 latency: {values.get('p95_latency')}\n"
        )

        report.append(
            f"- error rate: {values.get('error_rate')}\n"
        )

        report.append(
            f"- request count: {values.get('request_count')}\n"
        )


    return "\n".join(report)





def main(argv=None) -> int:

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--output",
        default="reports/evaluation-report.md",
    )


    args = parser.parse_args(argv)



    ner_result = eval_ner.run()

    kg_result = eval_kg.run()

    rag_result = eval_rag.run()



    metrics_signals = {}


    for endpoint in [
        "/extract",
        "/kg/query",
        "/rag/answer",
    ]:

        metrics_signals[endpoint] = {

            "p95_latency":
                metrics_reader.get_p95_latency(
                    endpoint
                ),

            "error_rate":
                metrics_reader.get_error_rate(
                    endpoint
                ),

            "request_count":
                metrics_reader.get_request_count(
                    endpoint
                ),
        }



    report = assemble_report(
        ner_result,
        kg_result,
        rag_result,
        metrics_signals,
    )


    output_path = Path(
        args.output
    )

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )


    output_path.write_text(
        report,
        encoding="utf-8",
    )


    print(
        f"Wrote {output_path}"
    )


    return 0





if __name__ == "__main__":
    sys.exit(main())