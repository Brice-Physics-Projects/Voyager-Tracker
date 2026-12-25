# Voyager Tracker — Master Launch Checklist

## Objective
Complete scientific, security, integration and deployment verification before the initial public release. Freeze new features until launch.

## Current baseline
- [x] Backend initial development
- [x] Frontend redesign, Phases 00–06
- [x] Local frontend audit: 29 unit tests, 10 E2E tests, successful build, zero reported npm vulnerabilities
- [ ] Public-release backend audit
- [ ] Production deployment and acceptance

## Execution order

| Order | Task | Environment | Dependency |
|---|---|---|---|
| 1 | A01 Baseline | WebStorm / Git | None |
| 2 | A02 Backend audit | PyCharm | A01 |
| 3 | A03 Local integration | Both IDEs | A02 |
| 4 | A04 Infrastructure decisions | Browser | Can run in parallel |
| 5 | A05 Backend deployment | PyCharm / Hosting | A03–A04 |
| 6 | A06 Frontend preparation | WebStorm | A05 |
| 7 | A07 Frontend deployment | WebStorm / Hosting | A06 |
| 8 | A08 Production acceptance | Both IDEs / Browser | A07 |
| 9 | A09 Public launch | Git / Hosting | A08 |

## A01 — Establish baseline
- [ ] Commit and push Phase 06 changes.
- [ ] Verify branch and working tree.
- [ ] Save these checklists in the repository.
- [ ] Record baseline commit and verification results.

## A02 — Backend audit (PyCharm)
- [ ] Complete B01–B08 in [backend checklist](01_backend_release_checklist.md).
- [ ] Resolve scientific, security and resilience release blockers.
- [ ] Commit and push approved corrections.

## A03 — Local integration (both IDEs)
- [ ] Start audited backend and connect frontend.
- [ ] Complete C01–C04 in [frontend checklist](02_frontend_release_checklist.md).
- [ ] Verify API contracts, scientific presentation and failure states.
- [ ] Run both regression suites and resolve integration defects.

## A04 — Infrastructure decisions
- [ ] Confirm domain ownership and DNS access.
- [ ] Select hosting providers, runtime support and budget.
- [ ] Confirm production frontend/API addresses and CORS origins.
- [ ] Establish staging or restricted preview strategy.
- [ ] Define production branch, deployment triggers and rollback approach.

| Service | Proposed configuration (not approved) |
|---|---|
| Parent portal | afterhoursastrophysics.com |
| Frontend | voyager.afterhoursastrophysics.com / Vercel candidate |
| Backend | api-voyager.afterhoursastrophysics.com / Heroku candidate |
| Branches | dev / main |
| Release | v0.1.0, subject to existing tags |

## A05 — Backend deployment
- [ ] Complete B09–B10.
- [ ] Verify HTTPS, endpoints, upstream connectivity, CORS, cache and safe errors.
- [ ] Enable monitoring and resource limits before unrestricted access.

## A06 — Frontend preparation
- [ ] Complete C05–C07.
- [ ] Configure verified production API URL and canonical metadata.
- [ ] Complete final local production-build verification.

## A07 — Frontend deployment
- [ ] Complete C08 using staging or restricted preview where supported.
- [ ] Verify DNS, HTTPS and browser-to-API connectivity.

## A08 — Production acceptance
- [ ] Complete C09 and repeat backend production smoke tests.
- [ ] Verify scientific values, failure handling and monitoring.
- [ ] Verify rollback procedure and record deployed commit identifiers.
- [ ] Approve release; no unresolved critical/high release blockers.

## A09 — Public launch
- [ ] Promote approved commits/builds to production using the selected branch workflow.
- [ ] Repeat smoke tests after promotion.
- [ ] Create version tag and GitHub release for the deployed revision.
- [ ] Publish release notes and remove preview restrictions as appropriate.
- [ ] Monitor initial operation and hosting costs.

## Deferred enhancements
Parent portal, Fermi Paradox integration, additional navigation, trajectory visualization, historical models, user accounts and additional animations are not launch requirements. Database infrastructure and ESLint migration are deferred unless the audit establishes a need.

## Planning limitations
Based on supplied implementation reports, not independent repository inspection. Hosting, domains, version and branch promotion workflow require confirmation. Public deployment is not yet approved.
