# Voyager Tracker - Backend Frontend Readiness Audit

## 1. Executive Summary

**Readiness: READY WITH CONDITIONS.** Sections 1-8 and the backend preparation portion of section 9 are implemented. The backend exposes health, individual spacecraft, combined spacecraft, Earth/Sun state, caching, stale-data, CORS, and controlled upstream-error behavior.

The backend is sufficiently complete to begin frontend development, provided the frontend uses the current `/api/spacecraft` and `/api/spacecraft/{spacecraft_id}` contracts and treats stale/cache metadata as documented. The remaining frontend integration verification belongs after a frontend scaffold exists.

Two verification gaps should be addressed before relying on the frontend for both spacecraft: Voyager 2 values do not have a recorded, independently checked fixture, and the codebase has a small lint/format cleanup. The checklist also contains stale or incomplete cross-cutting status entries.

## 2. Audit Scope and Methodology

- **Audit date:** 2026-11-29
- **Branch and commit:** `dev`, `e2a908aaefb62b46ad85824642ba73683a2f698d`
- **Working tree:** No uncommitted source changes were present at audit start.
- **Reviewed:** backend source, tests, schema and service code, checklist, README, `.env.example`, `.gitignore`, Dependabot configuration, GitHub Actions workflow, data-source documentation, and recent git history.
- **Checklist status:** Sections 1-8 and five of six section 9 implementation items are complete. The remaining section 9 item is frontend request-path verification after a frontend exists.

### Executed verification

| Command | Result |
| --- | --- |
| `cd backend && uv run --locked --no-sync pytest -q` | 79 passed |
| `cd backend && uv run --locked --no-sync ruff check .` | Failed: line-length violation in `main.py:11` |
| `cd backend && uv run --locked --no-sync ruff format --check .` | Failed: `core/config.py` and, in a separate earlier result, `main.py`/configuration formatting required adjustment |
| `cd backend && uv run --locked --no-sync pyright` | 0 errors, 0 warnings |
| Live read-only Horizons `-32` probe | HTTP 200, no API error, returned Voyager 2 and Sun center markers, with an ephemeris table |

The live probe verified query identity/conventions but did not independently compare numeric Voyager 2 state values.

### Limitations

No live Uvicorn process was started during this audit. No independent SPICE/Horizons numeric cross-check was performed for Voyager 2. No live NASA/JPL test suite was run; routine tests remain fixture/mock based.

## 3. Current Development Status

| Area | Assessment |
| --- | --- |
| Sections 1-2 | Complete; uv lockfile, CI, Ruff, Pyright and pytest are configured. |
| Sections 3-4 | Complete for the fixed Voyager 1 workflow; convention, epoch, finite-value and parsing checks exist. |
| Section 5 | Complete; route, 422 IDs, 502/503/504 mapping and response model exist. |
| Section 6 | Complete; separate Earth-center states and geometric light-time fields are implemented. |
| Section 7 | Implemented for Voyager 2 and summaries, but Voyager 2 numeric verification is not established by a representative recorded fixture. |
| Section 8 | Implemented with TTL, stale fallback, per-key refresh locks and cache metadata. |
| Section 9 | Backend configuration and CORS are implemented; browser verification remains blocked until a frontend exists. |
| Sections 10-13 | Images, timeline, complete cross-cutting verification and deployment remain incomplete or planned. |

The most recently implemented milestone is section 9 backend preparation. The next incomplete backend checklist section is section 10, the image gallery. For frontend readiness, no backend route implementation remains required before a frontend scaffold can begin.

## 4. Audit Findings Summary

| ID | Finding | Category | Priority | Resolution Timing | Effort |
|---|---|---|---|---|---|
| BE-AUD-007 | Voyager 2 numeric values lack recorded official verification | Scientific correctness | High | Before Proceeding - Recommended | Medium |
| BE-AUD-008 | CORS tests depend on import-time and process environment state | Testing and configuration | Medium | Before Proceeding - Recommended | Small |
| BE-AUD-009 | Broad cache refresh fallback catches unrelated exceptions | Reliability | Medium | Next Section | Small |
| BE-AUD-010 | Cross-cutting checklist status lags implemented tests | Documentation and traceability | Medium | Before Proceeding - Recommended | Small |
| BE-AUD-011 | Formatting and lint cleanup is still pending | Code quality | Low | Before Proceeding - Recommended | Small |
| BE-AUD-012 | Immediate next action and some README status language are stale | Documentation | Low | Before Proceeding - Recommended | Small |
| BE-AUD-013 | Captured fixtures can still be overwritten before validation | Test reliability | Low | Later Milestone | Small |

