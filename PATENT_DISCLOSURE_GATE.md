# Patent & Public Disclosure Gate — `nih-spark-lakehouse-showcase`

**Current visibility posture:** **HOLD PRIVATE** until every box below is reviewed and signed off.

**Reason for hold:** STRICT HOLD (PRIVATE) until NIH SPARK submissions (portal opens Jan 11-15, 2027) and any provisional patent filing decision are completed.

## Encapsulated Black Box (Must Remain Private)

- **Ontology-Constrained Context Engine (system-dynamics pruning rules, anti-drift filters, alias scoring, and ranking weights)**
- Production infrastructure-as-code, credentials, deployment endpoints, and raw/production datasets live exclusively in the private core repository.

## Pre-Public Sign-Off Checklist

- [ ] Verified that `README.md`, `openapi.yaml`, diagrams, and any demo GIF/video do **not** disclose *how* the novel technical mechanism works (protecting U.S. disclosure clocks and foreign filing rights).
- [ ] Confirmed any novel step is abstracted into a labeled black box or held private until a provisional filing date is locked in.
- [ ] Verified `python scripts/hygiene_scan.py` exited `0` with zero findings.
- [ ] Verified `pytest -q` passed on synthetic fixtures.
- [ ] Completed manual fresh-eye check on `git log --stat` and any embedded screenshots/recordings (no background file paths, env vars, or private URLs).
