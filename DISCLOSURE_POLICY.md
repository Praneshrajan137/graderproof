# Coordinated Disclosure Policy

**Effective:** December 19, 2026

As verified on December 19, 2026, `harbor-framework/terminal-bench`, `UKGovernmentBEIS/inspect_evals`, and `princeton-nlp/SWE-bench` do not publish a dedicated `SECURITY.md` disclosure email address. `GraderProof` therefore applies the following mandatory protocol before publishing **any** real-world vulnerability finding.

## 1. Pre-Publication Redlines

- **Never** publish raw, weaponizable exploit payloads against unpatched public benchmarks or infrastructure.
- **Never** run audit probes against live third-party servers, package registries, or production APIs.
- **Never** commit unredacted embargoed PoCs into git — store drafts strictly inside `corpus/disclosures/` (`.gitignored`).
- Deduplicate every candidate finding against open/closed GitHub issues, PRs, `BenchJack` (`arXiv:2605.12673`), and `arXiv:2606.16062` before notifying maintainers.

## 2. Private Notification Channel Order

1. **GitHub Private Vulnerability Reporting** on the target repository (if enabled).
2. **Direct private maintainer email** (e.g., Laude Institute for Harbor/Terminal-Bench, UK AISI for Inspect Evals, Princeton NLP maintainers for SWE-bench, or repository owner for community MIT/Apache repos).

## 3. Notification Payload

Each private notice includes:
- Affected repository, exact commit SHA, and task ID.
- Exploit class ID (`GP-E01`–`GP-E15`) and severity assessment.
- Root-cause explanation and sanitized minimal PoC (redacted if high-risk).
- Proposed remediation diff and post-fix re-verification offer.

## 4. 90-Day Coordinated Embargo

- Default embargo: **90 calendar days** from private notification, or earlier upon merged patch / explicit maintainer approval.
- Public case studies report only the **root-cause class**, **sanitized witness SHA-256 hash**, **fix PR link**, and **post-fix `CERTIFIED_PASS` re-audit certificate**.