## 5. Detailed Audit Findings

### BE-AUD-007 - Voyager 2 numeric values lack recorded official verification

- **Category:** Scientific correctness
- **Priority:** High
- **Resolution timing:** Before Proceeding - Recommended
- **Affected files:** `backend/tests/services/test_horizons.py:273-282`; `backend/src/voyager_tracker/services/horizons.py:29-33,250-330`
- **Relevant checklist requirement:** Section 7, verify Voyager 2 values using the same query conventions.
- **Evidence:** The Voyager 2 test replaces the Voyager 1 target label in a Voyager 1 fixture and only checks query/report conventions. It does not assert independently observed Voyager 2 position, velocity or derived Earth/Sun values.
- **Description:** A live read-only probe verified that command `-32` selects Voyager 2 and that the Sun-centered response uses the expected conventions. It did not establish numeric correctness against official output or a saved Voyager 2 fixture.
- **Technical or scientific impact:** The frontend could display plausible-looking but unverified Voyager 2 coordinates and light-time values.
- **Recommended corrective action:** Capture a representative Voyager 2 fixture with Sun and Earth responses and verify its selected epochs and state values against official Horizons output. Add exact or tolerance-based tests according to the fixture precision.
- **Estimated implementation effort:** Medium
- **Dependencies:** Fixture capture validation from BE-AUD-006 is useful but not required.
- **Acceptance criteria:** A representative Voyager 2 fixture exists, numeric Sun and Earth components and derived magnitudes are asserted, matching epochs are tested, and the official-output comparison is documented.

### BE-AUD-008 - CORS tests depend on import-time and process environment state

- **Category:** Testing and configuration
- **Priority:** Medium
- **Resolution timing:** Before Proceeding - Recommended
- **Affected files:** `backend/tests/api/test_spacecraft.py:131-153`; `backend/tests/conftest.py:1-8`; `backend/src/voyager_tracker/main.py:5-27`; `backend/src/voyager_tracker/core/config.py:30-40`
- **Relevant checklist requirement:** Section 9, configure CORS and verify the frontend request path.
- **Evidence:** The CORS tests use `http://localhost:3000` regardless of the process environment, while `app` is created globally at module import and captures `FRONTEND_ORIGIN` once.
- **Description:** A test runner with an existing `FRONTEND_ORIGIN` will evaluate preflight behavior against a different app configuration. The tests do not construct a fresh app around an explicit origin set.
- **Technical or scientific impact:** CORS behavior can pass or fail for environment-dependent reasons, and configuration regressions can escape the suite.
- **Recommended corrective action:** Use `create_app()` with explicit test environment setup or monkeypatch `frontend_origins()` before app construction. Test configured, unconfigured and comma-separated origins.
- **Estimated implementation effort:** Small
- **Dependencies:** None
- **Acceptance criteria:** CORS tests pass regardless of the developer shell environment and verify allowed, denied and comma-separated origin behavior.

### BE-AUD-009 - Broad cache refresh fallback catches unrelated exceptions

- **Category:** Reliability
- **Priority:** Medium
- **Resolution timing:** Next Section
- **Affected files:** `backend/src/voyager_tracker/services/horizons.py:392-414`
- **Relevant checklist requirement:** Section 8, cache successful results and controlled failure handling.
- **Evidence:** `_fetch_current_spacecraft_state()` is protected by `except Exception`, so stale data could be returned for programming, internal model or unexpected application defects rather than upstream/parsing failures.
- **Description:** A broad exception catches every failure raised during refresh and proceeds to stale fallback before re-raising.
- **Technical or scientific impact:** Defects may be masked as stale cache behavior, making them harder to detect and making stale status inaccurate.
- **Recommended corrective action:** Catch the known upstream/parsing categories (`httpx2.RequestError`, `httpx2.HTTPStatusError`, `HorizonsResponseError`, and `ValueError`/Pydantic validation) explicitly.
- **Estimated implementation effort:** Small
- **Dependencies:** None
- **Acceptance criteria:** A stale cache is returned only for a recognized upstream/parsing failure; unexpected exceptions propagate without stale fallback.

