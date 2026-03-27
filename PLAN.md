# AI News Aggregator Plan

## Goal
Build a daily AI news pipeline that:
- Collects latest content from OpenAI, Anthropic, AWS, YouTube channels, and optional RSS sources.
- Fetches YouTube transcripts when available.
- Stores normalized data in PostgreSQL.
- Ranks content using user preferences + recency.
- Selects top 3 items and sends an email digest.

## Scope (MVP)
- Cadence: daily run (24h lookback).
- Recipient: single configured email.
- Ranking objective: preference relevance + recency.
- Output: top 3 curated items (article/video) with short summary and links.

## Out of Scope (for now)
- Multi-user preference management UI.
- Weekly/hourly custom scheduling.
- Analytics dashboard.

## Architecture Overview
1. Scrapers/Adapters
- OpenAI blog scraper.
- Anthropic blog/news scraper.
- AWS source scraper.
- Generic RSS scraper.
- YouTube channel scraper + transcript fetch.

2. Ingestion Service
- Normalizes source data to a common schema.
- Performs idempotent upsert (avoid duplicates).
- Handles retries and source-level failures.

3. Database Layer (PostgreSQL)
- Source model.
- Content item model.
- Article details model.
- Video details model.
- Transcript model.
- Ranking run/result models.
- Digest delivery log model.

4. Ranking Agent
- Combines item text + transcript summary.
- Scores by preference relevance and recency.
- Stores score + rationale.
- Selects top 3 with dedupe/diversity safeguards.

5. Email Agent
- Builds HTML + plain text digest.
- Sends to configured recipient.
- Logs delivery status.

6. Scheduler/Orchestrator
- Runs daily pipeline: ingest -> rank -> email.
- Uses run IDs for traceability.

## Project Structure (target)
- src/
  - config/
  - database/
  - models/
  - scrapers/
  - services/
  - agents/
  - scheduler/
- migrations/
- tests/
- docker-compose.yml
- .env.example
- README.md
- Plan.md

## Phased Implementation Plan

### Phase 1: Foundation
- Define dependencies in pyproject.toml.
- Create modular package structure.
- Add .env configuration handling.
- Add docker-compose for PostgreSQL.
- Add migration tooling setup.

### Phase 2: Data Model & Persistence
- Design schema and relationships.
- Create migrations.
- Implement repository/service methods:
  - upsert content
  - query by 24h window
  - retrieve ranked top-k

### Phase 3: Scrapers & Ingestion
- Build common scraper interface.
- Implement source adapters.
- Implement YouTube transcript pipeline.
- Build ingestion orchestrator with retries and timeout controls.

### Phase 4: Ranking
- Build ranking input formatter.
- Implement LLM scoring service.
- Persist ranking metadata.
- Apply top-3 selection logic with dedupe/diversity.

### Phase 5: Email Delivery
- Create digest formatter.
- Implement sender (SMTP/API).
- Add retry and delivery logs.

### Phase 6: Scheduling & Ops
- Add daily scheduler job.
- Add structured logging and run IDs.
- Handle edge cases:
  - no content in window
  - partial source failure
  - transcript unavailable

### Phase 7: Testing & Validation
- Unit tests for scrapers, ranking, selection, email formatting.
- Integration test for end-to-end daily run.
- Local smoke test command with Dockerized Postgres.

## Data Quality and Reliability Rules
- Use deterministic content identity keys per source.
- Keep source payload snapshots for debugging when needed.
- Track transcript availability status explicitly.
- Do not let one source failure stop full daily run.

## Security and Secrets
- Keep API keys, DB URL, and SMTP creds in env vars only.
- Never hardcode secrets in source files.
- Add .env.example with required variables.

## Initial Environment Variables
- DATABASE_URL
- OPENAI_API_KEY
- ANTHROPIC_API_KEY
- SMTP_HOST
- SMTP_PORT
- SMTP_USERNAME
- SMTP_PASSWORD
- DIGEST_RECIPIENT_EMAIL
- USER_PREFERENCE_PROMPT
- YOUTUBE_CHANNEL_IDS
- ENABLED_SOURCES
- LOOKBACK_HOURS

## Definition of Done (MVP)
- Daily run completes successfully end-to-end.
- Latest 24h content stored from configured sources.
- YouTube transcript attempt is made and status recorded.
- Ranking returns top 3 with score reasoning.
- Email digest is delivered to recipient with valid links.
- Test suite passes for critical flow.

## Next Immediate Actions
1. Set up dependencies and folder structure.
2. Add Docker Compose PostgreSQL and DB migration baseline.
3. Implement core models and ingestion interface.
4. Add first two source adapters (OpenAI + Anthropic).
5. Add YouTube adapter with transcript capture.
6. Implement ranking and email agents.
7. Wire daily scheduler and run smoke test.
