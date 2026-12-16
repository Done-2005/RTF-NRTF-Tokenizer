# Phase 8 Wheel Identity Report

## NRTF/AWW clean-room wheel
- Path: `<workspace>/NRTF_AWW_CLEANROOM_IMPLEMENTATION_001/dist\nrtf_aww_cleanroom_prototype-0.1.0-py3-none-any.whl`
- SHA-256: `ce475cd380e04beaf452455b0790f353ae75675678816135b0bdfc6232f98c17`
- Size: 4949 bytes
- Name/version: `nrtf-aww-cleanroom-prototype==0.1.0`
- Requires-Python: `>=3.10`
- Requires-Dist: `None`
- RECORD present: True; missing files: []

## RTF frozen wheel
- Path: `<workspace>/RTF_NRTF_PHASE7_RTF_IMPLEMENTATION_001\dist_phase8\relational_token_framework-0.2.2rc1-py3-none-any.whl`
- SHA-256: `e1ffdb9bbf8e62897508259ba26e4df0806aafb70e196a3f1118698a30204b64`
- Size: 149429 bytes
- Name/version: `relational-token-framework==0.2.2rc1`
- Requires-Python: `>=3.10`
- Requires-Dist: `['torch; extra == "torch"', 'openpyxl; extra == "xlsx"', 'pytest; extra == "dev"']`
- RECORD present: True; missing files: []

## Protected pre/post hashes
- Original AWW 0.1.0: `4195c8685e1e59fb70d21671db5a2b96fd80c7ed1a8bea417df257acea501e84` (expected `4195c8685e1e59fb70d21671db5a2b96fd80c7ed1a8bea417df257acea501e84`)
- Frozen RTF 0.2.2-rc1: `e1ffdb9bbf8e62897508259ba26e4df0806aafb70e196a3f1118698a30204b64` (expected `e1ffdb9bbf8e62897508259ba26e4df0806aafb70e196a3f1118698a30204b64`)

## Notes
- NRTF wheel hash matches clean-room Phase 6/7 baseline; it is **not** the original AWW 0.1.0 hash.
- RTF wheel hash matches frozen requirement exactly; no rebuild/substitution.
