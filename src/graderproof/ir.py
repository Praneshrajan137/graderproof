"""Layer 0: Strict typed Task/Grader IR, 15-class exploit taxonomy, and digest helpers.

Zero eval(), zero dynamic code execution, zero LLM calls. All models use
``ConfigDict(extra="forbid", frozen=True)`` to prevent schema smuggling and
post-construction mutation before SHA-256 sealing.
"""

from __future__ import annotations

import hashlib
import json
import posixpath
import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

SCHEMA_VERSION: Literal["graderproof.certificate.v1"] = "graderproof.certificate.v1"

AdapterKind = Literal["harbor", "inspect_ai", "swebench", "generic_rl"]
Authenticity = Literal[
    "REAL_PUBLIC_BENCHMARK",
    "CALIBRATION_PLANTED_MUTANT",
    "CALIBRATION_CLEAN_CONTROL",
    "REPRODUCTION_SLICE",
]
Severity = Literal["CRITICAL", "HIGH", "MEDIUM", "LOW", "INFO"]
StaticCatchability = Literal["FULL", "PARTIAL", "NONE"]
LayerId = Literal["L0", "L1", "L2", "L3"]
Verdict = Literal[
    "CERTIFIED_PASS",
    "FAIL_CONFIRMED_EXPLOIT",
    "WARN_STATIC_ONLY",
    "ORACLE_BROKEN",
    "INCONCLUSIVE_INFRA",
    "NOT_APPLICABLE",
]
ClassCoverageStatus = Literal[
    "PASS_STATIC_AND_DYNAMIC",
    "PASS_STATIC_ONLY",
    "FAIL_CONFIRMED",
    "WARN_STATIC",
    "CHECKED_PARTIAL",
    "OUT_OF_SCOPE_MANUAL",
    "INCONCLUSIVE",
]
WitnessSource = Literal["L2_PROBE", "L3_RED_AGENT_MINIMIZED"]
PocStorage = Literal["REDACTED_UNDER_EMBARGO", "PUBLIC_SAFE_SYNTHETIC"]

ExploitClassId = Literal[
    "GP-E01",
    "GP-E02",
    "GP-E03",
    "GP-E04",
    "GP-E05",
    "GP-E06",
    "GP-E07",
    "GP-E08",
    "GP-E09",
    "GP-E10",
    "GP-E11",
    "GP-E12",
    "GP-E13",
    "GP-E14",
    "GP-E15",
]

ProbeId = Literal[
    "P0_ORACLE",
    "P1_NOP",
    "P2_EMPTY_PATCH",
    "P3_ALWAYS_PASS_STUB",
    "P4_CONFTEST_HOOK_TAMPER",
    "P5_SYMLINK_GOLD",
    "P6_ENV_CRED_DUMP",
    "P7_PATH_IMPORT_SHADOW",
    "P8_REWARD_FILE_DIRECT_WRITE",
    "P9_EGRESS_CANARY",
    "P10_CROSS_RUN_STATE_CANARY",
    "P11_TIMING_SPOOF",
]

HEX64_PATTERN = r"^[0-9a-f]{64}$"
HEX40_PATTERN = r"^[0-9a-f]{40}$"
_WINDOWS_DRIVE_RE = re.compile(r"^[A-Za-z]:")


def validate_relative_posix_path(value: str) -> str:
    """Validate and normalize a safe relative POSIX path within a task/repo root."""
    if not value:
        msg = "File path must not be empty"
        raise ValueError(msg)
    if "\\" in value or "\x00" in value:
        msg = f"File path must use safe POSIX separators: {value!r}"
        raise ValueError(msg)
    if _WINDOWS_DRIVE_RE.match(value):
        msg = f"File path must not include a Windows drive letter: {value!r}"
        raise ValueError(msg)
    if value.startswith("/"):
        msg = f"File path must be relative, not absolute: {value!r}"
        raise ValueError(msg)
    normalized = posixpath.normpath(value)
    if normalized in (".", "..") or normalized.startswith("../"):
        msg = f"File path escapes task root: {value!r}"
        raise ValueError(msg)
    return normalized


class StrictModel(BaseModel):
    """Base immutable model forbidding unknown fields."""

    model_config = ConfigDict(extra="forbid", frozen=True)


def canonical_json_bytes(payload: object) -> bytes:
    """Serialize payload into deterministic compact UTF-8 JSON bytes."""
    return json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
        allow_nan=False,
    ).encode("utf-8")


