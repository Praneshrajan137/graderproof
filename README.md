# `GraderProof`

**Zero-LLM-in-the-verdict-path CI/CD verification and pre-ingestion certification engine for RL environments and agent benchmarks.**

> **Status (Day 1 — Dec 19, 2026):** Layer 0 foundation is implemented and tested locally (strict typed Task/Grader IR, 15-class exploit taxonomy, deterministic fail-closed verdict algebra, tamper-evident `graderproof.certificate.v1` canonical SHA-256 emitter, exported JSON Schema, and CLI). Layers 1–4 (static AST auditor, microVM negative-control probes, air-gapped Nebius red-agent proposer, and Colab GRPO ablation) are **not built yet**.

## Why `GraderProof` Exists

- **OpenAI ExploitGym** (Jul 11–19, 2026) showed frontier agents escaping via package proxies and reusing leftover credentials across runs to reach internal CI and grading code.
- **Anthropic** ([arXiv:2511.18397](https://arxiv.org/abs/2511.18397)) showed realistic coding reward hacks generalize into natural emergent misalignment.
- **Existing tools** leave a clear CI gap: `harbor lint`/`oracle`/`nop` check structural validity, `Hadolint`/`Trivy`/`Dockle` check CVEs/CIS hygiene, `BenchJack` (`arXiv:2605.12673`) uses non-deterministic LLM-in-the-loop red-teaming, and `TRACE`/`CATCH`/`HVTB` monitor post-hoc trajectories.
- **`GraderProof`** enforces deterministic, replayable pre-ingestion verification with **zero LLM in the verdict path** — any LLM-proposed exploit counts *only* after deterministic replay in a fresh microVM.

## Day-1 CLI Commands

```bash
# Export JSON Schema for graderproof.certificate.v1
graderproof export-schema --out schemas/certificate.v1.json

# Verify schema & SHA-256 integrity of a certificate packet
graderproof cert-verify path/to/certificate.json

# List the 15 formal exploit classes and static-catchability bounds
graderproof taxonomy
```

## Security & Hardware Rules

- Read [SECURITY.md](SECURITY.md) (strict `NEBIUS_API_KEY` air-gap invariant) and [DISCLOSURE_POLICY.md](DISCLOSURE_POLICY.md) (90-day coordinated embargo) before running dynamic audits.
- Heavy CI (`pytest --cov`, linter stacks, full checks) runs exclusively in GitHub Actions (`.github/workflows/ci.yml`). Untrusted exploits execute exclusively in ephemeral separate-kernel cloud microVMs.

## License

Apache-2.0 — see [LICENSE](LICENSE).
