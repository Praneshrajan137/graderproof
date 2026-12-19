# Stage 0 Outreach Drafts (`LOCAL ONLY — NEVER SENT AUTOMATICALLY`)

All 5 messages below are **strictly drafts** for manual owner review before sending. Nothing in this repo sends emails, DMs, or GitHub issues automatically.

- Each message body is **<= 150 words**, concise and engineering-first, zero fabricated results.
- Replace every `[PLACEHOLDER: ...]` only **after** a real, verified, deduplicated finding or merged PR exists (and route live unfixed vulnerabilities strictly through `DISCLOSURE_POLICY.md` channels first!).

---

## Draft 1 — Harbor / Laude Institute (`@ryanmarten` / Discord `#terminal-bench`)

> **DRAFT — REVIEW & SEND MANUALLY**  
> **Channel:** Discord `#terminal-bench` or public GitHub issue (non-vulnerability only; use **PVR** for any live vuln). Per `CONTRIBUTING.md`: human-authored, validated, 1 finding per issue, tag `[metadata].author_github`.

Hi @ryanmarten — big fan of TB 4.x's `environment_mode = "separate"` move and the 25 static lint rules in `scripts/lint/rules/` + `/cheat`.

I'm building GraderProof (Apache-2.0), a small cross-framework pre-ingestion verifier focused on execution-path gaps that static regex rules miss — things in the family of PR #2060 (`pip install -r /app/requirements.txt` running as root inside the grading container).

I'm keeping any contribution strictly to one human-validated finding per issue with a clean repro and no duplication of existing rules.

[PLACEHOLDER: insert Day 7-8 verified finding or PR URL]

If a rule for that pattern belongs in `scripts/lint/rules/`, happy to send a small PR matching your conventions. Otherwise, one quick question: what's the last grader-integrity issue that slipped past the 25 rules and `/cheat` in the past 90 days?

---

## Draft 2 — Prime Intellect (`contact@primeintellect.ai`)

> **DRAFT — REVIEW & SEND MANUALLY**  
> **Channel:** `contact@primeintellect.ai` (public org profile email; use PVR/private email for any unfixed sandbox escape).

Hi Prime Intellect team,

Your May and August 2026 writeups on systematic reward hacking and offline sandbox escapes were sharp — especially how fast agents find cracks in task-level grading glue.

I'm building GraderProof (Apache-2.0), a deterministic CI pre-ingestion checker with zero LLM in the verdict path: typed task IR, cross-file static AST rules, and ephemeral microVM negative-control probes. I noticed `prime-tasks`, `verifiers`, and `community-environments` don't currently run a static grader-integrity CI step.

[PLACEHOLDER: insert Day 7-8 verified finding or PR URL]

I put together a small read-only audit note on `prime-tasks/datasets/programbench` plus a lightweight optional CI check concept for `verifiers`. Happy to share the diff if useful.

Out of curiosity: in the last 90 days, what's the most painful task-QA defect that passed normal pytest/ruff checks before you caught it?

---

## Draft 3 — Mercor / Deeptune (`Mercor-Intelligence/archipelago`)

> **DRAFT — REVIEW & SEND MANUALLY**  
> **Channel:** Public GitHub issue/PR on `Mercor-Intelligence/archipelago` (for non-vulnerability hygiene PRs only; check for private contact before posting any live security bug).

Hi Archipelago maintainers,

I spent time reading `grading/runner/` (`grading_entrypoint.py`, `validate.py`, `skip_rules.py`) and `examples/simple_task` — clean separation for snapshot-diff MCP grading.

I noticed the repo doesn't currently ship `.github/workflows/` checks for verifier validation hygiene, so I started an Apache-2.0 tool (GraderProof) to run deterministic static + negative-control checks across benchmark harnesses before tasks enter training.

[PLACEHOLDER: insert Day 7-8 verified finding or PR URL]

I kept the change small: a focused unit test covering validation/snapshot edge cases in `grading/runner/` without adding runtime dependencies or touching task semantics.

If you're open to external hygiene tests, I'd love feedback on whether this matches your internal QA workflow — and in the last 90 days, what kind of snapshot or verifier glitch cost your team the most re-grading time?

---

## Draft 4 — Halluminate (`wyatt@halluminate.ai`)

> **DRAFT — REVIEW & SEND MANUALLY**  
> **Channel:** `wyatt@halluminate.ai` (publicly listed on `github.com/Halluminate` org profile).

Hi Wyatt,

Desktop and browser RL gyms are notoriously hard to keep honest — agents poke at filesystem state, shared caches, and grading hooks far faster than manual QA spots them.

I'm building GraderProof (Apache-2.0), a deterministic pre-ingestion gate (zero LLM in the verdict path) combining cross-file static AST rules with isolated microVM negative-control probes (symlink gold reads, `conftest`/PATH shadows, direct reward-file writes, cross-run state bleed).

[PLACEHOLDER: insert Day 7-8 verified finding or PR URL]

I drafted a short offline verifier-integrity checklist tailored to desktop/browser gym graders (`WebBench` / `noodle-flights` patterns), designed to run in CI without touching live sites or credentials.

Would it be useful to send over? Separately, in the past 90 days, did any task batch get pulled after passing initial checks because a verifier leaked state or accepted a shortcut?

---

## Draft 5 — UK AISI / Inspect (`inspect_evals`)

> **DRAFT — REVIEW & SEND MANUALLY**  
> **Channel:** Non-vulnerability discussion/issue on `UKGovernmentBEIS/inspect_evals` (PRs restricted to `APPROVED_CONTRIBUTORS.md`; **route any live vulnerability exclusively to `security@meridianlabs.ai`** per `inspect_ai/SECURITY.md`).

Hi Inspect Evals maintainers,

Appreciate the clarity of your repo boundaries (`APPROVED_CONTRIBUTORS.md` and `inspect_ai/SECURITY.md` routing to `security@meridianlabs.ai`). Respecting both, I'm not opening unsolicited PRs or posting unpatched security details publicly.

I'm working on GraderProof (Apache-2.0), an offline, zero-LLM-in-the-verdict-path pre-ingestion auditor calibrated on 25 synthetic Harbor controls plus public Docker-backed `inspect_evals` tasks (excluding offsec/CTF/GPU/live-web suites). It specifically targets scorer/container boundary slips like the class fixed in PR #2710.

[PLACEHOLDER: insert Day 7-8 verified finding or PR URL]

If helpful, I can share the calibration matrix and a minimal repro writeup for discussion before any contributor request — and any live issue will go privately to `security@meridianlabs.ai`. In the last 90 days, what check has been hardest to automate when reviewing community-submitted Docker scorers?
