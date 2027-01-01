## Public Repository Boundary Checklist

Complete every item before merging into this public repository repository:

- [ ] No production credentials, ARNs, or private bucket names
- [ ] No raw datasets or unredacted outputs
- [ ] No explanation of unpatented technical mechanisms or core formulas

## Verification

- [ ] `python scripts/hygiene_scan.py` exited `0` (zero findings)
- [ ] `pytest -q` passed on synthetic fixtures
- [ ] Attached screenshots/GIFs inspected for leaked paths, URLs, or env vars
