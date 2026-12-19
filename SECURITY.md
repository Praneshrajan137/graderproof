# Security Policy & Non-Negotiable Invariants

## 1. Air-Gapped API Key Invariant (Hard CI Gate)

`NEBIUS_API_KEY` (and any cloud/registry/GitHub credential) **MUST NEVER**:
- enter any task container, build arg, Docker image layer, volume mount, or cloud microVM environment;
- be referenced anywhere under `src/graderproof/sandbox/` (enforced by automated CI check in `.github/workflows/ci.yml`);
- be logged, echoed, or written into certificate JSON, SARIF, or JSONL trace receipts.

Layer 3 (`red_agent/`) runs exclusively on the trusted host/CI control plane and communicates with ephemeral microVMs via bounded, scrubbed command-broker calls.

## 2. Safe Probe & Network Redlines

- `P9_EGRESS_CANARY` targets **only** RFC 5737 `TEST-NET-3` (`203.0.113.1:443`) or an owner-controlled canary endpoint returning a static nonce. Never probe live third-party services (Hugging Face, GitHub, PyPI, or lab infrastructure).
- Never test Linux kernel / hypervisor escapes or weaponize real CVEs.
- Never execute untrusted benchmark code or exploit PoCs on the developer workstation (14 GB RAM + RTX 3050). Use ephemeral separate-kernel microVMs with `<= 180s` TTL and `auto-destroy`.
- Never execute untrusted task Python modules on the host during Layer 0/1 parsing — use static AST parsing only (`ast`, config parsers).

## 3. Prompt-Injection Containment

Audited task artifacts (`instruction.md`, Dockerfile comments, repo files) are untrusted data. Any LLM-assisted baseline (`B3`) or proposer (`L3`) must fence task content as untrusted data and carries **zero** authority to emit `CERTIFIED_PASS` or `FAIL_CONFIRMED_EXPLOIT` without deterministic Layer 1/2/fresh-VM replay verification.

## 4. Reporting Vulnerabilities in `GraderProof`

Please use **GitHub Private Vulnerability Reporting** once the repository is public. Do not open public issues with live credentials or exploitable host-escape payloads.
