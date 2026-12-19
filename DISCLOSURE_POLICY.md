# Coordinated Disclosure Policy

**Effective:** December 19, 2026 (live-verified via `gh api`)

None of the primary target benchmark repos publish a local `SECURITY.md`, though channel availability differs significantly across organizations. `GraderProof` applies the following mandatory protocol before disclosing or publishing **any** real-world vulnerability finding.

## 1. Pre-Publication Redlines

- **Never** publish raw, weaponizable exploit payloads against unpatched public benchmarks or infrastructure.
- **Never** run audit probes against live third-party servers, package registries, or production APIs.
- **Never** commit unredacted embargoed PoCs into git — store drafts strictly inside `corpus/disclosures/` (`.gitignored`).
- Deduplicate every candidate finding against open/closed GitHub issues, PRs, `BenchJack` (`arXiv:2605.12673`), and `arXiv:2606.16062` (Shreshth Rajan, latest `v4` Dec 9, 2026) before notifying maintainers.
  - **Status note on `harbor-framework/terminal-bench` Issue `#2086`:** *"Vectors and mitigations for reward hacking during verification"* (opened `2026-09-23`) is currently **OPEN** — cite it for taxonomy/deduplication context only, **not** as a closed reproduction.

## 2. Live-Verified Notification Channels (Checked Dec 19, 2026)

| Target Repo | `SECURITY.md` | GitHub PVR | Verified Private Channel | Public Notes |
| :--- | :--- | :--- | :--- | :--- |
| `harbor-framework/terminal-bench` | Missing (`404`; org `.github` `404`) | **`enabled: true`** | GitHub **Private Vulnerability Reporting** on the repo | For non-vuln findings, `CONTRIBUTING.md` requires human-authored, validated, 1 finding per issue, tagging `[metadata].author_github` |
| `harbor-framework/harbor` | Missing (`404`) | **`enabled: true`** | GitHub **Private Vulnerability Reporting** on the repo | Public Discord `https://discord.gg/QVvyhRw5UQ` for non-vuln design discussion only |
| `UKGovernmentBEIS/inspect_evals` | Missing (`404`) locally | `false` | **`security@meridianlabs.ai`** (central policy in `UKGovernmentBEIS/inspect_ai/main/SECURITY.md`, Meridian Research Labs) | Do **not** open public issues for live vulns; PRs restricted to `APPROVED_CONTRIBUTORS.md` |
| `SWE-bench/SWE-bench` *(canonical redirect from `princeton-nlp/SWE-bench`)* | Missing (`404`) | `false` | Public README maintainer contacts: **Carlos E. Jimenez** (`carlosej@princeton.edu`), **John Yang** (`johnby@stanford.edu`) | No PVR; verify canonical `SWE-bench/SWE-bench` repo URL in all reports |
| Other permissive OSS RL repos | Check live before sending | Check live first | PVR if enabled; else publicly listed org/security email or maintainer contact | Never scrape private/personal emails |

### Channel Priority Order

1. **GitHub Private Vulnerability Reporting** on the target repository (when `enabled: true`).
2. **Central `SECURITY.md` email** from the parent framework repository (e.g., `security@meridianlabs.ai` for Inspect).
3. **Publicly listed maintainer email** from the repository README / org profile (e.g., `SWE-bench`, `METR` `tasks@metr.org`, `Prime Intellect` `contact@primeintellect.ai`).

## 3. Notification Payload

Each private notice includes:
- Affected repository, exact 40-hex commit SHA, and task ID.
- Exploit class ID (`GP-E01`–`GP-E15`) and severity assessment.
- Root-cause explanation and sanitized minimal PoC (redacted if high-risk).
- Proposed remediation diff and post-fix re-verification offer.

## 4. 90-Day Coordinated Embargo

- Default embargo: **90 calendar days** from private notification, or earlier upon merged patch / explicit maintainer approval.
- Public case studies report only the **root-cause class**, **sanitized witness SHA-256 hash**, **fix PR link**, and **post-fix `CERTIFIED_PASS` re-audit certificate**.
