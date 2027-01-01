#!/usr/bin/env python3
"""Zero-dependency synthetic sandbox demo validating the published API contract."""

from __future__ import annotations

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from examples.resilient_client import validate_required_fields  # noqa: E402

FIXTURE_PATH = ROOT / "fixtures" / "synthetic_sample.json"
REQUIRED_TOP_KEYS = ("schema_version", "synthetic", "scenario", "records")


def load_synthetic_response(path: Path = FIXTURE_PATH) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    validate_required_fields(data, REQUIRED_TOP_KEYS)
    if data.get("synthetic") is not True:
        raise ValueError("Fixture must be explicitly marked synthetic=true")
    return {
        "status": "ok",
        "schema_version": data["schema_version"],
        "synthetic": True,
        "scenario": data["scenario"],
        "record_count": len(data["records"]),
        "sample_records": data["records"][:3],
    }


def main() -> int:
    response = load_synthetic_response()
    print(json.dumps(response, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
