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

```mermaid
flowchart TD
  subgraph P1["1 · One-Shot Spot NVMe Streaming ETL (~$0.66 · 84.3 min)"]
    A1["Public PubMed Baseline XML<br/>(1,306 shards · preprints excluded)"] --> A3["Parallel lxml iterparse<br/>(8 workers · constant RAM)"]
    A2["PMC Open Access JATS XML<br/>(530,818 full-text articles)"] --> A3
    A3 --> A4["Atomic ZSTD Parquet Writes<br/>(delete .xml.gz · auto-shutdown + idle alarm)"]
  end

  subgraph P2["2 · Partitioned Lakehouse & Hybrid Index"]
    A4 --> B1["21.86 GiB ZSTD Parquet Lake<br/>(39.16M articles · 6.87M passages)"]
    B1 --> B2["17.39 GiB Rust Tantivy BM25<br/>(authors + journal + text · pub_year fast field)"]
    B2 --> B3["DuckDB Row Hydration<br/>(WHERE record_id IN (...))"]
    B1 --> B3
  end

  subgraph P3["3 · Black-Box Optimization (Private Core)"]
    B3 --> C1["Ontology-Constrained Context Engine<br/>(proprietary pruning, anti-drift & ranking)"]
  end

  subgraph P4["4 · 4-Track Deterministic Retrieval & Provenance"]
    C1 --> D1["Track 1 · Study Variable Mapping<br/>(Standardized Ranked Candidates)"]
    B3 --> D2["Track 2 · Deterministic Cohort SQL<br/>(Direct DuckDB Analytical Recall)"]
    C1 --> D3["Track 3 · Literature BM25 Discovery<br/>(Hybrid Sparse + Dense Retrieval)"]
    C1 --> D4["Track 4 · Verbatim Passage Extraction<br/>(char_start / char_end Provenance)"]
  end

  subgraph P5["5 · Tutorials, Synthetic Contract & QA"]
    D1 --> E1["Deterministic JSON Manifest<br/>(Identical Calls · Human & Agent)"]
    D2 --> E1
    D3 --> E1
    D4 --> E1
    E1 --> E2["In-Repo Tutorial + OpenAPI Contract<br/>+ Hygiene Gate (pytest)"]
  end

  style P1 fill:#eef4ff,stroke:#3b5b92
  style P2 fill:#fff6ea,stroke:#c27803
  style P3 fill:#f3f4f6,stroke:#6b7280,stroke-dasharray: 5 5
  style P4 fill:#f5efff,stroke:#6b3fa0
  style P5 fill:#eefaf4,stroke:#2e7d5b
```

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
