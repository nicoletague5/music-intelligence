# Music Intelligence

An independent music data platform designed to discover, understand, and connect songs through multi-source data, analytics, and AI.

## Overview

The goal is to build a large, continuously expanding music dataset by combining information from freely and legitimately accessible music sources.

This dataset will serve as the foundation for music intelligence, feature engineering, multidimensional song similarity, and ultimately personalized music discovery.

Rather than relying on existing recommendation algorithms, the project aims to explore what makes songs musically and emotionally similar and why certain songs resonate with individual listeners.

## Phase 1: Master Track Universe

Build a centralized, deduplicated catalog of songs and artists through historical backfills and automated incremental ingestion.

The first integration will target the Billboard Global 200:

- Research free APIs supporting historical and current weekly charts.
- Backfill two years of weekly chart data.
- Extract song titles and artist names.
- Deduplicate tracks and preserve source provenance.
- Store the dataset in Amazon S3 using Parquet.
- Support automated weekly incremental updates.

Development and pipeline execution will initially take place locally.

## Potential Data Sources

| Source | Potential contribution |
| --- | --- |
| Billboard | Historical and current charts |
| Spotify New Music Friday | New releases |
| MusicBrainz | Track identities and historical catalogs |
| Last.fm | Track discovery and community data |
| ListenBrainz | Release and listening data |
| Bandcamp | Independent music releases |
| Discogs | Historical releases |
| Music publications | New music coverage and discovery |

Sources are candidates subject to availability, licensing, and permitted usage.

## Architecture

```mermaid
flowchart TD
    A[Music APIs and Datasets] --> B[Ingestion Pipelines]
    B --> C[Raw Data]
    C --> D[Normalization and Deduplication]
    D --> E[Master Track Universe]
    E --> F[Amazon S3 / Parquet]
    F --> G[Future Intelligence and Enrichment]
    G --> H[Personalized Music Discovery]
```

## Initial Technology Stack

- Python — ingestion and processing
- Parquet — dataset storage
- Amazon S3 — persistent storage
- SQL / DuckDB — local exploration and transformations (proposed)
- GitHub — version control

## Roadmap

- [ ] Identify a suitable Billboard Global 200 API
- [ ] Implement historical backfill
- [ ] Create the master track dataset
- [ ] Establish S3 storage
- [ ] Implement automated incremental ingestion
- [ ] Expand to additional music sources
- [ ] Develop track enrichment pipelines for lyrics, musical characteristics, credits, and contextual data
- [ ] Experiment with custom metrics, embeddings, and similarity formulas
- [ ] Build a personal taste model using Spotify recent/top tracks where permitted and direct listener feedback
- [ ] Develop a personalized music discovery application

## Principles

- Build the data foundation first.
- Keep pipelines modular, reusable, and extensible.
- Prioritize free, authorized data sources.
- Preserve source provenance and data quality.
- Let the available data guide feature engineering and experimentation.
- Respect source licensing, API limits, privacy, and storage restrictions.

## Status

Early development — initial source research and ingestion pipeline planning. No integrations are implemented yet.
