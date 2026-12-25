# Voyager Tracker — Backend Release Checklist

**IDE:** PyCharm | **Stack:** Python, FastAPI, uv, JPL Horizons, NASA services

Follow the [master roadmap](00_master_launch_checklist.md). Complete B01–B08 before local integration acceptance; complete B09–B10 after infrastructure decisions.

## B01 — Architecture and reproducibility
- [ ] Review module responsibilities, service/API separation and lifecycle.
- [ ] Review configuration and dependency injection.
- [ ] Identify unused code, imports and dependencies.
- [ ] Verify Python runtime and locked dependency installation.
- [ ] Correct demonstrated defects without speculative refactoring.

## B02 — Scientific and numerical verification
- [ ] Independently verify Voyager 1 and Voyager 2 positions against authoritative reference data at matching epochs.
- [ ] Verify Earth-relative distance calculations and coordinate origins.
- [ ] Verify AU, kilometer and mile conversions.
- [ ] Verify one-way signal travel time and document geometric approximation versus modeled light time.
- [ ] Verify velocity magnitude, units and reference frame.
- [ ] Verify Horizons coordinate frames, time scales and epochs.
- [ ] Verify UTC and retrieval timestamps, precision and rounding.
- [ ] Add independent numerical regression tests with documented tolerances.
- [ ] Document scientific assumptions and limitations.

## B03 — Upstream integration
- [ ] Verify spacecraft identifiers and Horizons query parameters.
- [ ] Verify upstream response parsing and malformed-response handling.
- [ ] Review JPL/NASA usage restrictions, timeouts, retries and backoff.
- [ ] Verify rate-limit handling and upstream request protection.
- [ ] Verify NASA image metadata and attribution.

## B04 — API contracts
- [ ] Review every public endpoint and Pydantic response model.
- [ ] Verify required/optional fields and missing/nonfinite values.
- [ ] Verify HTTP status codes, units and provenance.
- [ ] Review OpenAPI documentation.
- [ ] Compare contracts with frontend TypeScript interfaces.
- [ ] Add contract regression tests as needed.

## B05 — Cache and resilience
- [ ] Verify cache hits, misses, expiration and stale-data timestamps.
- [ ] Define acceptable maximum data age.
- [ ] Test upstream failure with and without cached data.
- [ ] Review concurrent requests and duplicate upstream calls.
- [ ] Evaluate restarts and multi-worker cache behavior.
- [ ] Verify bounded memory and resource use.

## B06 — Security (public-release gate)
- [ ] Sanitize public error details; prevent stack trace and secret exposure.
- [ ] Disable production debug mode.
- [ ] Review environment variables, secrets and Git exclusions.
- [ ] Audit Python dependencies using an appropriate vulnerability scanner.
- [ ] Establish rate limiting, request validation and resource limits.
- [ ] Define explicit production CORS allowlist; do not treat CORS as abuse protection.
- [ ] Review public API documentation exposure policy.
- [ ] Resolve critical/high security findings before public exposure.

## B07 — Logging and monitoring
- [ ] Verify useful logs without sensitive information.
- [ ] Make upstream failures and cache events diagnosable.
- [ ] Establish health-check semantics and alert requirements.

## B08 — Local verification and documentation
- [ ] Verify clean locked installation.
- [ ] Run unit, integration, scientific and contract tests.
- [ ] Run configured formatting, lint and type checks.
- [ ] Verify all public endpoints and failure scenarios.
- [ ] Record findings, severity, evidence and unresolved limitations.
- [ ] Update backend README and architecture documentation.
- [ ] Commit and push approved changes.

```bash
uv sync --locked
uv run pytest
git diff --check
```
Inspect pyproject.toml for additional configured commands; the complete toolchain has not been independently verified.

Suggested commit: `fix(backend): address public release-readiness audit findings`

## B09 — Production preparation
- [ ] Confirm host, Python runtime and uv support.
- [ ] Configure production ASGI startup, host and port.
- [ ] Configure environment variables and CORS origins.
- [ ] Establish worker settings, resource limits and health checks.
- [ ] Document deployment and rollback procedures.

## B10 — Production deployment
- [ ] Deploy approved backend revision.
- [ ] Configure API subdomain, DNS and HTTPS.
- [ ] Verify /health, /api/spacecraft, /api/images and /api/timeline.
- [ ] Verify Voyager 1/2 data, upstream connectivity and cache behavior.
- [ ] Verify safe error responses and allowed/disallowed CORS origins.
- [ ] Enable availability, resource and spending alerts.
- [ ] Record deployed revision and production verification evidence.

## Acceptance gate
- [ ] Independent scientific verification complete.
- [ ] Automated tests and contract checks pass.
- [ ] No unresolved critical/high release blockers.
- [ ] Safe errors, freshness policy and resilience verified.
- [ ] Production HTTPS, CORS, monitoring and rollback verified.
- [ ] Backend approved for frontend production integration.
