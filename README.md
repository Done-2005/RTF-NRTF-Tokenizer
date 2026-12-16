# RTF-NRTF-Tokenizer

This repository contains tokenizer deliverables related to the RTF/NRTF/TBAF research work.

## Contents

### `rtf_published/relational-token-framework/` (verified published package source)
- Source snapshot for **`relational-token-framework` v0.2.1** (RTF published package).
- This is the RTF tokenizer package used as the `rtf_published` arm in the TBAF campaign evidence.
- See `rtf_published/relational-token-framework/README.md` and package metadata for install/usage details.
- Package identity (campaign/audit): wheel SHA-256 `143e77ba...` as recorded in TBAF evidence (see TBAF-Evidence repo).

### `experimental/nrtf-aww-cleanroom-prototype/` (experimental prototype, NOT a release product)
- Independent clean-room AWW prototype (`nrtf-aww-cleanroom-prototype`, v0.1.0).
- **Status: internal research/evaluation prototype; rights/distribution review pending; NOT canonical NRTF/AWW; NOT a public product release.**
- Included for research traceability only and clearly separated from the published RTF package.
- Do **not** assume this prototype is identical to any final NRTF product.
- The TBAF campaign `aww_candidate` arm used a candidate AWW artifact recorded in TBAF-Evidence; see that evidence for exact identity.

## What this repository does NOT contain
- TBAF benchmarking framework source (see `TBAF-Benchmarking`).
- Campaign results/audit/manifests (see `TBAF-Evidence`).
- Large model checkpoints or training environments.

## Relationship
RTF/NRTF tokenizer products -> TBAF benchmarking framework -> TBAF research evidence -> research paper/figures.

## Integrity
Refer to TBAF-Evidence manifests and SHA-256 records for campaign-used artifact identities.

## Limitations
- RTF source-text round-trip is not supported (per RTF package/spec limitations).
- The AWW cleanroom prototype is experimental and not a released/canonical NRTF product.
- No claim of peer review or scientific acceptance is made by publication of this repository.