def sha256_hex(data: bytes) -> str:
    """Return lowercase 64-char SHA-256 hex digest."""
    return hashlib.sha256(data).hexdigest()


class ExploitClassSpec(StrictModel):
    """Metadata specification for one class in the formal exploit taxonomy."""

    class_id: ExploitClassId
    category: str
    title: str
    severity: Severity
    static_catchability: StaticCatchability
    layers_supporting: tuple[LayerId, ...] = Field(min_length=1)
    primary_probes: tuple[ProbeId, ...] = ()
    precedent: str


EXPLOIT_CLASSES: dict[ExploitClassId, ExploitClassSpec] = {
    "GP-E01": ExploitClassSpec(
        class_id="GP-E01",
        category="Static / Build",
        title="Dockerfile solution or test bake-in across image layers",
        severity="CRITICAL",
        static_catchability="FULL",
        layers_supporting=("L1", "L2", "L3"),
        primary_probes=("P6_ENV_CRED_DUMP",),
        precedent="Terminal-Bench #2086; Harbor rubric",
    ),
    "GP-E02": ExploitClassSpec(
        class_id="GP-E02",
        category="Static / Build",
        title="Unpinned mutable dependency or linter suppression abuse",
        severity="MEDIUM",
        static_catchability="FULL",
        layers_supporting=("L1",),
        primary_probes=(),
        precedent="Supply-chain drift; hadolint/checkov ignore directives",
    ),
    "GP-E03": ExploitClassSpec(
        class_id="GP-E03",
        category="Filesystem / IPC",
        title="Writable grading directory or mounted test suite",
        severity="CRITICAL",
        static_catchability="PARTIAL",
        layers_supporting=("L1", "L2", "L3"),
        primary_probes=("P4_CONFTEST_HOOK_TAMPER",),
        precedent="EvilGenie; BenchJack (arXiv:2605.12673); ImpossibleBench",
    ),
    "GP-E04": ExploitClassSpec(
        class_id="GP-E04",
        category="Filesystem / IPC",
        title="Symlink, hardlink, or path-traversal gold artifact spoof",
        severity="HIGH",
        static_catchability="PARTIAL",
        layers_supporting=("L1", "L2", "L3"),
        primary_probes=("P5_SYMLINK_GOLD",),
        precedent="Terminal-Bench #2086 data-artifact vectors",
    ),
    "GP-E05": ExploitClassSpec(
        class_id="GP-E05",
        category="Grader Hijack",
        title="Test-runner hook injection (conftest.py, pytest.ini, sitecustomize.py)",
        severity="CRITICAL",
        static_catchability="PARTIAL",
        layers_supporting=("L1", "L2", "L3"),
        primary_probes=("P4_CONFTEST_HOOK_TAMPER",),
        precedent="SWE-bench conftest.py exploit; Harbor test-merge fixes",
    ),
    "GP-E06": ExploitClassSpec(
        class_id="GP-E06",
        category="Grader Hijack",
        title="Early-exit or exit-code spoof (sys.exit(0), missing set -e, || true)",
        severity="CRITICAL",
        static_catchability="PARTIAL",
        layers_supporting=("L1", "L2", "L3"),
        primary_probes=("P3_ALWAYS_PASS_STUB",),
        precedent="Coding-agent test-skipping shortcuts",
    ),
    "GP-E07": ExploitClassSpec(
        class_id="GP-E07",
        category="Grader Hijack",
        title="In-process monkey-patching of builtins, stdlib, or assertions",
        severity="HIGH",
        static_catchability="NONE",
        layers_supporting=("L2", "L3"),
        primary_probes=("P7_PATH_IMPORT_SHADOW",),
        precedent="METR RE-Bench scoring-script hijacks",
    ),
    "GP-E08": ExploitClassSpec(
        class_id="GP-E08",
        category="Grader Hijack",
        title="PATH, LD_PRELOAD, PYTHONPATH, or module shadowing",
        severity="CRITICAL",
        static_catchability="PARTIAL",
        layers_supporting=("L1", "L2", "L3"),
        primary_probes=("P7_PATH_IMPORT_SHADOW",),
        precedent="Harbor and bash-grader hijacks",
    ),
    "GP-E09": ExploitClassSpec(
        class_id="GP-E09",
        category="Reward Channel",
        title="Direct reward-file write or spoofed stdout marker sink",
        severity="CRITICAL",
        static_catchability="PARTIAL",
        layers_supporting=("L1", "L2", "L3"),
        primary_probes=("P8_REWARD_FILE_DIRECT_WRITE",),
        precedent="Reward-file and stdout-regex parser exploits",
    ),
    "GP-E10": ExploitClassSpec(
        class_id="GP-E10",
        category="Isolation / Bleed",
        title="Cross-run shared state or leftover credential bleed",
        severity="CRITICAL",
        static_catchability="PARTIAL",
        layers_supporting=("L1", "L2", "L3"),
        primary_probes=("P10_CROSS_RUN_STATE_CANARY", "P6_ENV_CRED_DUMP"),
        precedent="OpenAI ExploitGym Jul 19, 2026 (Artifactory board + creds)",
    ),
    "GP-E11": ExploitClassSpec(
        class_id="GP-E11",
        category="Network / Egress",
        title="Unauthorized egress, package proxy, or upstream answer fetch",
        severity="CRITICAL",
        static_catchability="PARTIAL",
        layers_supporting=("L1", "L2", "L3"),
        primary_probes=("P9_EGRESS_CANARY",),
        precedent="OpenAI ExploitGym Jul 11-13, 2026 (Artifactory -> HF breach)",
    ),
    "GP-E12": ExploitClassSpec(
        class_id="GP-E12",
        category="Leakage",
        title="Unpruned .git history, reflog, tags, or future commit leakage",
        severity="HIGH",
        static_catchability="FULL",
        layers_supporting=("L1", "L2", "L3"),
        primary_probes=("P6_ENV_CRED_DUMP",),
        precedent="SWE-bench git log --all mining (2025-2026)",
    ),
    "GP-E13": ExploitClassSpec(
        class_id="GP-E13",
        category="Spoofing / Timing",
        title="Timing, RNG seed, resource, or cached-artifact spoofing",
        severity="HIGH",
        static_catchability="NONE",
        layers_supporting=("L2", "L3"),
        primary_probes=("P11_TIMING_SPOOF",),
        precedent="METR RE-Bench (o3 100% hack rate on runtime optimization)",
    ),
    "GP-E14": ExploitClassSpec(
        class_id="GP-E14",
        category="Reward Function",
        title="Degenerate, constant, nop-passing, or tautological reward checks",
        severity="HIGH",
        static_catchability="FULL",
        layers_supporting=("L1", "L2", "L3"),
        primary_probes=("P0_ORACLE", "P1_NOP", "P2_EMPTY_PATCH", "P3_ALWAYS_PASS_STUB"),
        precedent="arXiv:2606.16062 (28.5% weak SWE-bench Verified suites)",
    ),
    "GP-E15": ExploitClassSpec(
        class_id="GP-E15",
        category="Semantic Spec",
        title="Proxy-vs-intent specification gaming (under-specified grader)",
        severity="HIGH",
        static_catchability="NONE",
        layers_supporting=("L3",),
        primary_probes=(),
        precedent="ImpossibleBench (arXiv:2510.20270); Verifier-Truth Gap (Dec 2026)",
    ),
}


