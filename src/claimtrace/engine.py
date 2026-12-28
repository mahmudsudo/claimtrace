from __future__ import annotations
from decimal import Decimal
from .models import Evidence, Finding


def investigate(records: list[Evidence]) -> list[Finding]:
    """Apply explainable rules. Results are review candidates, not legal conclusions."""
    by_kind: dict[str, list[Evidence]] = {}
    by_id = {record.id: record for record in records}
    for record in records:
        by_kind.setdefault(record.kind, []).append(record)

    findings: list[Finding] = []
    invoices = by_kind.get("invoice", [])
    payments = by_kind.get("payment", [])
    changes = by_kind.get("approved_change", [])
    deliveries = by_kind.get("delivery_acceptance", [])
    deductions = by_kind.get("deduction", [])

    # Only explicitly linked payments are netted against an invoice.
    for invoice in invoices:
        linked = [p for p in payments if p.metadata.get("invoice_id") == invoice.id]
        paid = sum((p.amount or Decimal("0.00") for p in linked), Decimal("0.00"))
        balance = (invoice.amount or Decimal("0.00")) - paid
        if balance > 0:
            findings.append(Finding(
                id=f"shortpay:{invoice.id}", category="short_payment",
                title=f"Invoice {invoice.id} appears underpaid", amount=balance,
                status="review_required", confidence="high" if linked else "medium",
                explanation=f"Invoice value is {invoice.amount}; linked recorded payments total {paid}. The arithmetic balance is {balance}.",
                evidence_ids=tuple([invoice.id] + [p.id for p in linked]),
                limitations=("Confirm bank settlement, credit notes, withholding terms and subsequent adjustments.",),
            ))

    # An approved change with acceptance but no invoice explicitly referencing it.
    for change in changes:
        already_invoiced = any(i.metadata.get("change_id") == change.id for i in invoices)
        if not already_invoiced and change.amount and change.amount > 0:
            accepted = [
                item for item in deliveries
                if item.metadata.get("change_id") == change.id
                and item.metadata.get("accepted") is True
            ]
            if accepted:
                findings.append(Finding(
                    id=f"unbilled:{change.id}", category="potential_unbilled_work",
                    title=f"Approved change {change.id} may not have been invoiced",
                    amount=change.amount, status="review_required", confidence="medium",
                    explanation="An approved change and linked acceptance record exist, but no invoice in this dataset references the change.",
                    evidence_ids=(change.id, *(item.id for item in accepted)),
                    limitations=("Dataset completeness is unknown; search all invoices, credit notes and billing systems before treating this as recoverable.",),
                ))

    # Missing linkage is a request for investigation, never proof of invalidity.
    for deduction in deductions:
        basis_id = deduction.metadata.get("contract_clause_evidence_id")
        basis = by_id.get(basis_id) if basis_id else None
        if not basis and deduction.amount and deduction.amount > 0:
            findings.append(Finding(
                id=f"deduction:{deduction.id}", category="unsupported_deduction",
                title=f"Deduction {deduction.id} has no linked contractual basis",
                amount=deduction.amount, status="needs_human_review", confidence="low",
                explanation="A deduction is recorded, but the supplied evidence set contains no linked contract-clause evidence.",
                evidence_ids=(deduction.id,),
                limitations=("Absence from this dataset is not proof that no contractual basis exists. Obtain the full agreement and correspondence.",),
            ))

    return sorted(findings, key=lambda finding: (finding.status, finding.category, finding.id))
