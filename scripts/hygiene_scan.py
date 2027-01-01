#!/usr/bin/env python3
"""Deterministic secret, host-path, and IP-term scanner for public repository repos.

Exits 0 if zero findings are detected, or 1 with file/line details.
Skips only .git/, caches, and this scanner file itself.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", ".venv"}
SKIP_FILES = {"scripts/hygiene_scan.py"}
TEXT_EXTS = {
    ".md", ".txt", ".py", ".yaml", ".yml", ".json", ".toml", ".cfg",
    ".ini", ".sh", ".ps1", ".js", ".ts", ".html", ".css", ".svg", ".d2", "",
}

# Patterns built from fragments to avoid self-matching during external greps.
RULES: list[tuple[str, re.Pattern[str]]] = [
    ("aws_access_key", re.compile(r"\b" + "AK" + r"IA[0-9A-Z]{16}\b")),
    ("aws_session_key", re.compile(r"\b" + "AS" + r"IA[0-9A-Z]{16}\b")),
    ("private_key_block", re.compile("BEGIN " + r"(?:RSA |EC |OPENSSH )?PRIVATE KEY")),
    ("aws_arn", re.compile("arn:" + "aws:", re.IGNORECASE)),
    ("aws_account_id", re.compile(r"\b\d{12}\b")),
    ("private_bucket_pgx", re.compile("pgx" + "datalake", re.IGNORECASE)),
    ("private_bucket_mushin", re.compile("mushin-" + "repository", re.IGNORECASE)),
    ("private_bucket_domain", re.compile("jerome-" + r"dixon\.io", re.IGNORECASE)),
    ("private_repo_fhir", re.compile("epic-fhir" + "-dev", re.IGNORECASE)),
    ("private_repo_etsy", re.compile("etsy-" + "business", re.IGNORECASE)),
    ("private_repo_vr", re.compile("SurgicalEdVR" + "-portal", re.IGNORECASE)),
    ("private_repo_ms", re.compile("pgx-analysis-" + "manuscript", re.IGNORECASE)),
    ("employer_org", re.compile("cana" + "llc", re.IGNORECASE)),
    ("employer_repo", re.compile("cana-" + "forge", re.IGNORECASE)),
    ("local_win_projects", re.compile(r"[Cc]:\\" + "Projects")),
    ("local_win_user", re.compile(r"[Cc]:\\Users\\" + "jerom")),
    ("internal_tracking_code", re.compile("DIX-26-" + "132", re.IGNORECASE)),
    ("unpatented_mrsty", re.compile("\bMR" + "STY\b")),
    ("unpatented_sd_addendum", re.compile("SD_" + "Addendum", re.IGNORECASE)),
    ("unpatented_dtw_zone", re.compile("3-Zone " + "DTW", re.IGNORECASE)),
    ("unpatented_step3c", re.compile("Step 3c" + r"\*")),
    ("internal_module_cd", re.compile("causal_" + "discovery")),
    ("internal_vocab_ver", re.compile("UMLS " + "2026AB", re.IGNORECASE)),
    ("internal_openmx_ver", re.compile("OpenMx " + r"2\.23", re.IGNORECASE)),
    ("internal_raw_file", re.compile("usski" + r"\.rec", re.IGNORECASE)),
]


def iter_repo_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(root)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        if rel.as_posix() in SKIP_FILES:
            continue
        if path.suffix.lower() not in TEXT_EXTS:
            continue
        files.append(path)
    return files


def scan_repo(root: Path = REPO_ROOT) -> list[str]:
    findings: list[str] = []
    for path in iter_repo_files(root):
        rel = path.relative_to(root).as_posix()
        try:
            content = path.read_text(encoding="utf-8", errors="ignore")
        except OSError as exc:
            findings.append(f"{rel}:0 [read_error] {exc}")
            continue
        for line_no, line in enumerate(content.splitlines(), start=1):
            for rule_name, pattern in RULES:
                if pattern.search(line):
                    findings.append(f"{rel}:{line_no} [{rule_name}] {line.strip()[:120]}")
    return findings


def main() -> int:
    findings = scan_repo(REPO_ROOT)
    if findings:
        print(f"HYGIENE_SCAN_FAILED ({len(findings)} finding(s)):")
        for item in findings:
            print(f"  - {item}")
        return 1
    print("HYGIENE_SCAN_OK (0 findings)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
