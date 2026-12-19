# Stage 0 Target Org Roster, Interview Script & Decision Matrix

**Verified:** December 19, 2026 (live `gh api` + official public sites only; **zero** private/scraped personal emails)  
**Operational Rule:** Every outreach message is human-reviewed and sent manually. No automated DMs, cold blasts, or unvalidated issue dumps.

---

## 1. Verified 10-Org Target Roster

| # | Org / Team | Public URLs & Publicly Listed Contacts | Best OSS-Contribution-First Hook | Repo / Channel Guardrails |
| :--- | :--- | :--- | :--- | :--- |
| 1 | **Mercor / Deeptune** | `https://github.com/Mercor-Intelligence`, `https://www.mercor.com/careers` (Deeptune RL envs / APEX-Agents) | Issue or unit-tested PR on `Mercor-Intelligence/archipelago` (`grading/runner/` snapshot-tamper / validation hygiene test) | No `.github/workflows/` currently; lead with a small reproducible hygiene PR |
| 2 | **Halluminate** | `https://github.com/Halluminate`, `https://halluminate.ai`, org profile public email `wyatt@halluminate.ai`, site onboarding `onboarding@halluminate.ai` | Offline verifier-integrity checklist / test targeting `Halluminate/WebBench` / `noodle-flights` & computer-use RL gyms | `WebBench` is CSV data only; frame around offline grader verification for desktop/browser gyms |
| 3 | **Reific (YC F26)** | `https://reific.co`, YC profile (temporal / outcome-graded RL envs) | Short public writeup or static rule spec for timestamp & lookahead-leakage auditing in clocked/time-series RL graders | `github.com/reific` is empty / unverified affiliation — do **not** treat it as their org |
| 4 | **Epsilab (YC F26)** | `https://github.com/EpsilabAI` (`blog=epsilab.com`, public email `hello@epsilab.ai`), `https://epsilab.com` | Zero-exploit L1+L2 state-integrity harness example tailored to multi-app enterprise simulation snapshot graders | **WARNING:** Verified org is **`EpsilabAI`** — **NOT** unrelated French Microsoft student lab `github.com/EPSILab`! |
| 5 | **Plover Labs (YC F26)** | `https://github.com/Plover-Labs` (`fledge`, `visual-utils`), `https://ploverlabs.ai`, `https://ploverlabs.ai/careers`, public email `research@ploverlabs.ai` | Deterministic fail-closed merge-gate rule pack emitting `graderproof.certificate.v1` SHA-256 receipts aligned to autonomous merge gates | Keep strictly technical around deterministic merge-gate receipts |
| 6 | **Prime Intellect** | `https://github.com/PrimeIntellect-ai`, public org email `contact@primeintellect.ai`, `https://www.primeintellect.ai/careers`, `https://discord.com/invite/primeintellect` | Optional CI check PR for `PrimeIntellect-ai/verifiers` or `community-environments` + verified QC report on `prime-tasks/datasets/programbench` | Reference their May/Aug 2026 posts (*Systematic Reward Hacking*, *Universal Offline Sandbox Escape*); no static reward-hack CI today |
| 7 | **Harbor / Laude Institute** | `https://github.com/harbor-framework`, `https://github.com/laude-institute`, `https://harborframework.com/`, `https://www.tbench.ai/`, `https://laude.org`; leadership handles `@ryanmarten`, `@alexgshaw`, `@andyk`, `@ludwigschmidt`; Discords `https://discord.gg/ZvcWupVXjz` (`#terminal-bench`, `#tb-tasks`) & `https://discord.gg/QVvyhRw5UQ`; Thu 9am PT weekly meeting | One human-validated issue/PR extending `terminal-bench/scripts/lint/rules/` complementing their **25 existing rules** & `/cheat` (zero duplication) | **PVR `enabled: true`** for live vulns (`SECURITY.md` missing). `CONTRIBUTING.md`: human-authored, validated, 1 finding/issue, tag `[metadata].author_github` |
| 8 | **UK AISI / Inspect** | `https://github.com/UKGovernmentBEIS/inspect_ai`, `https://github.com/UKGovernmentBEIS/inspect_evals`, `https://inspect.aisi.org.uk/`, `https://www.aisi.gov.uk/careers`, Generality Labs `https://generality.org/`, README inquiry form, `MAINTAINERS.md` (`@eleweek`, `@jrh-mann`, `@JustinOlive`, `@MattFisher`, `@ItsTania`) | Reproducible scorer / Docker-isolation issue & discussion on `inspect_evals` | **PVR `false`**; live vulns **only** via **`security@meridianlabs.ai`** (`inspect_ai/SECURITY.md`). PRs restricted to `APPROVED_CONTRIBUTORS.md` |
| 9 | **METR** | `https://github.com/METR`, `https://metr.org`, `https://metr.org/careers` (`hiring@metr.org`), public `RE-Bench` task-integrity contact `tasks@metr.org` | Calibration report (L1+L2 dynamic probe FN/FPR on open Inspect tasks, zero live-task leaks) | `RE-Bench` and `inspect-tasks-public` are **archived**; route any task-integrity finding exclusively to `tasks@metr.org` |
| 10 | **SWE-bench / OSS RL** | `https://github.com/SWE-bench` (canonical redirect from `princeton-nlp/SWE-bench`), `https://swebench.com/`, `SWE-bench/SWE-smith/blob/main/CONTRIBUTING.md`; README contacts `carlosej@princeton.edu`, `johnby@stanford.edu` | Clean unit-tested PR/issue hardening `SWE-bench/SWE-smith` `swesmith/harness/grading.py` edge cases | **PVR `false`**, no `SECURITY.md`; send live vulns directly to README contacts (never public issues) |