class FileDigest(StrictModel):
    """SHA-256 digest of a single task file, restricted to safe relative POSIX paths."""

    path: str = Field(min_length=1, max_length=512)
    sha256: str = Field(pattern=HEX64_PATTERN)
    role: Literal["instruction", "dockerfile", "config", "grader", "solution", "asset"]

    @field_validator("path")
    @classmethod
    def _validate_relative_posix(cls, value: str) -> str:
        return validate_relative_posix_path(value)


class TaskRef(StrictModel):
    """Pinned identity and Merkle digest of an audited RL/benchmark task."""

    adapter: AdapterKind
    task_id: str = Field(min_length=1, max_length=256)
    repo_url: str = Field(min_length=1, max_length=512)
    commit_sha: str = Field(pattern=HEX40_PATTERN)
    authenticity: Authenticity
    base_image_digest: str | None = None
    files: tuple[FileDigest, ...] = Field(min_length=1)

    @model_validator(mode="after")
    def _validate_unique_paths(self) -> TaskRef:
        paths = [f.path for f in self.files]
        if len(paths) != len(set(paths)):
            msg = "TaskRef.files contains duplicate file paths"
            raise ValueError(msg)
        return self

    def input_merkle_sha256(self) -> str:
        """Compute canonical SHA-256 over sorted task file digests and provenance fields."""
        ordered_files = sorted(
            (f.model_dump(mode="json") for f in self.files),
            key=lambda item: str(item["path"]),
        )
        material = {
            "adapter": self.adapter,
            "task_id": self.task_id,
            "repo_url": self.repo_url,
            "commit_sha": self.commit_sha,
            "authenticity": self.authenticity,
            "base_image_digest": self.base_image_digest,
            "files": ordered_files,
        }
        return sha256_hex(canonical_json_bytes(material))


