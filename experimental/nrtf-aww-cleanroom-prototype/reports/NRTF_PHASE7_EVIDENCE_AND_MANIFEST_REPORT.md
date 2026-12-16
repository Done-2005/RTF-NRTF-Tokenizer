# NRTF Phase 7 - Evidence and Manifest Report

**Date:** 2026-12-02T22:44:37.866178+00:00

## Manifests
- Preserved: `NRTF_PHASE6_EVIDENCE_MANIFEST.sha256` (untouched).
- Created: `NRTF_PHASE7_SOURCE_MANIFEST.sha256` (33 entries) - excludes volatile caches/build/egg-info/dist/phase7 generated evidence by classification.
- Created: `NRTF_PHASE7_EVIDENCE_MANIFEST.sha256` (48 entries) - includes phase7 evidence/reports/dist/manifests; excludes volatile caches/pyc/egg-info.

## Verification
- Source manifest bad entries: []
- Evidence manifest bad entries: []

## Classification
- Source: `src/`, `tests/`, `scripts/`, `pyproject.toml`, `README.md`, reports/manifests selected.
- Test evidence: `evidence/phase7/logs`, `evidence/phase7/machine`.
- Build outputs: `dist/` (included in evidence manifest, excluded from clean source manifest).
- Volatile/generated: `.pytest_cache`, `__pycache__`, `*.pyc`, `*.egg-info` excluded from clean source manifest.