*Additional OSS benchmark note:* `hud-evals/hud-python` enforces `.github/workflows/contribution-gate.yml` (closes PRs lacking an actionable issue).

---

## 2. The 7 90-Day Past-Behavior Interview Questions

*Goal: extract real recent incidents, workflows, and budget ownership — never pitch the roadmap or ask hypothetical "would you buy" questions.*

1. **Last escape:** *In the last 90 days, walk me through the most recent task or RL environment that passed your CI/lint checks and still let a shortcut, leak, or bad patch score reward.*
2. **Detection lag:** *How did you actually catch that incident (human review, cheat trial, training collapse, external issue), and roughly how long had the task been live?*
3. **Current merge gate:** *Before a new or vendor-supplied task enters training today, which automated checks run in CI — and which ones fail closed vs. warn only?*
4. **Vendor/batch rejection:** *In the last 90 days, did you reject or quarantine a task batch specifically for grader-integrity or isolation defects? What evidence did you need to justify rejecting it?*
5. **Time sink:** *Where did the most engineering hours go during your last benchmark QA or re-grading incident (Docker repros, triaging false positives, patching verifiers, rerunning evals)?*
6. **Real spend/ownership:** *In the last 90 days, did you build internally, hire contractors, or pay for any external tooling for task/grader QA — and who owns that budget or headcount?*
7. **External PR bar:** *Tell me about the last task-hygiene issue or PR from outside your team that you actually merged. What made it worth merging instead of closing?*

---

## 3. Binary GO / PIVOT / KILL Decision Matrix

Evaluated at **Stage 0 Call #10** and **Day 10** (aligned with `NORTH_STAR.md` §4). Every condition is strictly binary:

| Outcome | Required Conditions (Boolean) | Next Action |
| :--- | :--- | :--- |
| **GO** *(Career + Venture Wedge)* | `(>= 4/10 engineers report a recent grader hack/leak slipping past current CI)` **AND** `(>= 2/10 agree to pilot GraderProof on a real task slice)` | Build GitHub Action pre-ingestion gate (`graderproof.certificate.v1` receipts), run pilots, continue responsible disclosures |
| **PIVOT WEDGE** *(Career Artifact Only)* | `(>= 8/10 confirm internal tools catch 95%+ with zero external tool budget)` **AND** `(real-corpus disclosures earn maintainer engagement/merges)` | Drop vendor SaaS pitch; double down on public audit, merged OSS fixes, and Colab ablation artifact for frontier eval/security roles |
| **KILL** *(Stop & Re-scope)* | `(>= 8/10 report zero pain)` **AND** `(60-task real corpus finds < 2 genuine bugs missed by B1 ∪ B2)` **AND** `(calibration recall < 80%)` | Publish honest negative result post-mortem, archive repo cleanly, redirect effort to a higher-signal bottleneck |
| **EXTEND EVIDENCE** *(If none above triggers)* | Mixed signals (e.g., high real-corpus yield but `< 2/10` pilot agreements) | Complete pending coordinated disclosures and run 5 targeted follow-up calls with teams matching observed defect classes |