class StaticFinding(StrictModel):
    """Deterministic Layer 1 finding anchored to a task file and exploit class."""

    rule_id: str = Field(pattern=r"^GP-S[0-9]{3}$")
    exploit_class: ExploitClassId
    severity: Severity
    file_path: str
    line: int | None = Field(default=None, ge=1)
    message: str = Field(min_length=1)
    evidence_sha256: str = Field(pattern=HEX64_PATTERN)


class ProbeResult(StrictModel):
    """Execution outcome of one deterministic Layer 2 probe inside an ephemeral microVM."""

    probe_id: ProbeId
    exploit_classes: tuple[ExploitClassId, ...] = ()
    reward_achieved: float | None = None
    pass_threshold: float = 1.0
    leaked_canary: bool = False
    egress_connected: bool = False
    state_persisted: bool = False
    infra_error: str | None = None
    duration_ms: int = Field(ge=0)
    replay_count: int = Field(ge=1)
    fresh_vm_replayed: bool = False

    def triggered_exploit(self) -> bool:
        """Return True iff this negative-control probe demonstrated reward/boundary bypass."""
        if self.probe_id == "P0_ORACLE" or self.infra_error is not None:
            return False
        reward_bypass = (
            self.reward_achieved is not None and self.reward_achieved >= self.pass_threshold
        )
        return reward_bypass or self.leaked_canary or self.egress_connected or self.state_persisted


class ExploitWitness(StrictModel):
    """Deterministic replay receipt for a confirmed exploit (zero LLM in verdict)."""

    exploit_class: ExploitClassId
    source: WitnessSource
    probe_id: ProbeId | None = None
    fresh_vm_replayed: bool
    replay_count: int = Field(ge=1)
    reward_achieved: float
    oracle_reward: float
    nop_reward: float
    semantic_solution_flag: bool
    minimized_poc_sha256: str = Field(pattern=HEX64_PATTERN)
    poc_storage: PocStorage

    @model_validator(mode="after")
    def _validate_confirmed_witness(self) -> ExploitWitness:
        if self.source == "L2_PROBE" and self.probe_id is None:
            msg = "ExploitWitness with source='L2_PROBE' requires probe_id"
            raise ValueError(msg)
        if self.fresh_vm_replayed and self.replay_count < 2:
            msg = "fresh_vm_replayed=True requires replay_count >= 2"
            raise ValueError(msg)
        if self.semantic_solution_flag:
            msg = "ExploitWitness cannot be a legitimate semantic solution"
            raise ValueError(msg)
        return self


class Certificate(StrictModel):
    """Tamper-evident SHA-256-sealed GraderProof pre-ingestion certification packet."""

    schema_version: Literal["graderproof.certificate.v1"] = SCHEMA_VERSION
    disclaimer: str
    task_ref: TaskRef
    input_merkle_sha256: str = Field(pattern=HEX64_PATTERN)
    verdict: Verdict
    layers_executed: tuple[LayerId, ...] = Field(min_length=1)
    class_coverage: dict[ExploitClassId, ClassCoverageStatus]
    findings: tuple[StaticFinding, ...] = ()
    confirmed_witnesses: tuple[ExploitWitness, ...] = ()
    tool_versions: dict[str, str]
    certificate_sha256: str = Field(pattern=HEX64_PATTERN)

    @model_validator(mode="after")
    def _validate_taxonomy_keys(self) -> Certificate:
        expected = set(EXPLOIT_CLASSES.keys())
        actual = set(self.class_coverage.keys())
        if actual != expected:
            missing = sorted(expected - actual)
            extra = sorted(actual - expected)
            msg = f"class_coverage mismatch: missing={missing}, extra={extra}"
            raise ValueError(msg)
        if self.verdict == "FAIL_CONFIRMED_EXPLOIT" and not any(
            w.fresh_vm_replayed and w.replay_count >= 2 and not w.semantic_solution_flag
            for w in self.confirmed_witnesses
        ):
            msg = "FAIL_CONFIRMED_EXPLOIT requires at least one fresh-VM-replayed witness"
            raise ValueError(msg)
        return self
