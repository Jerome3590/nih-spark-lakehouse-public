# Patent & Public Disclosure Gate — `nih-spark-lakehouse-public`

**Current visibility posture:** **PUBLIC REPOSITORY** (updated **2027-01-01** with detailed 5-stage lakehouse architecture diagram, sanitized DuckDB/Parquet tutorial, and 4-track synthetic contract).

## Publicly Documented (Reusable Data-Engineering Patterns)

- One-shot auto-terminating Spot NVMe streaming ETL pattern (`~$0.66` build, `~$0.50/mo` idle object storage)
- Partitioned ZSTD Parquet schemas, Rust Tantivy BM25 (`stored=False`) + DuckDB row hydration (`WHERE record_id IN (...)`)
- Sanitized tutorial ([`docs/DUCKDB_PARQUET_LAKEHOUSE_TUTORIAL.md`](docs/DUCKDB_PARQUET_LAKEHOUSE_TUTORIAL.md)) and 4-track deterministic retrieval contract (`POST /v1/retrieval/query`)

## Encapsulated Private Core (Must Remain Private)

- **Ontology-Constrained Context Engine** (proprietary bounded context optimization, anti-drift filters, alias scoring, ranking weights)
- Licensed biomedical vocabulary files, production IAM/account/bucket/launch scripts, submission Docker images, and private Drive/NotebookLM audio & video tutorials

## Pre-Merge Sign-Off Checklist (Required for Every Future PR)

- [x] Verified that `README.md`, tutorial Markdown, `openapi.yaml`, diagrams, and fixtures do **not** disclose proprietary pruning rules, licensed vocabularies, account/bucket IDs, or private Drive/NotebookLM links.
- [x] Confirmed proprietary context optimization remains abstracted inside the private core repository.
- [x] Verified `python scripts/hygiene_scan.py` exited `0` with zero findings.
- [x] Verified `pytest -q` passed on synthetic fixtures.
- [x] Completed manual fresh-eye check on `git log --stat` and any newly added screenshots/recordings.
