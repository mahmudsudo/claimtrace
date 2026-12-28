from __future__ import annotations
import json
from decimal import Decimal
from .models import Evidence, Finding


def render_markdown(records: list[Evidence], findings: list[Finding]) -> str:
    total = sum((finding.amount for finding in findings), Decimal("0.00"))
    lines = [
        "# ClaimTrace investigation report", "",
        "> Decision-support output only. Findings are review candidates, not legal conclusions or guaranteed receivables.", "",
        "## Summary", "",
        f"- Evidence records examined: **{len(records)}**",
        f"- Findings: **{len(findings)}**",
        f"- Gross candidate amount: **{total:.2f}**", "",
        "The gross candidate amount may contain overlapping or incomplete claims. Do not treat it as a collectible total.", "",
        "## Findings", "",
    ]
    if not findings:
        lines.append("No discrepancies were identified by the current rule set.")
    for finding in findings:
        lines += [
            f"### {finding.title}", "",
            f"- Candidate amount: **{finding.amount:.2f}**",
            f"- Category: `{finding.category}`",
            f"- Status: `{finding.status}`",
            f"- Confidence: `{finding.confidence}`",
            f"- Evidence: {', '.join(f'`{item}`' for item in finding.evidence_ids)}", "",
            finding.explanation, "", "**Limitations / checks required**",
        ]
        lines += [f"- {item}" for item in finding.limitations]
        lines.append("")
    lines += [
        "## Evidence register", "",
        "| ID | Type | Date | Amount | Source |",
        "|---|---|---|---:|---|",
    ]
    for record in records:
        amount = record.amount if record.amount is not None else "—"
        lines.append(f"| `{record.id}` | {record.kind} | {record.date or '—'} | {amount} | {record.source} |")
    return "\n".join(lines) + "\n"


def render_json(records: list[Evidence], findings: list[Finding]) -> str:
    return json.dumps({
        "schema_version": "1",
        "evidence_count": len(records),
        "findings": [finding.to_dict() for finding in findings],
    }, indent=2)
