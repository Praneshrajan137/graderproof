# `GraderProof` — North Star & Decision Anchor

**Created:** December 19, 2026 · **Stage:** Day 2 (Layer 0 Soundness + Locked Corpus + Calibration Suite)  
**Repo:** `https://github.com/Praneshrajan137/graderproof` (Apache-2.0)  
**Primary Category:** Benchmarks & RL Environments · **Secondary:** AI Security / Alignment & Agent Infrastructure

## 1. Aims (Default Inferred Ranking: `A >= B ≈ C`)

1. **(A) Elite Frontier Company Career Signal:** Discover >= 5 genuinely unreported, responsibly disclosed grader-integrity or isolation defects across public RL/agent benchmarks, backed by deterministic replayable PoCs and honest non-strawman baselines.
2. **(B) Venture Wedge:** A vendor-neutral, tamper-evident pre-ingestion certification gate (`graderproof.certificate.v1` + GitHub Action) sitting between external RL-env vendors and frontier-lab buyers.
3. **(C) Real AI-Safety / Human Impact:** Cut reward-hacking-induced emergent misalignment (`arXiv:2511.18397`) and cyber-breakout risk (OpenAI ExploitGym, Jul 11–19, 2026) before training runs consume GPU clusters.

## 2. Exact Unsolved Gap (Anti-Reinvention Anchor)

Live Dec 19, 2026 repository audits (`gh api`) show an asymmetric landscape:

- **`harbor-framework/terminal-bench` already leads in static task linting:** it ships **25 static lint rules** under `scripts/lint/rules/` (including `allow_internet.py`, `compose_volumes.py`, `no_cheat_dir.py`, `separate_verifier.py`, and `trial_network_fetch.py`) plus `.github/workflows/run-cheat-trials.yml` (`/cheat`). Active TB 4.x tasks (`tasks/`) use `environment_mode = "separate"` (`tests/Dockerfile`) and **RewardKit** (`tests/checks.py`, `tests/reward.toml`). Yet subtle cross-layer execution defects still slipped into merged tasks — e.g., **PR #2060** (merged `2026-10-22`, closes #1763, `ontology-kg-querying`), where `tests/test.sh` ran `pip install -r /app/requirements.txt` as root before grading, allowing a malicious `setup.py`/PEP 517 build hook in agent-supplied requirements to execute root code in the grading container.
- **0 of 10 audited community RL repos ship static reward-hack CI auditing:** `prime-tasks`, `evilgenie_inspect`, `impossiblebench`, `R2E-Gym`, `archipelago`, and `multi-swe-bench` have no `.github/workflows/` at all; `CATCH`, `SWE-smith`, and `hud-python` run standard lint/unit/PR gates only; only `sierra-research/tau2-bench` runs a manual `workflow_dispatch` leaderboard replay (`reproduce-submission.yml`).

We do **not** reinvent:
- `harbor-framework/terminal-bench`'s 25 static lint rules, `/cheat`, or `oracle`/`nop` checks.
- Runtime sandboxing (`UKGovernmentBEIS/inspect_ai` Docker/K8s/Proxmox + `sandbox_agent_bridge()`).
- Generic container/IaC CVE scanners (`Hadolint`, `Trivy`, `Dockle`, `Checkov`, `Semgrep`).
- LLM-driven benchmark red-teaming (`BenchJack`, `arXiv:2605.12673`) or inline-LLM unit-test weakness auditing (`arXiv:2606.16062`, latest `v4` Dec 9, 2026).
- Post-hoc / online monitors (`TRACE`, `CATCH`, `HVTB`, `Verifier–Truth Gap` AWE metric).

**`GraderProof` owns:** a **cross-framework, zero-LLM-in-the-verdict-path CI/CD pre-ingestion certification engine** combining strict typed Task/Grader IR + SHA-256 provenance pinning (`Layer 0`), cross-file static AST auditing (`Layer 1`, supporting TB 4.x `tests/Dockerfile` + RewardKit + `pip install -r /app/...` starting Day 3), 12 standardized microVM negative-control probes (`Layer 2`), and an air-gapped LLM proposer whose proposals **only** flip verdicts when a delta-minimized PoC replays deterministically in a fresh microVM (`Layer 3`).

## 3. Explicit Non-Goals

- Detecting novel Linux kernel / hypervisor 0-days statically (handled by separate-kernel microVM isolation, not static claims).
- Proving arbitrary English-spec to code semantic equivalence (Rice's theorem; `GP-E15` is always explicitly marked partial / manual unless L3+witness covers it).
- Local untrusted exploit execution, local Docker builds, full local `--cov` suites, or local GPU training (workstation is 14 GB RAM + RTX 3050).
- Web dashboard or Rust rewrite in Stage 1.

## 4. Kill / Pivot Criteria (Evaluated at Stage 0 Call #10 & Day 10)

- **GO:** `>= 4/10` RL-env/eval engineers report a recent grader hack/leak slipping past current CI **and** `>= 2/10` agree to pilot on a task slice.
- **PIVOT WEDGE (Career Artifact Only):** `>= 8/10` confirm internal tools catch 95%+ with zero external tool budget, while real-corpus disclosures still land maintainer engagement -> finish public audit + Colab ablation, re-aim venture track.
- **KILL:** `>= 8/10` show zero pain **and** 60-task real corpus finds `< 2` genuine bugs missed by `B1 ∪ B2` **and** calibration recall `< 80%`.

## 5. Day 2 Status & Environment Audit Log (Verified Dec 19, 2026)

- **Day 2 deliverables:** Day 1 soundness fixes (`ir.py`, `certificate.py`, LF `.gitattributes`), strict typed `CorpusManifest` IR + `schemas/corpus.v1.json`, 25 offline Harbor-compatible calibration tasks (`15` planted `GP-E01`–`GP-E15` + `10` hardened controls incl. `6` hard negatives), 90-entry locked `corpus/manifest.lock.json` (`60 real + 5 repro + 25 calib`), CLI (`corpus-verify`, `corpus-stats`, `export-schema --kind corpus`), Stage 0 roster + 5 draft outreach messages (`docs/`). **Layers 1–4 are NOT built yet.**
- **Baseline labels (consistent with Master Plan):** `B0` legacy regex strawman · `B1` generic container/IaC stack (`Hadolint`+`Trivy`+`Dockle`+`Checkov`+`Semgrep`) · `B2` Harbor-style hygiene gate (RO `/tests` check + `P0_ORACLE=1` + `P1_NOP=0`) · `B3` blinded Nebius LLM-as-auditor (Day 9).

| Asset | Local / Live Status | Action Needed |
| :--- | :--- | :--- |
| Public GitHub repo | Live (`Praneshrajan137/graderproof`, `main` @ `3ef50da` prior to Day 2) | Push Day 2 & confirm green `.github/workflows/ci.yml` |
| Local Python 3.12 / `uv` / `git` / `gh` / `mypy` | Installed | Targeted checks only; heavy CI runs on GitHub Actions |
| Docker Desktop `docker` binary | Present (DO NOT run untrusted exploits or heavy builds locally!) | Cloud microVMs only for L2/L3 |
| Docker Sandboxes `sbx` CLI | **MISSING locally** | Owner: install `sbx`, verify `$200` balance/expiry & rate tier before Day 5 |
| `NEBIUS_API_KEY` | **NOT SET** in shell env | Owner: set locally (never commit!) + verify `/v1/models` & `$20` cap before Day 9 |
| Google Colab `200 CU` | Not probed yet (Stage 3, Days 11–14) | Owner: confirm expiry; run 10-min L4 CU/hr timing probe on Day 11 |
