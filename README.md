        # Biomedical Literature & Variable-Mapping Lakehouse — Public Showcase

        > **Boundary notice:** This repository is a **sanitized public-ready showcase** built with zero shared Git history from its private core repository. All fixtures are 100% synthetic, and proprietary algorithms are abstracted as a labeled black box. See [`PATENT_DISCLOSURE_GATE.md`](PATENT_DISCLOSURE_GATE.md) before flipping visibility to Public.

        ---

        ## 1. Problem & Impact Summary

        Querying tens of millions of biomedical abstracts, full-text articles, and study variables typically requires expensive managed search clusters and bloats LLM prompt context windows with noisy candidates. This architecture stages partitioned columnar Parquet shards queried directly with fast local/serverless engines and a bounded context-pruning layer.

        **Key outcomes:**
        - Compact partitioned ZSTD Parquet lakehouse replacing costly persistent search clusters
- Bounded retrieval context reducing downstream inference token load by over 60%
- Deterministic, reproducible query-to-citation provenance for analyst and automated workflows

        ---

        ## 2. High-Level Architecture (Black-Box View)

        ```mermaid
        flowchart LR
  SRC["Public Biomedical Sources<br/>(Batch Ingestion)"] --> PARQ["Partitioned Parquet Lake<br/>(Read-Only Shards)"]
  Q["Structured Query / Variable"] --> RET["Hybrid Retrieval Layer"]
  PARQ --> RET
  RET --> ENG["Black-Box:<br/>Ontology-Constrained Context Engine"]
  ENG --> OUT["Ranked Candidates &<br/>Verbatim Citation Excerpts"]
        ```

        *Encapsulated private component:* **Ontology-Constrained Context Engine (system-dynamics pruning rules, anti-drift filters, alias scoring, and ranking weights)**.

        ---

        ## 3. 60–90 Second Demo Walkthrough (Synthetic Data)

        1. Submit a synthetic biomedical variable label to the contract demo CLI.
2. Review the compact ranked candidate set and excerpt provenance fields.
3. Compare raw vs. bounded response payload sizes using synthetic counts only.

        *(Screen recordings and screenshots added here must use synthetic data only, skipping IDE views, config files, and raw payload/header tabs.)*

        ---

        ## 4. General Engineering Trade-offs

        - **Partitioned Parquet + embedded analytical SQL vs. persistent search cluster:** Dramatically lowers standing storage and compute cost for batch/read-heavy research workloads.
- **Deterministic tool invocation vs. open-ended agent loops:** Ensures identical reproducible outputs across analysts and automated pipelines.
- **Black-box pruning boundary:** Keeps domain-specific ontology-pruning rules private pending active competition and IP reviews.

        ---

        ## 5. Sandbox Contract & Quickstart

        - **API Contract (I/O only):** [`openapi.yaml`](openapi.yaml)
        - **Synthetic Fixture:** [`fixtures/synthetic_sample.json`](fixtures/synthetic_sample.json)
        - **Runnable Sandbox Demo:** [`examples/sandbox_demo.py`](examples/sandbox_demo.py)
        - **Domain-Agnostic Engineering Sample:** [`examples/resilient_client.py`](examples/resilient_client.py)
        - **Automated Hygiene Gate:** [`scripts/hygiene_scan.py`](scripts/hygiene_scan.py) + [`.github/workflows/hygiene-gate.yml`](.github/workflows/hygiene-gate.yml)

        ```bash
        # Run synthetic sandbox contract demo
        python examples/sandbox_demo.py

        # Run hygiene leak scanner (must exit 0)
        python scripts/hygiene_scan.py

        # Run unit & contract tests
        pytest -q
        ```
