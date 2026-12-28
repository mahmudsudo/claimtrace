from __future__ import annotations
from dataclasses import dataclass, field
from decimal import Decimal
from typing import Any


def money(value: Any) -> Decimal:
    return Decimal(str(value)).quantize(Decimal("0.01"))


@dataclass(frozen=True)
class Evidence:
    id: str
    kind: str
    description: str
    source: str
    date: str | None = None
    amount: Decimal | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> "Evidence":
        amount = money(raw["amount"]) if raw.get("amount") is not None else None
        return cls(
            id=raw["id"], kind=raw["kind"], description=raw["description"],
            source=raw["source"], date=raw.get("date"), amount=amount,
            metadata=raw.get("metadata", {}),
        )


@dataclass(frozen=True)
class Finding:
    id: str
    category: str
    title: str
    amount: Decimal
    status: str
    confidence: str
    explanation: str
    evidence_ids: tuple[str, ...]
    limitations: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id, "category": self.category, "title": self.title,
            "amount": str(self.amount), "status": self.status,
            "confidence": self.confidence, "explanation": self.explanation,
            "evidence_ids": list(self.evidence_ids),
            "limitations": list(self.limitations),
        }