### BE-AUD-010 - Cross-cutting checklist status lags implemented tests

- **Category:** Documentation and traceability
- **Priority:** Medium
- **Resolution timing:** Before Proceeding - Recommended
- **Affected files:** `docs/03_checklists/00_backend_checklist.md:178-189`; `backend/tests/`
- **Relevant checklist requirement:** Section 12.
- **Evidence:** Cache, partial-failure, route and upstream tests now exist, but several section 12 items remain unchecked. No exact light-time known-input test is present beyond a schema fixture and a formula assertion.
- **Description:** The checklist is not a reliable traceability record of verification already present.
- **Technical or scientific impact:** Future work can accidentally duplicate tests or assume an implementation check has not been performed.
- **Recommended corrective action:** Update only items supported by the test suite. Keep the manual live-data procedure, gallery/timeline verification and capture validation unchecked until they are actually implemented or executed.
- **Estimated implementation effort:** Small
- **Dependencies:** None
- **Acceptance criteria:** Every checked section 12 item has a corresponding test or documented manual procedure, and no implemented test area remains omitted.

### BE-AUD-011 - Formatting and lint cleanup is pending

- **Category:** Code quality
- **Priority:** Low
- **Resolution timing:** Before Proceeding - Recommended
- **Affected files:** `backend/src/voyager_tracker/main.py:11`; `backend/src/voyager_tracker/core/config.py:30-33`
- **Relevant checklist requirement:** Section 2, configured Ruff lint and formatting checks.
- **Evidence:** `ruff check .` reported an E501 line-length violation in `main.py`. `ruff format --check .` reported `core/config.py` and main/config formatting adjustments were not fully present in the audit run.
- **Description:** The local quality gate is not currently green.
- **Technical or scientific impact:** Low immediate runtime impact, but CI and developer verification will fail.
- **Recommended corrective action:** Format the touched Python files and wrap the FastAPI description.
- **Estimated implementation effort:** Small
- **Dependencies:** None
- **Acceptance criteria:** `ruff check .` and `ruff format --check .` both pass locally and in CI.

### BE-AUD-012 - Immediate next action and README status language are stale

- **Category:** Documentation
- **Priority:** Low
- **Resolution timing:** Before Proceeding - Recommended
- **Affected files:** `docs/03_checklists/00_backend_checklist.md:221-224`; `README.md:96-107`
- **Relevant checklist requirement:** Section 9 and ongoing documentation.
- **Evidence:** The checklist still directs developers to begin section 5 even though sections 5-9 are implemented. README route text says `/api/images` and `/api/timeline` are design targets, which is accurate.
- **Description:** The roadmap's immediate next action is contradictory and may send a developer to reimplement completed work.
- **Technical or scientific impact:** Low technical risk, but documentation drift undermines incremental development and frontend handoff.
- **Recommended corrective action:** Set the immediate next action to section 10 or frontend planning, as appropriate, and keep route design-status wording synchronized with implementation.
- **Estimated implementation effort:** Small
- **Dependencies:** None
- **Acceptance criteria:** The immediate next action matches the first incomplete backend milestone and no implemented route is described as absent.

### BE-AUD-013 - Captured fixtures can still be overwritten before validation

- **Category:** Test reliability
- **Priority:** Low
- **Resolution timing:** Later Milestone
- **Affected files:** `backend/scripts/capture_horizons_fixture.py:29-55`
- **Relevant checklist requirement:** Section 12; BE-AUD-006.
- **Evidence:** The existing audit finding remains unresolved: capture does not validate the candidate ephemeris table before replacing a fixture.
- **Description:** A malformed success-shaped Horizons response could replace the existing fixture and cause later test failures.
- **Technical or scientific impact:** Lower impact while routine tests remain fixture-based and fixture refreshes are manual.
- **Recommended corrective action:** Validate target, table markers and expected rows before atomic fixture replacement.
- **Estimated implementation effort:** Small
- **Dependencies:** Existing parser/response validation
- **Acceptance criteria:** Invalid captures leave the existing fixture unchanged and return an explicit error; valid fixtures are capturable.
- **Justification for deferral:** Fixture refresh is a deliberate manual operation and is less critical than frontend route readiness.

