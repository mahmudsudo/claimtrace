# ClaimTrace

**Evidence-first commercial value recovery investigations.**

ClaimTrace reconstructs a commercial account from contracts, invoices, payment records, approved changes and delivery evidence, then surfaces reviewable discrepancies with explicit provenance and limitations.

ClaimTrace is not an invoice reminder, legal opinion, debt collector or autonomous payment agent. It identifies candidates for human investigation. It does not establish legal entitlement, prove dataset completeness, contact counterparties or initiate financial transactions.

## First vertical slice

The deterministic engine currently detects:

1. **Short payments** — invoice value less payments explicitly linked to that invoice.
2. **Potential unbilled approved work** — an approved change with linked acceptance but no invoice found referencing that change in the supplied dataset.
3. **Unsupported deductions** — deductions for which no contractual-basis evidence is linked in the supplied dataset. This is low-confidence and does not mean the deduction is invalid.

Every finding carries evidence IDs, status, confidence and limitations. Financial arithmetic uses `Decimal`.

## Run locally

```bash
python -m venv .venv
. .venv/bin/activate
pip install -e .
claimtrace fixtures/sample_case.json
claimtrace fixtures/sample_case.json --format json
pytest
```

Or without installing:

```bash
PYTHONPATH=src python -m claimtrace.cli fixtures/sample_case.json
```

## Sample case

The included synthetic GBP case produces:

- £1,500 arithmetic short-payment candidate on `INV-1042`.
- £2,400 potentially unbilled approved change `CHG-019`, linked to acceptance `ACC-019`.
- £500 deduction requiring human review because the supplied evidence has no linked contractual basis.

These are separate findings. The £500 deduction may overlap the £1,500 invoice balance. The report labels their sum as a gross candidate amount, not a collectible total.

## Design principles

- **Evidence before inference:** every finding points to source record IDs.
- **No fabricated certainty:** missing evidence is not proof of non-existence.
- **Deterministic money arithmetic:** `Decimal` and explicit currency in case metadata.
- **Human-controlled action:** no outbound email, legal demand, ledger mutation or payment initiation.
- **Auditable outputs:** Markdown and JSON reports.
- **Connector isolation:** credentials belong in the connector layer, never in evidence files or logs.

## Architecture roadmap

- Ingestion adapters for Box, local files and accounting exports.
- Normalisation into immutable source records with hashes and extraction metadata.
- Deterministic reconciliation rules; LLM extraction may propose structured facts but must retain source spans.
- Durable investigation journal and checkpoints on Fly Sprites.
- Human review of evidence, conflicts, missing records, confidence and approvals.

## Fly Hack-mas

The intended Hack-mas build runs investigations in a persistent Fly Sprite and uses at least one Sprites connector. This repository currently contains the local deterministic vertical slice; Sprite provisioning and connector integration are not yet configured.
