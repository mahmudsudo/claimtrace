from __future__ import annotations
import argparse
import json
from pathlib import Path
from .models import Evidence
from .engine import investigate
from .report import render_json, render_markdown


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Investigate commercial records for evidence-backed recovery candidates."
    )
    parser.add_argument("input", help="JSON file containing an evidence array")
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown")
    parser.add_argument("--output", help="Write report to this path instead of stdout")
    args = parser.parse_args()

    raw = json.loads(Path(args.input).read_text())
    if not isinstance(raw, dict) or not isinstance(raw.get("evidence"), list):
        parser.error("input must be an object with an 'evidence' array")

    records = [Evidence.from_dict(item) for item in raw["evidence"]]
    findings = investigate(records)
    output = render_markdown(records, findings) if args.format == "markdown" else render_json(records, findings)
    if args.output:
        Path(args.output).write_text(output)
    else:
        print(output)


if __name__ == "__main__":
    main()