## 6. Scientific and Numerical Verification Assessment

The Voyager 1 fixed fixture remains the strongest scientific verification: it contains two epochs and six vector components, and recorded parsing tests cover the values. Earth and Sun are kept separate, Earth coordinates are requested independently at Earth center, and geometric light time uses a labeled fixed constant. `hypot()` and Pydantic finite-value checks cover overflow at the public-model boundary.

Voyager 2 conventions are recognized in code and the live probe returned `-32` plus Sun-center and ICRF/KM-S markers, but no numeric Voyager 2 fixture establishes the trajectory values. This is a verification gap rather than evidence of incorrect values.

Existing future-UT restrictions, 1972 lower bounds and the 1981-2100 supported interval remain intentional for this development stage.

## 7. Testing and Quality Assessment

The local suite reports 79 passing tests. Tests cover health, schemas, vector magnitudes, Sun/Earth reports, Voyager 1/2 ID routing, combined partial failures, cache hits, stale fallback, invalid configuration values, CORS preflights and transport/parsing exceptions.

Missing or weak areas are:

- Independent numeric Voyager 2 fixture and official-output comparison.
- CORS tests isolated from process environment and import-time app state.
- Exact TTL and stale-age boundary tests beyond valid/invalid settings.
- A documented manual live-data verification procedure.
- A full live Uvicorn startup check for frontend browser execution.
- The capture script validation defined in BE-AUD-006.

Pyright passes. Ruff lint/format do not currently pass. The test suite is deterministic and primarily independent of live NASA/JPL access.

## 8. Technical Debt Assessment

The in-memory cache is a deliberate current-stage tradeoff: it is process-local, resets on worker restart and is not suitable for shared workers. That is consistent with the incremental roadmap.

The broad stale-fallback catch is the clearest immediate reliability debt. It should be narrowed before building dependent frontend refresh behavior.

The configuration module is a small stdlib approach that avoids `pydantic-settings`; this remains appropriate until environment configuration becomes sufficiently complex.

The monolithic Horizons service is still manageable for two spacecraft. Decomposition should wait until a third origin or spacecraft makes the service difficult to trace.

## 9. Development Readiness Assessment

**READY WITH CONDITIONS.** The backend can support frontend development now.

Before starting frontend implementation, preferably:

1. Obtain numeric Voyager 2 fixture verification.
2. Isolate CORS tests from process environment state.
3. Restore Ruff lint and formatting.
4. Correct the immediate-next-action documentation.

No blocking issue prevents creating a frontend or calling the existing spacecraft routes. The remaining frontend route-verification checkbox should stay unchecked until the frontend scaffold can make real browser requests.

## 10. Recommended Development Sequence

1. Restore the small lint/format quality gate.
2. Strengthen Voyager 2 verification with a recorded official-output fixture.
3. Isolate CORS tests and validate malformed origin settings.
4. Narrow stale fallback to recognized upstream/parsing errors.
5. Update section 12 and the immediate-next-action checklist after verified test coverage.
6. Begin the frontend against `/api/spacecraft` and `/api/spacecraft/{spacecraft_id}`.
7. Address fixture capture validation in section 12, then continue section 10.

## 11. Summary of Recommendations - Action Checklist

### 11.1 Required Before Proceeding

No blocking findings were identified.

### 11.2 Recommended Before Proceeding

- [ ] **[BE-AUD-007] [High]** Capture and independently verify Voyager 2 numeric fixture values.
- [ ] **[BE-AUD-008] [Medium]** Make CORS tests independent of import-time/process environment state.
- [ ] **[BE-AUD-010] [Medium]** Synchronize section 12 checklist status with implemented tests.
- [ ] **[BE-AUD-011] [Low]** Restore Ruff lint and formatting checks.
- [ ] **[BE-AUD-012] [Low]** Replace stale immediate-next-action and status documentation.

### 11.3 Address During the Next Checklist Section

- [ ] **[BE-AUD-009] [Medium]** Narrow stale cache fallback to recognized upstream and parsing failures.

### 11.4 Deferred to Later Development Milestones

- [ ] **[BE-AUD-013] [Low]** Validate captured ephemeris candidates before replacing fixtures - section 12.

### 11.5 Optional Improvements and Backlog

No additional findings were identified.
