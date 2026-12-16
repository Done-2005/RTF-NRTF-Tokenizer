# Phase 8 Installation Report

## NRTF/AWW
- Wheel: `<workspace>/NRTF_AWW_CLEANROOM_IMPLEMENTATION_001/dist\nrtf_aww_cleanroom_prototype-0.1.0-py3-none-any.whl`
- SHA-256: `ce475cd380e04beaf452455b0790f353ae75675678816135b0bdfc6232f98c17`
- pip show/check/editable: RC 0 (see environment report/logs).
- Import verification: `nrtf_aww_cleanroom` resolved to site-packages in phase8 env.

## RTF
- Wheel: `<workspace>/RTF_NRTF_PHASE7_RTF_IMPLEMENTATION_001\dist_phase8\relational_token_framework-0.2.2rc1-py3-none-any.whl`
- SHA-256: `e1ffdb9bbf8e62897508259ba26e4df0806aafb70e196a3f1118698a30204b64`
- pip show/check/editable: RC 0.
- Initial import verification used wrong module name `relational_token_framework` (RC 1) — recorded as defect; corrected check used `import rtf` and resolved to site-packages when run from Phase 8 cwd.
- A workspace-root import check showed source-tree shadowing at `<workspace>/rtf`; adapters and workflow enforce site-packages import and were executed with `PYTHONPATH` cleared.

## Conclusion
Installation evidence is present for both wheels in separate clean venvs. RTF import-name confusion and workspace shadowing are documented defects/risks; the final workflow used installed site-packages modules.
