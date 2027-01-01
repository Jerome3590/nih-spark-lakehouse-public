# PubMed & PMC DuckDB + Parquet Lakehouse — Public Engineering Tutorial

> **Sanitized reference guide:** Demonstrates the reusable, low-cost streaming ETL, ZSTD Parquet partitioning, Rust Tantivy BM25 indexing, and DuckDB row-hydration patterns behind our biomedical literature lakehouse. Uses placeholder local paths only — no private bucket names, AWS account IDs, AMI/security-group IDs, or proprietary context-optimization rules are included.

---

## 1. One-Shot Auto-Terminating EC2 Spot NVMe Build Pattern

Instead of operating a **`$300+/mo`** persistent search cluster, a single batch job streams public XML archives directly into immutable columnar **ZSTD Parquet** shards on local NVMe scratch and terminates immediately on completion:

| Architectural Choice | Pattern Used | Cost / Operational Benefit |
| :--- | :--- | :--- |
| **Compute** | One-time Spot instance (`8` vCPU, `256 GiB` RAM, local NVMe XFS mount) | **`~$0.66`** total one-shot compute (`84.3 min`) |
| **OS Image** | Stock Linux with native Python 3.11 | Fast boot (~`45s`) with zero source-compile overhead |
| **XML Parsing** | Streaming `lxml.etree.iterparse` across `8` parallel worker processes | Constant low RAM footprint (~`4–8 GiB`); never loads full DOM |
| **Disk Hygiene** | Atomic `.tmp -> .parquet` ZSTD write, immediate `.xml.gz` deletion | Local NVMe stays `< 10%` utilized throughout full baseline |
| **Safety Guard** | Auto-shutdown on completion + CloudWatch idle-terminate alarm | Zero zombie instances; **`~$0.50/mo`** idle object storage |

---

## 2. Scale & Storage Footprint (Published Baseline Summary)

- **`39,155,973`** PubMed metadata & abstract records across `1,306` ZSTD Parquet shards
- **`530,818`** PubMed Central (PMC) Open Access full-text articles across `107` batches
- **`6,868,405`** section-aware verbatim passages (`abstract`, `intro`, `methods`, `results`, `discussion`, `conclusion`) with exact `char_start` / `char_end` offsets
- **`21.86 GiB`** total ZSTD Parquet footprint (`1,521` objects)
- **`17.39 GiB`** local NVMe **Rust Tantivy** BM25 index (`14.83 GiB` articles + `2.56 GiB` passages, `stored=False` on text fields with `pub_year` fast field) for millisecond candidate retrieval + DuckDB row hydration (`WHERE record_id IN (...)`)

---

## 3. Sanitized Parquet Table Schemas

### `articles` (`data/articles/*.parquet`)
| Column | Type | Notes |
| :--- | :--- | :--- |
| `record_id` | `VARCHAR` | Primary lookup key (e.g., PMID) |
| `pub_year` | `INTEGER` | Fast filter / range pruning column |
| `journal` | `VARCHAR` | Normalized journal title |
| `authors` | `VARCHAR` | Author surname tokens for BM25 matching |
| `title` | `VARCHAR` | Article title |
| `abstract_text` | `VARCHAR` | Structured abstract text |
| `has_fulltext` | `BOOLEAN` | True when linked to Open Access PMC full text |

### `fulltext_passages` (`data/passages/*.parquet`)
| Column | Type | Notes |
| :--- | :--- | :--- |
| `passage_id` | `VARCHAR` | Unique section-passage key |
| `record_id` | `VARCHAR` | Foreign key back to article / PMCID |
| `section` | `VARCHAR` | `abstract`, `intro`, `methods`, `results`, `discussion`, `conclusion` |
| `passage_text` | `VARCHAR` | Verbatim section excerpt (zero paraphrasing) |
| `char_start` | `INTEGER` | Inclusive character offset in source section |
| `char_end` | `INTEGER` | Exclusive character offset in source section |

---

## 4. Five Sample DuckDB SQL Queries (Placeholder Local Paths)

```sql
-- 1. Count articles and full-text coverage by publication year
SELECT
  pub_year,
  COUNT(*) AS article_count,
  SUM(CASE WHEN has_fulltext THEN 1 ELSE 0 END) AS fulltext_count
FROM read_parquet('data/articles/*.parquet')
GROUP BY pub_year
ORDER BY pub_year DESC
LIMIT 15;

-- 2. Hydrate top BM25 record_ids returned by Tantivy in ~1–2s
SELECT record_id, pub_year, journal, title
FROM read_parquet('data/articles/*.parquet')
WHERE record_id IN ('SYN-ART-1001', 'SYN-ART-1002', 'SYN-ART-1003')
ORDER BY pub_year DESC;

-- 3. Author + journal filtered discovery with year pushdown
SELECT record_id, pub_year, journal, title
FROM read_parquet('data/articles/*.parquet')
WHERE pub_year BETWEEN 2020 AND 2026
  AND lower(authors) LIKE '%smith%'
  AND lower(journal) LIKE '%pharmacology%'
LIMIT 25;

-- 4. Verbatim passage extraction with exact provenance offsets
SELECT
  p.record_id,
  p.section,
  p.char_start,
  p.char_end,
  p.passage_text
FROM read_parquet('data/passages/*.parquet') AS p
WHERE p.section IN ('results', 'conclusion')
  AND (p.char_end - p.char_start) BETWEEN 120 AND 1200
LIMIT 20;

-- 5. Deterministic cross-table join between article metadata and passages
SELECT
  a.record_id,
  a.pub_year,
  a.journal,
  COUNT(p.passage_id) AS passage_count
FROM read_parquet('data/articles/*.parquet') AS a
INNER JOIN read_parquet('data/passages/*.parquet') AS p
  USING (record_id)
WHERE a.pub_year >= 2022
GROUP BY a.record_id, a.pub_year, a.journal
ORDER BY passage_count DESC
LIMIT 25;
```

---

## 5. Companion Synthetic Contract Demo

Run the zero-dependency 4-track retrieval contract validator directly from the repository root:

```bash
python examples/sandbox_demo.py
pytest -q
```
