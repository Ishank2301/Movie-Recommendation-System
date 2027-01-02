# Movie Recommendation System · Full catalog engineering roadmap

[Setup and current behavior](README.md) · [Live application](https://ishank-movie-search.vercel.app/) · [Health](https://ishank-movie-search.vercel.app/api/health)

`build_catalog.py` builds public metadata from the repository’s TMDB export. The hosted service queries 4,775 films in SQLite. The MiniLM experiment in `src/train.py` remains separate from production retrieval.

The following work is planned. Complete each phase’s acceptance checks before promoting the next release.

## Phase 1 · Immediate hardening and technical debt

- [x] Review `build_catalog.py` handling of missing years, nonnumeric vote counts and repeated title-year pairs. Record rejected rows and deterministic collision decisions in a build report. Preserve source IDs for distinct films sharing a name.
- [x] Replace enumeration-based IDs in `service.py` with stable source IDs and a versioned migration. Reject stale selections cleanly in `client/app.js`. Exercise title search at the 100-row limit and add deterministic paging.
- [x] Test director-only and genre-only mode on films with sparse metadata. Keep poster retrieval in `src/tmdb.py` optional so a missing key or timeout cannot block title selection.

**Acceptance** Reorder the export and insert a film ahead of existing entries. Existing IDs still resolve to the same films. Every added or removed entry relative to the 4,775-film snapshot has an explained reason.

**Phase 1 verification** — Made film identifiers stable and handled sparse metadata and stale selections. 6 tests, release build and live API checks.

## Phase 2 · Production infrastructure and CI/CD

- [x] Separate source parsing, SQLite population and HTTP serving so `prepare_release.py` can package a read-only application without rewriting Python source. Stamp the schema and source revision into the catalog.
- [x] Use a multi-stage `Dockerfile.service` to build dependencies and validate the index. Run the API under UID 10001. Add `docker-compose.yml` to verify first-run indexing, persistent volume upgrades and read-only operation.
- [ ] Create GitHub Actions jobs for Ruff, `python build_catalog.py`, `python -m unittest test_recommender`, `python test_service.py` with HTTPX and the release build. Compare representative queries on a Vercel preview against the image.

**Acceptance** Rebuild twice and compare sorted logical rows and search results. Require SQLite integrity checks, source attribution and no source CSV or training files in the public artifact. Roll back to the previous matched API and index on failure.

**Phase 2 verification**

Actions compared logical rows across two builds and rankings across writable, restarted and immutable services. A packaged release and protected preview matched on Inception across three modes. Production passed search and all three modes. Compare preview responses directly with the image and rehearse a paired rollback.

The release used the Vercel CLI. The optional Actions deployment job still needs repository settings and a production token.

## Phase 3 · Observability and benchmarking

- [ ] Log structured endpoint, release, mode, status, candidate count and duration. Separate lookups with no results from invalid selections. Exclude search text and provider credentials.
- [ ] Benchmark prefix, infix, case-folded and Unicode queries at increasing catalog sizes. Review query plans for `instr` searches and compare indexed alternatives with identical result semantics.
- [ ] Build a relevance set stratified by year and genre. Report precision at five, catalog coverage, duplicate rate, p95 latency and artifact size for each release.

**Acceptance** Keep the labeled benchmark separate from tuning. Publish the baseline and require review of ranking regressions or increased query cost before merging an index change.

## Phase 4 · Advanced feature expansion

- [ ] Generate a versioned candidate index from the MiniLM experiment offline. Join it to metadata by stable ID and check for missing embeddings. Compare a hybrid reranker with `src/recommender.py` on the held-out set.
- [ ] Offer an opt-in semantic mode with evidence from shared metadata. Keep the standard mode available when the embedding index is absent or mismatched.

**Acceptance** Promote only after a measured relevance gain without regression on rare titles or a material increase in p95 latency. A disabled semantic flag must restore the exact baseline.
