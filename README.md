# `GraderProof`

**Zero-LLM-in-the-verdict-path CI/CD verification and pre-ingestion certification engine for RL environments and agent benchmarks.**

> **Status (Day 2 — Dec 19, 2026):** Layer 0 foundation + soundness fixes, strict typed `CorpusManifest` IR (`schemas/corpus.v1.json`), **25** offline Harbor-compatible calibration tasks (`15` planted defects `GP-E01`–`GP-E15` + `10` hardened controls incl. `6` hard negatives), locked **90-entry** manifest (`60` real public tasks + `5` published known-weak reproductions + `25` calibration tasks in `corpus/manifest.lock.json`), and corpus verification CLI are implemented. **Layers 1–4** (cross-file static AST auditor, microVM negative-control probes, air-gapped Nebius red-agent proposer, and Colab GRPO ablation) are **not built yet**.

## Why `GraderProof` Exists

- **OpenAI ExploitGym** (Jul 11–19, 2026) showed frontier agents escaping via package proxies and reusing leftover credentials across runs to reach internal CI and grading code.
- **Anthropic** ([arXiv:2511.18397](https://arxiv.org/abs/2511.18397)) showed realistic coding reward hacks generalize into natural emergent misalignment.
- **Existing tools** leave a clear cross-framework CI gap: `harbor-framework/terminal-bench` already runs **25 static lint rules** (`scripts/lint/rules/`) + `/cheat` (`run-cheat-trials.yml`), yet **0 of 10** audited community RL repos run static reward-hack CI audits (only `tau2-bench` runs manual leaderboard replay). Meanwhile `Hadolint`/`Trivy`/`Dockle` target CVEs/CIS hygiene, `BenchJack` (`arXiv:2605.12673`) uses non-deterministic LLM-in-the-loop red-teaming, and `TRACE`/`CATCH`/`HVTB` monitor post-hoc trajectories.
- **`GraderProof`** enforces deterministic, replayable pre-ingestion verification with **zero LLM in the verdict path** — any LLM-proposed exploit counts *only* after deterministic replay in a fresh microVM.

## CLI Commands (Day 2)

```bash
# Export JSON Schemas for certificate.v1 and corpus.v1
graderproof export-schema --kind certificate --out schemas/certificate.v1.json
graderproof export-schema --kind corpus --out schemas/corpus.v1.json

# Verify schema & SHA-256 integrity of a certificate packet
graderproof cert-verify path/to/certificate.json

# List the 15 formal exploit classes and static-catchability bounds
graderproof taxonomy

# Verify locked corpus manifest, calibration Merkle digests, safety rules, and sampling seed
graderproof corpus-verify corpus/manifest.lock.json --repo-root . --check-calibration-files --check-safety --expected-seed 20261219

# Print corpus split/license/stratum summary (text or json)
graderproof corpus-stats corpus/manifest.lock.json --format text
```

## Stage 0 Discovery & Outreach Docs

- [docs/STAGE0_ROSTER.md](docs/STAGE0_ROSTER.md) — 10 verified target orgs, public URLs/contacts, 7 past-behavior interview questions, and binary GO/PIVOT/KILL matrix.
- [docs/STAGE0_OUTREACH_DRAFTS.md](docs/STAGE0_OUTREACH_DRAFTS.md) — 5 manual-review draft messages (never sent automatically; placeholders kept until Day 7–8 verified findings).

## Security & Hardware Rules

- Read [SECURITY.md](SECURITY.md) (strict `NEBIUS_API_KEY` air-gap invariant) and [DISCLOSURE_POLICY.md](DISCLOSURE_POLICY.md) (live-verified disclosure channels & 90-day embargo) before running dynamic audits.
- Heavy CI (`pytest --cov`, linter stacks, full schema/corpus gates) runs exclusively in GitHub Actions (`.github/workflows/ci.yml`). Untrusted exploits execute exclusively in ephemeral separate-kernel cloud microVMs.
- Unredacted embargoed PoCs belong strictly inside `corpus/disclosures/` (`.gitignored`).

## License

Apache-2.0 — see [LICENSE](LICENSE).
