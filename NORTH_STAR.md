# `GraderProof` — North Star & Decision Anchor

**Created:** December 19, 2026 · **Stage:** Day 1 (Layer 0 Foundation)  
**License:** Apache-2.0 · **Primary Category:** Benchmarks & RL Environments  
**Secondary:** AI Security / Alignment & Agent Infrastructure

## 1. Aims (Default Inferred Ranking: `A >= B ≈ C`)

1. **(A) Elite Frontier Company Career Signal:** Discover >= 5 genuinely unreported, responsibly disclosed grader-integrity or isolation defects across public RL/agent benchmarks, backed by deterministic replayable PoCs and honest non-strawman baselines.
2. **(B) Venture Wedge:** A vendor-neutral, tamper-evident pre-ingestion certification gate (`graderproof.certificate.v1` + GitHub Action) sitting between external RL-env vendors and frontier-lab buyers.
3. **(C) Real AI-Safety / Human Impact:** Cut reward-hacking-induced emergent misalignment (`arXiv:2511.18397`) and cyber-breakout risk (OpenAI ExploitGym, Jul 11–19, 2026) before training runs consume GPU clusters.

## 2. Exact Unsolved Gap (Anti-Reinvention Anchor)

We do **not** reinvent:
- `harbor lint` / `oracle` / `nop` structural checks (`harbor-framework/harbor`, `terminal-bench`).
- Runtime sandboxing (`UKGovernmentBEIS/inspect_ai` Docker/K8s/Proxmox + `sandbox_agent_bridge()`).
- Generic container/IaC CVE scanners (`Hadolint`, `Trivy`, `Dockle`, `Checkov`, `Semgrep`).
- LLM-driven benchmark red-teaming (`BenchJack`, `arXiv:2605.12673`, May 2026) or inline-LLM unit-test weakness auditing (`arXiv:2606.16062`, Harvard, Jun 2026).
- Post-hoc / online monitors (`TRACE`, `CATCH`, `HVTB`, `Verifier–Truth Gap` AWE metric).

**`GraderProof` owns:** a **zero-LLM-in-the-verdict-path CI/CD pre-ingestion certification engine** combining strict typed cross-framework Task/Grader IR + SHA-256 provenance pinning (`Layer 0`), cross-file static AST auditing (`Layer 1`), 12 standardized microVM negative-control probes (`Layer 2`), and an air-gapped LLM proposer whose proposals **only** flip verdicts when a delta-minimized PoC replays deterministically in a fresh microVM (`Layer 3`).

## 3. Explicit Non-Goals

- Detecting novel Linux kernel / hypervisor 0-days statically (handled by separate-kernel microVM isolation, not static claims).
- Proving arbitrary English-spec to code semantic equivalence (Rice's theorem; `GP-E15` is always explicitly marked partial / manual unless L3+witness covers it).
- Local untrusted exploit execution, local Docker builds, full local `--cov` suites, or local GPU training (workstation is 14 GB RAM + RTX 3050).
- Web dashboard or Rust rewrite in Stage 1.

## 4. Kill / Pivot Criteria (Evaluated at Stage 0 Call #10 & Day 10)

- **GO:** `>= 4/10` RL-env/eval engineers report a recent grader hack/leak slipping past current CI **and** `>= 2/10` agree to pilot on a task slice.
- **PIVOT WEDGE (Career Artifact Only):** `>= 8/10` confirm internal tools catch 95%+ with zero external tool budget, while real-corpus disclosures still land maintainer engagement -> finish public audit + Colab ablation, re-aim venture track.
- **KILL:** `>= 8/10` show zero pain **and** 60-task real corpus finds `< 2` genuine bugs missed by `B1 ∪ B2` **and** calibration recall `< 80%`.

## 5. Day-1 Environment & Credit Audit Log (Verified Dec 19, 2026)

| Asset | Local / Live Status | Action Needed |
| :--- | :--- | :--- |
| Local Python 3.12 (`uv`-compatible) | Installed (`Python 3.12.10` + `3.14.0` + `uv`) | Use `.venv` pinned to 3.12 for local targeted checks |
| Local `git` / `gh` / `mypy` | Installed | Use `gh` once owner approves public repo creation |
| Docker Desktop `docker` binary | Present (DO NOT run untrusted exploits or heavy builds locally!) | Cloud microVMs only for L2/L3 |
| Docker Sandboxes `sbx` CLI | **MISSING locally** | Owner: install `sbx`, verify `$200` balance, expiry, and `sbx flex` vs `sbx+` rate tier |
| `NEBIUS_API_KEY` | **NOT SET** in shell env | Owner: set locally (never commit!) + verify `/v1/models` and `$20` expiry/cap |
| Google Colab `200 CU` | Not probed on Day 1 (Stage 3 only, Days 11–14) | Owner: confirm expiry; run 10-min L4 CU/hr timing probe on Day 11 |
| Public GitHub repo | Not created yet | Owner approval before creating public repo & pushing |
