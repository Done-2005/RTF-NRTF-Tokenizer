# NRTF Phase 6 - Packaging Validation Report

**Date:** 2026-12-02T22:29:06.184214+00:00
**Result:** PASS (executed)

## Build
- Command: `python -m build` (RC 0). Log: `evidence/test_logs/build.stdout.txt`, `build.stderr.txt`.
- Artifacts: `dist/nrtf_aww_cleanroom_prototype-0.1.0-py3-none-any.whl`, `dist/nrtf_aww_cleanroom_prototype-0.1.0.tar.gz`.

## Wheel metadata/RECORD
- has_metadata: True
- has_record: True
- record_lines: 6
- record_missing_files: []
- wheel_members: ['nrtf_aww_cleanroom/__init__.py', 'nrtf_aww_cleanroom/tokenizer.py', 'nrtf_aww_cleanroom_prototype-0.1.0.dist-info/METADATA', 'nrtf_aww_cleanroom_prototype-0.1.0.dist-info/WHEEL', 'nrtf_aww_cleanroom_prototype-0.1.0.dist-info/top_level.txt', 'nrtf_aww_cleanroom_prototype-0.1.0.dist-info/RECORD']

## Clean offline install (new prototype only)
- Temp venv install: `pip install --no-index --no-deps <wheel>` RC 0.
- Outside-source import: RC 0, version `0.1.0`.

## Isolation checks
- No dependency on original AWW package or RTF package.
- Original 0.1.0 wheel not installed/modified.

## Metadata note
License/distribution rights pending; package marked `Private :: Do Not Upload`. No LICENSE file claimed as approved distribution grant.
