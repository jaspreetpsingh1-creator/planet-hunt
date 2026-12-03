# Notes for Claude Code

## Project
Search public TESS light curves for transiting-planet candidates that the automated pipelines (SPOC, QLP) miss, focusing on single transits and long periods in full-frame-image (FFI) light curves. Owner: Jas. Personal astronomy project, not work. Sister project of pulsar-hunt.

## Conventions
- Python 3.11+, code lives in `src/planethunt/`, run modules with `python -m planethunt.<step>`.
- Raw downloads go in `data/raw/`, derived tables in `data/processed/`. Both are git-ignored; never commit FITS files.
- Candidate lists in `candidates/` ARE committed, so results are versioned.
- Keep each pipeline step runnable on its own and idempotent.

## Science guardrails
- Never call a signal a "discovery" or a "planet". Use "candidate" or "signal" with its S/N and vetting status.
- Before calling anything new, check it against the TOI and CTOI lists (ExoFOP) and known eclipsing binaries and variables.
- Vet every signal: odd/even depth, secondary eclipse, centroid shift, transit shape (V vs U), depth vs. stellar radius, nearby contaminating stars, momentum dumps and scattered light.
- Inject-and-recover synthetic transits to measure sensitivity before trusting any null or candidate.
- Only a CTOI submission to ExoFOP is a realistic end point; confirmation needs professional follow-up.
