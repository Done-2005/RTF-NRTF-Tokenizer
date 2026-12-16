# PUBLICATION_SAFETY_REDACTION_NOTE

This publication copy redacted local machine-specific absolute paths (e.g., `<local-user-path>/...`) and local usernames from some evidence/log/json/report files to avoid publishing private machine-specific paths.

- Original evidence files in the source workspace were NOT modified.
- Redaction was limited to replacing absolute local path prefixes with `<workspace>/` or `<user_home>/` placeholders.
- No measurement values, hashes of recorded artifacts, metrics, timestamps of recorded events, or scientific conclusions were changed.
- Because text content changed by redaction, SHA-256 manifests for affected publication packages were regenerated for this publication copy. Original manifests remain in the source workspace.

Affected areas: campaign logs/run_result/env/start/inventory files that embedded local execution paths; some report files in experimental prototype evidence.
