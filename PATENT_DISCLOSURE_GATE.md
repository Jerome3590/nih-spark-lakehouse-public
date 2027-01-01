# Patent & Public Disclosure Gate — `nih-spark-lakehouse-public`

**Current visibility posture:** **PUBLIC REPOSITORY** (signed off **2027-01-01**; strict black-box boundary enforced on all future PRs).

**Status note:** Signed off for public repository rollout on 2027-01-01 (proprietary context optimization logic remains encapsulated in the private core repository).

## Encapsulated Black Box (Must Remain Private)

- **Ontology-Constrained Context Engine (proprietary bounded context optimization engine)**
- Production infrastructure-as-code, credentials, deployment endpoints, and raw/production datasets live exclusively in the private core repository.

## Pre-Merge Sign-Off Checklist (Required for Every Future PR)

- [x] Verified that `README.md`, `openapi.yaml`, diagrams, and any demo description do **not** disclose *how* the novel technical mechanism works (protecting U.S. disclosure clocks and foreign filing rights).
- [x] Confirmed any novel step is abstracted into a labeled black box inside the private core repository.
- [x] Verified `python scripts/hygiene_scan.py` exited `0` with zero findings.
- [x] Verified `pytest -q` passed on synthetic fixtures.
- [x] Completed manual fresh-eye check on `git log --stat` before initial public rollout (inspect any newly added screenshots/recordings for background file paths, env vars, or private URLs).
