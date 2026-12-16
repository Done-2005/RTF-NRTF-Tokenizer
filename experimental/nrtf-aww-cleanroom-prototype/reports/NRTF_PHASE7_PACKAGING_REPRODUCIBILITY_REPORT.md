# NRTF Phase 7 - Packaging and Reproducibility Report

**Date:** 2026-12-02T22:44:37.866178+00:00
**Result:** PACKAGING PASS / BYTE-REPRODUCIBILITY NOT ESTABLISHED

## Packaging validation
- Clean offline install: RC 0 (`evidence/phase7/logs/pip_install_clean.*`).
- Outside-source import: RC 0 (`evidence/phase7/logs/import_outside.*`), version 0.1.0.
- Wheel RECORD/METADATA present; members: ['nrtf_aww_cleanroom/__init__.py', 'nrtf_aww_cleanroom/tokenizer.py', 'nrtf_aww_cleanroom_prototype-0.1.0.dist-info/METADATA', 'nrtf_aww_cleanroom_prototype-0.1.0.dist-info/WHEEL', 'nrtf_aww_cleanroom_prototype-0.1.0.dist-info/top_level.txt', 'nrtf_aww_cleanroom_prototype-0.1.0.dist-info/RECORD']

## Independent builds (same controlled source state, temp copies)
| Build | Wheel SHA-256 | Sdist SHA-256 | RC |
|---|---|---:|---:|
| 1 | `7a32d17c21f37b40b7f18b522efd8eec909b6e5ec1834911960e184226683d9d` | `c09d1a0778b200c8794dd174147f19ed5351c0e693366e21ee016c0b26e2e3a7` | 0 |
| 2 | `7baee5ae71440b2239f7fa862415a2664b0ee6b7e2d0ea5482133b17f4e8ae47` | `757c7d58bfa9a3ec56bad9b36e47f78c9b05f559b75529819d3e96691b0c5a53` | 0 |

## Reproducibility finding
Artifacts are **not byte-identical** across independent builds. Inspection (`evidence/phase7/machine/build_repro_inspect.json`) shows timestamp differences in wheel dist-info entries (METADATA/WHEEL/top_level/RECORD) and sdist member mtimes/dir mtimes. No source-content differences were indicated by test/build success; difference attributed to build/archive timestamps/metadata.

## Claim
**Reproducible builds: NOT CLAIMED.** Packaging is valid; reproducibility requires timestamp normalization/SOURCE_DATE_EPOCH or equivalent controls, not applied here.
