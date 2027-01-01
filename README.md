# Biomedical Literature & Variable-Mapping Lakehouse — Public

> **Boundary notice:** This repository is a **sanitized public repository** built with zero shared Git history from its private core repository. Public lakehouse engineering (streaming ETL, ZSTD Parquet partitioning, Rust Tantivy BM25 indexing, DuckDB row hydration, and synthetic I/O contracts) is documented openly; proprietary ontology-constrained context compression, anti-drift filters, ranking weights, licensed vocabularies, and Docker submission builds remain encapsulated in the private core repository. See [`PATENT_DISCLOSURE_GATE.md`](PATENT_DISCLOSURE_GATE.md) for ongoing disclosure guardrails.

---

## 1. Problem & Impact Summary

Querying tens of millions of biomedical abstracts, full-text articles, and clinical study variables typically requires expensive **`$300+/mo`** managed search clusters and bloats LLM prompt context windows with noisy candidate matches.

This architecture replaces persistent search clusters with a **one-shot, auto-terminating Spot NVMe streaming build** into partitioned **ZSTD Parquet** paired with a compact **Rust Tantivy BM25** index, **DuckDB** row hydration, and a **bounded black-box context optimization layer**.

**Key verified engineering outcomes:**
- **`39.16M`** PubMed articles + **`530,818`** PMC full-text articles + **`6.87M`** verbatim section passages staged in **`21.86 GiB`** ZSTD Parquet (`1,521` objects)
- **`~$0.66`** one-shot Spot NVMe build (`84.3 min`) and **`~$0.50/mo`** idle object storage (auto-terminated on completion)
- **`17.39 GiB`** local **Rust Tantivy** BM25 index (`stored=False` text fields + `pub_year` fast field) with millisecond candidate lookup and ~`1.9s` DuckDB row hydration
- Bounded retrieval context cutting downstream inference prompt tokens by **`>60%`** with **deterministic function-call provenance** (exact `char_start` / `char_end` excerpt offsets)

---

## 2. High-Level Architecture & 4-Track Deterministic Workflow

![NIH SPARK Lakehouse Architecture & Workflow](docs/architecture.svg)

*Diagram source:* [`docs/architecture.d2`](docs/architecture.d2) (compiled with D2 `v0.9.0`).

*Encapsulated private component:* **Ontology-Constrained Context Engine** (proprietary bounded context optimization, anti-drift filtering, ranking weights, licensed vocabulary files, and submission container builds).

---

## 3. Public Engineering Stack vs. Private Core Boundary

| Layer | Documented Publicly | Private Core Boundary |
| :--- | :--- | :--- |
| **Streaming ETL & Storage** | One-shot Spot NVMe build pattern, constant-RAM `iterparse`, atomic ZSTD Parquet shards, idle-terminate guard, `~$0.66` build / `~$0.50/mo` storage | Production launch scripts, IAM/network configs, real S3 bucket paths, and account-specific manifests |
| **Indexing & Analytical SQL** | Rust Tantivy BM25 (`authors` + `journal` + text, `stored=False`) + DuckDB row hydration (`WHERE record_id IN (...)`) and sanitized Parquet schemas | Licensed vocabulary builds, local embedding caches, and evaluation holdout sets |
| **Context Optimization & Retrieval** | Deterministic 4-track I/O contract (human analysts and automated agents invoke identical reproducible functions) with verbatim `char_start` / `char_end` provenance | Ontology-constrained pruning rules, anti-drift filters, alias scoring, ranking weights, and Docker submission images |

---

## 4. Training Tutorials & Walkthroughs

| Resource | Status | Link / Notes |
| :--- | :--- | :--- |
| **PubMed & PMC DuckDB + Parquet Lakehouse Tutorial** | **Public (In-Repo)** | [`docs/DUCKDB_PARQUET_LAKEHOUSE_TUTORIAL.md`](docs/DUCKDB_PARQUET_LAKEHOUSE_TUTORIAL.md) — Spot NVMe streaming pattern, Parquet schemas, Tantivy + DuckDB hydration, and 5 copy-paste SQL queries |
| **Synthetic 4-Track Contract Demo** | **Public (CLI)** | Run `python examples/sandbox_demo.py` to inspect all 4 tracks with verified synthetic provenance offsets |
| **Audio & Video Walkthrough Series** | **Held Private** | Recorded NotebookLM/Drive walkthroughs cover private submission & optimization internals; excluded here until cleared for public YouTube/web release |

### 60–90 Second Synthetic Demo Walkthrough

1. Submit a synthetic query across any of the 4 tracks (`variable_mapping`, `cohort_sql_retrieval`, `literature_bm25_discovery`, `verbatim_passage_extraction`).
2. Inspect the deterministic JSON manifest returning `deterministic_call: true` and exact `char_start` / `char_end` excerpt provenance.
3. Verify schema compliance and hygiene checks with `pytest -q` and `python scripts/hygiene_scan.py` (zero private configs, IDE views, or raw corpus dumps).

---

## 5. General Engineering Trade-offs

- **One-shot Spot NVMe + ZSTD Parquet vs. persistent search cluster:** Eliminates `$300+/mo` standing cluster spend for read-heavy biomedical reference workloads while preserving fast columnar scans.
- **Tantivy `stored=False` + DuckDB hydration vs. duplicating full text in BM25:** Keeps the full 39M+ article BM25 index compact on local NVMe (`14.83 GiB`) while hydrating full records cleanly from Parquet.
- **Deterministic SQL / function calls vs. open-ended agent loops:** Ensures identical, auditable provenance whether invoked by a human analyst or an automated workflow.
- **Strict black-box pruning boundary:** Keeps domain-specific optimization logic and licensed terminology files inside the private core repository.

---

## 6. Sandbox Contract & Quickstart

- **API Contract (I/O only):** [`openapi.yaml`](openapi.yaml) (`POST /v1/retrieval/query`)
- **Public Engineering Tutorial:** [`docs/DUCKDB_PARQUET_LAKEHOUSE_TUTORIAL.md`](docs/DUCKDB_PARQUET_LAKEHOUSE_TUTORIAL.md)
- **Synthetic Fixture:** [`fixtures/synthetic_sample.json`](fixtures/synthetic_sample.json)
- **Runnable Sandbox Demo:** [`examples/sandbox_demo.py`](examples/sandbox_demo.py)
- **Domain-Agnostic Engineering Sample:** [`examples/resilient_client.py`](examples/resilient_client.py)
- **Automated Hygiene Gate:** [`scripts/hygiene_scan.py`](scripts/hygiene_scan.py) + [`.github/workflows/hygiene-gate.yml`](.github/workflows/hygiene-gate.yml)

```bash
# Run synthetic 4-track retrieval contract demo
python examples/sandbox_demo.py

# Run hygiene leak scanner (must exit 0)
python scripts/hygiene_scan.py

# Run unit & contract tests
pytest -q
```
