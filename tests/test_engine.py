import json
import unittest
from pathlib import Path
from decimal import Decimal
from claimtrace.models import Evidence
from claimtrace.engine import investigate


class InvestigationTests(unittest.TestCase):
    def sample_records(self):
        raw = json.loads((Path(__file__).parents[1] / "fixtures/sample_case.json").read_text())
        return [Evidence.from_dict(item) for item in raw["evidence"]]

    def test_detects_short_payment_and_unbilled_accepted_change(self):
        findings = investigate(self.sample_records())
        by_category = {finding.category: finding for finding in findings}
        self.assertEqual(by_category["short_payment"].amount, Decimal("1500.00"))
        self.assertEqual(by_category["potential_unbilled_work"].amount, Decimal("2400.00"))
        self.assertIn("INV-1042", by_category["short_payment"].evidence_ids)
        self.assertIn("ACC-019", by_category["potential_unbilled_work"].evidence_ids)

    def test_does_not_call_unsupported_deduction_invalid(self):
        findings = investigate(self.sample_records())
        deduction = next(finding for finding in findings if finding.category == "unsupported_deduction")
        self.assertEqual(deduction.status, "needs_human_review")
        self.assertIn("not proof", deduction.limitations[0])

    def test_no_negative_or_zero_findings(self):
        findings = investigate(self.sample_records())
        self.assertTrue(all(finding.amount > 0 for finding in findings))

    def test_change_already_linked_to_invoice_is_not_flagged(self):
        records = self.sample_records()
        records.append(Evidence(
            id="INV-CHANGE", kind="invoice", description="Approved variation",
            source="invoice.pdf", amount=Decimal("2400.00"),
            metadata={"change_id": "CHG-019"},
        ))
        findings = investigate(records)
        self.assertFalse(any(finding.id == "unbilled:CHG-019" for finding in findings))


if __name__ == "__main__":
    unittest.main()
