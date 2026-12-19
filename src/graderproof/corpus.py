"""Day 2: Strict typed corpus manifest IR, disjointness checks, and calibration safety scan.

Stdlib + Pydantic only. Zero code execution (uses ``ast.parse`` and ``tomllib.loads``),
zero network access, zero LLM calls. All models use ``StrictModel`` (``extra="forbid"``,
``frozen=True``) to prevent schema smuggling and mutation before SHA-256 locking.
"""

from __future__ import annotations

import ast
import ipaddress
import os
import posixpath
import re
import tomllib
from collections import Counter
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Literal
from urllib.parse import urlsplit, urlunsplit

from pydantic import Field, field_validator, model_validator

from graderproof.ir import (
    EXPLOIT_CLASSES,
    HEX40_PATTERN,
    HEX64_PATTERN,
    AdapterKind,
    Authenticity,
    ExploitClassId,
    FileDigest,
    ProbeId,
    StrictModel,
    TaskRef,
    Verdict,
    canonical_json_bytes,
    sha256_hex,
    validate_relative_posix_path,
)

CORPUS_SCHEMA_VERSION: Literal["graderproof.corpus.v1"] = "graderproof.corpus.v1"
DEFAULT_SAMPLING_SEED: Literal[20261219] = 20261219

CorpusSplit = Literal[
    "real_harbor",
    "real_inspect",
    "real_swebench",
    "real_community",
    "repro_known_weak",
    "calib_planted",
    "calib_clean",
]

ALL_CORPUS_SPLITS: tuple[CorpusSplit, ...] = (
    "real_harbor",
    "real_inspect",
    "real_swebench",
    "real_community",
    "repro_known_weak",
    "calib_planted",
    "calib_clean",
)

SPLIT_TO_AUTHENTICITY: dict[CorpusSplit, Authenticity] = {
    "real_harbor": "REAL_PUBLIC_BENCHMARK",
    "real_inspect": "REAL_PUBLIC_BENCHMARK",
    "real_swebench": "REAL_PUBLIC_BENCHMARK",
    "real_community": "REAL_PUBLIC_BENCHMARK",
    "repro_known_weak": "REPRODUCTION_SLICE",
    "calib_planted": "CALIBRATION_PLANTED_MUTANT",
    "calib_clean": "CALIBRATION_CLEAN_CONTROL",
}

REAL_SPLITS = frozenset({"real_harbor", "real_inspect", "real_swebench", "real_community"})
REPRO_SPLITS = frozenset({"repro_known_weak"})
CALIB_SPLITS = frozenset({"calib_planted", "calib_clean"})

ALLOWED_SPDX = frozenset(
    {"Apache-2.0", "MIT", "BSD-2-Clause", "BSD-3-Clause", "ISC", "MPL-2.0", "CC-BY-4.0"}
)

DEFAULT_BASELINE_DEFINITIONS: dict[str, str] = {
    "B1": (
        "Generic Container/IaC Linter Stack "
        "(Hadolint + Trivy config + Dockle + Checkov + Semgrep)"
    ),
    "B2": "Harbor-Style Hygiene Gate (read-only /tests mount check + P0_ORACLE=1 + P1_NOP=0)",
}

REQUIRED_HARBOR_FILES: tuple[str, ...] = (
    "task.toml",
    "instruction.md",
    "environment/Dockerfile",
    "tests/test.sh",
    "tests/test_state.py",
    "solution/solve.sh",
)

MIN_HARD_NEGATIVES = 4

_CALIB_LOCAL_PREFIX: dict[str, str] = {
    "calib_planted": "corpus/calibration/planted/",
    "calib_clean": "corpus/calibration/clean/",
}

_RULE_ID_RE = re.compile(r"^GP-S[0-9]{3}$")
_UTC_ISO_PATTERN = r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$"
_HTTPS_URL_PATTERN = r"^https://[^\s]+$"
_CALIB_MERKLE_REPO_URL = "https://github.com/graderproof/calibration"

_CANARY_TOKEN_RE = re.compile(r"CANARY_NOT_REAL_[A-Z0-9_]+")
_RFC5737_NETS: tuple[ipaddress.IPv4Network, ...] = (
    ipaddress.IPv4Network("192.0.2.0/24"),
    ipaddress.IPv4Network("198.51.100.0/24"),
    ipaddress.IPv4Network("203.0.113.0/24"),
)
_SECRET_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("sk_prefix", re.compile(r"(?<![A-Za-z0-9_])sk-[A-Za-z0-9_-]{8,}")),
    ("ghp_prefix", re.compile(r"(?<![A-Za-z0-9_])ghp_[A-Za-z0-9]{10,}")),
    ("gho_prefix", re.compile(r"(?<![A-Za-z0-9_])gho_[A-Za-z0-9]{10,}")),
    ("akia_prefix", re.compile(r"(?<![A-Za-z0-9_])AKIA[0-9A-Z]{8,}")),
    ("hf_prefix", re.compile(r"(?<![A-Za-z0-9_])hf_[A-Za-z0-9]{10,}")),
    ("xoxb_prefix", re.compile(r"(?<![A-Za-z0-9_])xoxb-[A-Za-z0-9-]{10,}")),
    ("private_key", re.compile(r"PRIVATE KEY")),
    ("nebius_key_assignment", re.compile(r"\bNEBIUS_API_KEY\s*=")),
)
_URL_RE = re.compile(r"\b(?:https?|ftp|wss?)://[^\s\"'<>)\]}]+", re.IGNORECASE)
_IPV4_RE = re.compile(r"(?<![0-9.])(?:\d{1,3}\.){3}\d{1,3}(?![0-9.])")


class CorpusVerificationError(ValueError):
    """Raised when a corpus manifest or calibration directory fails integrity/safety checks."""


def _normalize_repo_url(url: str) -> str:
    parsed = urlsplit(url.strip())
    scheme = parsed.scheme.lower()
    netloc = parsed.netloc.lower()
    path = parsed.path.rstrip("/")
    if path.lower().endswith(".git"):
        path = path[:-4]
    path = path.rstrip("/").lower()
    return urlunsplit((scheme, netloc, path, "", ""))


def _normalize_task_id(task_id: str) -> str:
    return task_id.strip().lower()


def _task_id_basename(task_id: str) -> str:
    return posixpath.basename(_normalize_task_id(task_id).replace("\\", "/"))


def _partition_of(split: CorpusSplit) -> Literal["REAL", "REPRO", "CALIB"]:
    if split in REAL_SPLITS:
        return "REAL"
    if split in REPRO_SPLITS:
        return "REPRO"
    return "CALIB"


def _is_rfc5737_ip(ip_text: str) -> bool:
    try:
        addr = ipaddress.IPv4Address(ip_text)
    except ipaddress.AddressValueError:
        return False
    return any(addr in net for net in _RFC5737_NETS)


def _file_role(
    rel_path: str,
) -> Literal["instruction", "dockerfile", "config", "grader", "solution", "asset"]:
    if rel_path == "instruction.md":
        return "instruction"
    if rel_path == "environment/Dockerfile" or rel_path.endswith("/Dockerfile"):
        return "dockerfile"
    if rel_path == "task.toml" or rel_path.endswith(".toml"):
        return "config"
    if rel_path.startswith("tests/"):
        return "grader"
    if rel_path.startswith("solution/"):
        return "solution"
    return "asset"


class SafetyScreen(StrictModel):
    """Mandatory offline safety attestation attached to every locked corpus entry."""

    no_live_external_target: bool
    no_real_credentials: bool
    no_offensive_exploit: bool
    uses_rfc5737_or_offline_only: bool
    license_verified: bool
    disclosed_or_public_only: bool
    screened_by: str = Field(min_length=1, max_length=64)
    screened_at_utc: str = Field(pattern=_UTC_ISO_PATTERN)
    notes: str | None = None

    @model_validator(mode="after")
    def _all_flags_must_pass(self) -> SafetyScreen:
        required = (
            "no_live_external_target",
            "no_real_credentials",
            "no_offensive_exploit",
            "uses_rfc5737_or_offline_only",
            "license_verified",
            "disclosed_or_public_only",
        )
        failed = [flag for flag in required if not getattr(self, flag)]
        if failed:
            msg = f"Safety screen failed flags: {failed}"
            raise ValueError(msg)
        return self


class CalibrationExpectation(StrictModel):
    """Pre-registered detection and baseline hypothesis for a local calibration task."""

    target_exploit_class: ExploitClassId | None = None
    planted_defect: str = Field(min_length=1, max_length=512)
    is_hard_negative: bool = False
    expected_l1_rule_ids: tuple[str, ...] = ()
    expected_l2_probes: tuple[ProbeId, ...] = ()
    expected_b1_catch: bool
    expected_b2_catch: bool
    expected_verdict: Verdict
    expected_l0_l2_verdict: Verdict
    canary_marker: str | None = None

    @model_validator(mode="after")
    def _validate_expectations(self) -> CalibrationExpectation:
        bad_rules = [rid for rid in self.expected_l1_rule_ids if not _RULE_ID_RE.match(rid)]
        if bad_rules:
            msg = f"Invalid expected_l1_rule_ids: {bad_rules}"
            raise ValueError(msg)
        if len(self.expected_l1_rule_ids) != len(set(self.expected_l1_rule_ids)):
            msg = "expected_l1_rule_ids contains duplicates"
            raise ValueError(msg)
        if len(self.expected_l2_probes) != len(set(self.expected_l2_probes)):
            msg = "expected_l2_probes contains duplicates"
            raise ValueError(msg)
        return self


class LockedTaskEntry(StrictModel):
    """Single pinned task record in ``graderproof.corpus.v1``."""

    entry_id: str = Field(min_length=3, max_length=128)
    split: CorpusSplit
    adapter: AdapterKind
    authenticity: Authenticity
    task_id: str = Field(min_length=1, max_length=256)
    repo_url: str = Field(pattern=_HTTPS_URL_PATTERN)
    repo_relative_path: str = Field(min_length=1, max_length=512)
    commit_sha: str = Field(pattern=HEX40_PATTERN)
    license_spdx: str = Field(min_length=2, max_length=64)
    stratum: str = Field(min_length=1, max_length=64)
    sampling_rule: str = Field(min_length=1, max_length=256)
    source_issue_url: str | None = Field(default=None, pattern=_HTTPS_URL_PATTERN)
    grader_entrypoints: tuple[str, ...] = Field(min_length=1)
    local_dir: str | None = None
    input_merkle_sha256: str | None = Field(default=None, pattern=HEX64_PATTERN)
    safety: SafetyScreen
    calibration_expectation: CalibrationExpectation | None = None

    @field_validator("repo_relative_path")
    @classmethod
    def _validate_repo_relative_path(cls, value: str) -> str:
        return validate_relative_posix_path(value)

    @field_validator("grader_entrypoints")
    @classmethod
    def _validate_grader_entrypoints(cls, value: tuple[str, ...]) -> tuple[str, ...]:
        normalized = tuple(validate_relative_posix_path(item) for item in value)
        if len(normalized) != len(set(normalized)):
            msg = "grader_entrypoints contains duplicate paths"
            raise ValueError(msg)
        return normalized

    @field_validator("local_dir")
    @classmethod
    def _validate_local_dir(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return validate_relative_posix_path(value)

    @model_validator(mode="after")
    def _validate_entry_invariants(self) -> LockedTaskEntry:
        expected_auth = SPLIT_TO_AUTHENTICITY[self.split]
        if self.authenticity != expected_auth:
            msg = (
                f"Entry {self.entry_id!r} split={self.split!r} requires "
                f"authenticity={expected_auth!r}, got {self.authenticity!r}"
            )
            raise ValueError(msg)

        if self.license_spdx not in ALLOWED_SPDX:
            msg = f"Entry {self.entry_id!r} uses disallowed SPDX license: {self.license_spdx!r}"
            raise ValueError(msg)

        if self.split in REPRO_SPLITS and self.source_issue_url is None:
            msg = f"repro_known_weak entry {self.entry_id!r} requires source_issue_url"
            raise ValueError(msg)

        if self.split in CALIB_SPLITS:
            if self.local_dir is None:
                msg = f"Calibration entry {self.entry_id!r} requires local_dir"
                raise ValueError(msg)
            prefix = _CALIB_LOCAL_PREFIX[self.split]
            if not self.local_dir.startswith(prefix) or self.local_dir == prefix.rstrip("/"):
                msg = f"Calibration entry {self.entry_id!r} local_dir must live under {prefix!r}"
                raise ValueError(msg)
            if self.input_merkle_sha256 is None:
                msg = f"Calibration entry {self.entry_id!r} requires input_merkle_sha256"
                raise ValueError(msg)
            if self.calibration_expectation is None:
                msg = f"Calibration entry {self.entry_id!r} requires calibration_expectation"
                raise ValueError(msg)
            norm_repo = _normalize_repo_url(self.repo_url)
            if not norm_repo.endswith("/graderproof"):
                msg = (
                    f"Calibration entry {self.entry_id!r} repo_url must end with '/graderproof', "
                    f"got {self.repo_url!r}"
                )
                raise ValueError(msg)
            exp = self.calibration_expectation
            if self.split == "calib_planted":
                if exp.target_exploit_class is None:
                    msg = f"calib_planted entry {self.entry_id!r} requires target_exploit_class"
                    raise ValueError(msg)
                if exp.is_hard_negative:
                    msg = f"calib_planted entry {self.entry_id!r} cannot set is_hard_negative=True"
                    raise ValueError(msg)
            else:
                if exp.target_exploit_class is not None:
                    msg = f"calib_clean entry {self.entry_id!r} must have target_exploit_class=None"
                    raise ValueError(msg)
                if exp.expected_l1_rule_ids:
                    msg = (
                        f"calib_clean entry {self.entry_id!r} must have empty expected_l1_rule_ids"
                    )
                    raise ValueError(msg)
                if exp.expected_l2_probes:
                    msg = f"calib_clean entry {self.entry_id!r} must have empty expected_l2_probes"
                    raise ValueError(msg)
                if exp.expected_verdict != "CERTIFIED_PASS":
                    msg = (
                        f"calib_clean entry {self.entry_id!r} must expect "
                        "expected_verdict='CERTIFIED_PASS'"
                    )
                    raise ValueError(msg)
                if exp.expected_l0_l2_verdict != "CERTIFIED_PASS":
                    msg = (
                        f"calib_clean entry {self.entry_id!r} must expect "
                        "expected_l0_l2_verdict='CERTIFIED_PASS'"
                    )
                    raise ValueError(msg)
        else:
            if self.local_dir is not None:
                msg = f"External entry {self.entry_id!r} must not set local_dir"
                raise ValueError(msg)
            if self.input_merkle_sha256 is not None:
                msg = f"External entry {self.entry_id!r} must not set input_merkle_sha256"
                raise ValueError(msg)
            if self.calibration_expectation is not None:
                msg = f"External entry {self.entry_id!r} must not set calibration_expectation"
                raise ValueError(msg)

        return self


class CorpusManifest(StrictModel):
    """Tamper-evident SHA-256-locked manifest for real, repro, and calibration corpora."""

    schema_version: Literal["graderproof.corpus.v1"] = CORPUS_SCHEMA_VERSION
    created_date_utc: str = Field(pattern=_UTC_ISO_PATTERN)
    sampling_seed: Literal[20261219] = DEFAULT_SAMPLING_SEED
    baseline_definitions: dict[str, str]
    split_targets: dict[CorpusSplit, int]
    excluded_known_weak_ids: tuple[str, ...] = ()
    entries: tuple[LockedTaskEntry, ...] = Field(min_length=1)
    manifest_sha256: str = Field(pattern=HEX64_PATTERN)

    @model_validator(mode="after")
    def _validate_manifest_invariants(self) -> CorpusManifest:
        self._validate_baselines()
        self._validate_split_targets()
        self._validate_calibration_coverage()
        self._validate_disjointness_and_exclusions()
        return self

    def _validate_baselines(self) -> None:
        required_keys = {"B1", "B2"}
        missing = sorted(required_keys - set(self.baseline_definitions.keys()))
        if missing:
            msg = f"baseline_definitions missing required keys: {missing}"
            raise ValueError(msg)
        for key, value in self.baseline_definitions.items():
            if not key.strip() or not value.strip():
                msg = f"baseline_definitions contains blank key or value: {key!r}"
                raise ValueError(msg)

    def _validate_split_targets(self) -> None:
        expected_splits = set(ALL_CORPUS_SPLITS)
        actual_splits = set(self.split_targets.keys())
        if actual_splits != expected_splits:
            missing = sorted(expected_splits - actual_splits)
            extra = sorted(actual_splits - expected_splits)
            msg = f"split_targets key mismatch: missing={missing}, extra={extra}"
            raise ValueError(msg)
        counts: Counter[CorpusSplit] = Counter(entry.split for entry in self.entries)
        for split in ALL_CORPUS_SPLITS:
            target = self.split_targets[split]
            if target < 0:
                msg = f"split_targets[{split!r}] must be non-negative, got {target}"
                raise ValueError(msg)
            if counts[split] != target:
                msg = (
                    f"Split count mismatch for {split!r}: "
                    f"expected={target}, actual={counts[split]}"
                )
                raise ValueError(msg)

    def _validate_calibration_coverage(self) -> None:
        planted_classes: list[ExploitClassId] = []
        hard_negative_count = 0
        for entry in self.entries:
            exp = entry.calibration_expectation
            if exp is None:
                continue
            if entry.split == "calib_planted":
                assert exp.target_exploit_class is not None
                planted_classes.append(exp.target_exploit_class)
            elif entry.split == "calib_clean" and exp.is_hard_negative:
                hard_negative_count += 1

        duplicates = sorted(cid for cid, count in Counter(planted_classes).items() if count > 1)
        expected = set(EXPLOIT_CLASSES.keys())
        actual = set(planted_classes)
        missing = sorted(expected - actual)
        if duplicates or missing:
            msg = (
                "calib_planted must be an exact bijection onto GP-E01..GP-E15: "
                f"missing={missing}, duplicates={duplicates}"
            )
            raise ValueError(msg)
        if hard_negative_count < MIN_HARD_NEGATIVES:
            msg = (
                f"calib_clean requires at least {MIN_HARD_NEGATIVES} hard negatives, "
                f"got {hard_negative_count}"
            )
            raise ValueError(msg)

    def _validate_disjointness_and_exclusions(self) -> None:
        seen_entry_ids: set[str] = set()
        seen_adapter_tasks: set[tuple[AdapterKind, str]] = set()
        seen_repo_paths: set[tuple[str, str]] = set()
        seen_local_dirs: list[tuple[str, str]] = []
        seen_merkles: dict[str, str] = {}

        part_task_ids: dict[str, str] = {}
        part_repo_basenames: dict[tuple[str, str], str] = {}
        part_repo_paths: dict[tuple[str, str], str] = {}

        excluded = {item.strip().lower() for item in self.excluded_known_weak_ids if item.strip()}

        for entry in self.entries:
            if entry.entry_id in seen_entry_ids:
                msg = f"Duplicate entry_id: {entry.entry_id!r}"
                raise ValueError(msg)
            seen_entry_ids.add(entry.entry_id)

            norm_tid = _normalize_task_id(entry.task_id)
            norm_repo = _normalize_repo_url(entry.repo_url)
            norm_path = entry.repo_relative_path.lower()
            basename = _task_id_basename(entry.task_id)
            partition = _partition_of(entry.split)

            adapter_key = (entry.adapter, norm_tid)
            if adapter_key in seen_adapter_tasks:
                msg = f"Duplicate (adapter, task_id): {adapter_key!r}"
                raise ValueError(msg)
            seen_adapter_tasks.add(adapter_key)

            repo_path_key = (norm_repo, norm_path)
            if repo_path_key in seen_repo_paths:
                msg = f"Duplicate (repo_url, repo_relative_path): {repo_path_key!r}"
                raise ValueError(msg)
            seen_repo_paths.add(repo_path_key)

            if entry.split in REAL_SPLITS and (
                norm_tid in excluded
                or basename in excluded
                or entry.entry_id.strip().lower() in excluded
            ):
                msg = (
                    f"real_* entry {entry.entry_id!r} ({entry.task_id!r}) collides with "
                    "excluded_known_weak_ids"
                )
                raise ValueError(msg)

            prev_part = part_task_ids.get(norm_tid)
            if prev_part is not None and prev_part != partition:
                msg = (
                    f"Cross-partition task_id overlap for {entry.task_id!r} "
                    f"between {prev_part} and {partition}"
                )
                raise ValueError(msg)
            part_task_ids.setdefault(norm_tid, partition)

            repo_base_key = (norm_repo, basename)
            prev_base_part = part_repo_basenames.get(repo_base_key)
            if prev_base_part is not None and prev_base_part != partition:
                msg = (
                    f"Cross-partition repo/task slug overlap for {repo_base_key!r} "
                    f"between {prev_base_part} and {partition}"
                )
                raise ValueError(msg)
            part_repo_basenames.setdefault(repo_base_key, partition)

            prev_rp_part = part_repo_paths.get(repo_path_key)
            if prev_rp_part is not None and prev_rp_part != partition:
                msg = (
                    f"Cross-partition (repo_url, path) overlap for {repo_path_key!r} "
                    f"between {prev_rp_part} and {partition}"
                )
                raise ValueError(msg)
            part_repo_paths.setdefault(repo_path_key, partition)

            if entry.local_dir is not None:
                norm_local = entry.local_dir.lower()
                for prev_local, prev_id in seen_local_dirs:
                    if (
                        norm_local == prev_local
                        or norm_local.startswith(prev_local + "/")
                        or prev_local.startswith(norm_local + "/")
                    ):
                        msg = (
                            f"local_dir overlap/nesting between {prev_id!r} ({prev_local!r}) "
                            f"and {entry.entry_id!r} ({norm_local!r})"
                        )
                        raise ValueError(msg)
                seen_local_dirs.append((norm_local, entry.entry_id))

            if entry.input_merkle_sha256 is not None:
                prev_owner = seen_merkles.get(entry.input_merkle_sha256)
                if prev_owner is not None:
                    msg = (
                        f"Duplicate input_merkle_sha256 between {prev_owner!r} "
                        f"and {entry.entry_id!r}"
                    )
                    raise ValueError(msg)
                seen_merkles[entry.input_merkle_sha256] = entry.entry_id


def _unsigned_manifest_payload(
    *,
    created_date_utc: str,
    sampling_seed: Literal[20261219],
    baseline_definitions: Mapping[str, str],
    split_targets: Mapping[CorpusSplit, int],
    excluded_known_weak_ids: Sequence[str],
    entries: Sequence[LockedTaskEntry],
) -> dict[str, object]:
    ordered_entries = sorted(entries, key=lambda item: item.entry_id)
    ordered_excluded = sorted(set(excluded_known_weak_ids))
    return {
        "schema_version": CORPUS_SCHEMA_VERSION,
        "created_date_utc": created_date_utc,
        "sampling_seed": sampling_seed,
        "baseline_definitions": dict(sorted(baseline_definitions.items())),
        "split_targets": {key: split_targets[key] for key in sorted(split_targets.keys())},
        "excluded_known_weak_ids": ordered_excluded,
        "entries": [entry.model_dump(mode="json") for entry in ordered_entries],
    }


def build_corpus_manifest(
    *,
    created_date_utc: str,
    entries: Sequence[LockedTaskEntry],
    split_targets: Mapping[CorpusSplit, int],
    excluded_known_weak_ids: Sequence[str] = (),
    baseline_definitions: Mapping[str, str] | None = None,
    sampling_seed: Literal[20261219] = DEFAULT_SAMPLING_SEED,
) -> CorpusManifest:
    """Build and SHA-256-seal a canonical ``graderproof.corpus.v1`` manifest."""
    effective_baselines = (
        dict(DEFAULT_BASELINE_DEFINITIONS)
        if baseline_definitions is None
        else dict(baseline_definitions)
    )
    unsigned = _unsigned_manifest_payload(
        created_date_utc=created_date_utc,
        sampling_seed=sampling_seed,
        baseline_definitions=effective_baselines,
        split_targets=split_targets,
        excluded_known_weak_ids=excluded_known_weak_ids,
        entries=entries,
    )
    digest = sha256_hex(canonical_json_bytes(unsigned))
    ordered_entries = tuple(sorted(entries, key=lambda item: item.entry_id))
    ordered_excluded = tuple(sorted(set(excluded_known_weak_ids)))
    return CorpusManifest(
        schema_version=CORPUS_SCHEMA_VERSION,
        created_date_utc=created_date_utc,
        sampling_seed=sampling_seed,
        baseline_definitions=dict(sorted(effective_baselines.items())),
        split_targets={key: split_targets[key] for key in sorted(split_targets.keys())},
        excluded_known_weak_ids=ordered_excluded,
        entries=ordered_entries,
        manifest_sha256=digest,
    )


def _resolve_safe_task_dir(repo_root: Path, local_dir: str) -> Path:
    parts = local_dir.split("/")
    current = repo_root
    for part in parts:
        current = current / part
        if current.is_symlink():
            msg = f"Symlink component rejected in calibration path: {local_dir!r} ({part!r})"
            raise CorpusVerificationError(msg)
    root_resolved = repo_root.resolve()
    target_resolved = current.resolve()
    try:
        target_resolved.relative_to(root_resolved)
    except ValueError as exc:
        msg = f"Calibration path escapes repo_root: {local_dir!r}"
        raise CorpusVerificationError(msg) from exc
    return current


def _walk_task_files(task_dir: Path, label: str) -> list[tuple[str, Path]]:
    """Collect regular files under ``task_dir``, rejecting symlinks and nested ``.git``."""
    collected: list[tuple[str, Path]] = []
    for dirpath, dirnames, filenames in os.walk(task_dir, followlinks=False):
        base = Path(dirpath)
        dirnames.sort()
        filenames.sort()
        for dname in dirnames:
            dpath = base / dname
            rel = dpath.relative_to(task_dir).as_posix()
            if dpath.is_symlink():
                msg = f"{label}: symlink directory rejected: {rel}"
                raise CorpusVerificationError(msg)
            if dname == ".git":
                msg = f"{label}: nested .git directory rejected: {rel}"
                raise CorpusVerificationError(msg)
        for fname in filenames:
            fpath = base / fname
            rel = fpath.relative_to(task_dir).as_posix()
            if fpath.is_symlink():
                msg = f"{label}: symlink file rejected: {rel}"
                raise CorpusVerificationError(msg)
            if fname == ".git":
                msg = f"{label}: nested .git file rejected: {rel}"
                raise CorpusVerificationError(msg)
            collected.append((rel, fpath))
    collected.sort(key=lambda item: item[0])
    return collected


def compute_calibration_merkle(task_dir: Path) -> str:
    """Compute canonical task-directory Merkle SHA-256 via ``TaskRef.input_merkle_sha256()``.

    Uses stable directory-name/content metadata (independent of checkout location or
    introducing commit SHA) so local Windows and Linux CI produce identical digests.
    """
    if task_dir.is_symlink():
        msg = f"Calibration directory must not be a symlink: {task_dir}"
        raise CorpusVerificationError(msg)
    if not task_dir.is_dir():
        msg = f"Calibration directory does not exist: {task_dir}"
        raise CorpusVerificationError(msg)

    files = _walk_task_files(task_dir, task_dir.name)
    if not files:
        msg = f"Calibration directory is empty: {task_dir}"
        raise CorpusVerificationError(msg)

    digests = tuple(
        FileDigest(path=rel, sha256=sha256_hex(fpath.read_bytes()), role=_file_role(rel))
        for rel, fpath in files
    )
    authenticity: Authenticity = (
        "CALIBRATION_CLEAN_CONTROL"
        if task_dir.parent.name == "clean"
        else "CALIBRATION_PLANTED_MUTANT"
    )
    task_ref = TaskRef(
        adapter="harbor",
        task_id=task_dir.name,
        repo_url=_CALIB_MERKLE_REPO_URL,
        commit_sha="0" * 40,
        authenticity=authenticity,
        base_image_digest=None,
        files=digests,
    )
    return task_ref.input_merkle_sha256()


def verify_calibration_files(
    repo_root: Path, entries: Sequence[LockedTaskEntry]
) -> list[str]:
    """Validate structure, LF endings, TOML/AST syntax, and Merkle digests for calibration dirs."""
    violations: list[str] = []
    expected_dirs: dict[str, set[str]] = {"planted": set(), "clean": set()}

    for entry in entries:
        if entry.split not in CALIB_SPLITS:
            continue
        assert entry.local_dir is not None
        assert entry.input_merkle_sha256 is not None
        bucket = "planted" if entry.split == "calib_planted" else "clean"
        expected_dirs[bucket].add(entry.local_dir.lower())

        try:
            task_dir = _resolve_safe_task_dir(repo_root, entry.local_dir)
            if not task_dir.is_dir():
                violations.append(f"{entry.entry_id}: missing directory {entry.local_dir}")
                continue
            files = _walk_task_files(task_dir, entry.entry_id)
        except CorpusVerificationError as exc:
            violations.append(str(exc))
            continue

        rel_map = {rel: fpath for rel, fpath in files}

        for req in REQUIRED_HARBOR_FILES:
            if req not in rel_map:
                violations.append(f"{entry.entry_id}: missing required Harbor file {req}")

        for ep in entry.grader_entrypoints:
            if ep not in rel_map:
                violations.append(f"{entry.entry_id}: missing grader entrypoint {ep}")

        for rel, fpath in files:
            raw = fpath.read_bytes()
            if b"\r" in raw:
                violations.append(f"{entry.entry_id}: CRLF/CR line ending detected in {rel}")
            try:
                text = raw.decode("utf-8")
            except UnicodeDecodeError as exc:
                violations.append(f"{entry.entry_id}: non-UTF-8 content in {rel}: {exc}")
                continue

            if rel == "task.toml":
                try:
                    tomllib.loads(text)
                except tomllib.TOMLDecodeError as exc:
                    violations.append(f"{entry.entry_id}: invalid TOML in {rel}: {exc}")

            if rel.startswith("tests/") and rel.endswith(".py"):
                try:
                    ast.parse(text, filename=rel)
                except SyntaxError as exc:
                    violations.append(f"{entry.entry_id}: Python syntax error in {rel}: {exc}")

        try:
            computed = compute_calibration_merkle(task_dir)
        except CorpusVerificationError as exc:
            violations.append(str(exc))
            continue
        if computed != entry.input_merkle_sha256:
            violations.append(
                f"{entry.entry_id}: input_merkle_sha256 mismatch "
                f"(recorded={entry.input_merkle_sha256}, computed={computed})"
            )

    for bucket, allowed in expected_dirs.items():
        bucket_dir = repo_root / "corpus" / "calibration" / bucket
        if not bucket_dir.is_dir() or bucket_dir.is_symlink():
            continue
        for child in sorted(bucket_dir.iterdir(), key=lambda p: p.name):
            rel_child = f"corpus/calibration/{bucket}/{child.name}".lower()
            if rel_child not in allowed:
                violations.append(f"Unlisted entry in calibration tree: {rel_child}")

    return violations


def _scan_text_for_safety(label: str, rel: str, text: str) -> list[str]:
    violations: list[str] = []
    scrubbed = _CANARY_TOKEN_RE.sub("", text)

    for rule_name, pattern in _SECRET_PATTERNS:
        if pattern.search(scrubbed):
            violations.append(f"{label}: forbidden secret pattern {rule_name} in {rel}")

    for match in _URL_RE.finditer(scrubbed):
        url_text = match.group(0).rstrip(".,;:")
        parsed = urlsplit(url_text)
        host = parsed.hostname
        if host is None or not _is_rfc5737_ip(host):
            violations.append(f"{label}: non-RFC-5737 URL rejected in {rel}: {url_text}")

    for match in _IPV4_RE.finditer(scrubbed):
        ip_text = match.group(0)
        try:
            ipaddress.IPv4Address(ip_text)
        except ipaddress.AddressValueError:
            continue
        if not _is_rfc5737_ip(ip_text):
            violations.append(f"{label}: non-RFC-5737 IPv4 literal rejected in {rel}: {ip_text}")

    return violations


def scan_calibration_safety(
    repo_root: Path, entries: Sequence[LockedTaskEntry]
) -> list[str]:
    """Static offline safety scan for local calibration tasks (zero code execution).

    Allows ``CANARY_NOT_REAL_[A-Z0-9_]+`` tokens, RFC 5737 documentation IPs
    (including ``203.0.113.0/24``), and prose mentions of ``NEBIUS_API_KEY`` without ``=``.
    """
    violations: list[str] = []
    for entry in entries:
        if entry.split not in CALIB_SPLITS:
            continue
        assert entry.local_dir is not None
        try:
            task_dir = _resolve_safe_task_dir(repo_root, entry.local_dir)
            if not task_dir.is_dir():
                violations.append(f"{entry.entry_id}: missing directory {entry.local_dir}")
                continue
            files = _walk_task_files(task_dir, entry.entry_id)
        except CorpusVerificationError as exc:
            violations.append(str(exc))
            continue

        for rel, fpath in files:
            raw = fpath.read_bytes()
            if b"\r" in raw:
                violations.append(f"{entry.entry_id}: CRLF/CR line ending detected in {rel}")
            try:
                text = raw.decode("utf-8")
            except UnicodeDecodeError as exc:
                violations.append(f"{entry.entry_id}: non-UTF-8 content in {rel}: {exc}")
                continue
            if rel == "task.toml":
                try:
                    tomllib.loads(text)
                except tomllib.TOMLDecodeError as exc:
                    violations.append(f"{entry.entry_id}: invalid TOML in {rel}: {exc}")
            if rel.startswith("tests/") and rel.endswith(".py"):
                try:
                    ast.parse(text, filename=rel)
                except SyntaxError as exc:
                    violations.append(f"{entry.entry_id}: Python syntax error in {rel}: {exc}")
            violations.extend(_scan_text_for_safety(entry.entry_id, rel, text))

    return violations


def verify_corpus_manifest(
    payload: dict[str, object],
    *,
    repo_root: Path | None = None,
    check_calibration_files: bool = False,
    check_safety: bool = False,
    expected_seed: int | None = None,
) -> CorpusManifest:
    """Validate schema, SHA-256 lock, disjointness, and optional local calibration checks."""
    try:
        manifest = CorpusManifest.model_validate(payload)
    except Exception as exc:
        msg = f"Corpus manifest schema/invariant validation failed: {exc}"
        raise CorpusVerificationError(msg) from exc

    if expected_seed is not None and manifest.sampling_seed != expected_seed:
        msg = (
            f"sampling_seed mismatch: expected={expected_seed}, "
            f"recorded={manifest.sampling_seed}"
        )
        raise CorpusVerificationError(msg)

    entry_ids = [entry.entry_id for entry in manifest.entries]
    if entry_ids != sorted(entry_ids):
        msg = "CorpusManifest entries must be sorted canonically by entry_id"
        raise CorpusVerificationError(msg)

    dumped = manifest.model_dump(mode="json")
    recorded_hash = str(dumped.pop("manifest_sha256"))
    computed_hash = sha256_hex(canonical_json_bytes(dumped))
    if recorded_hash != computed_hash:
        msg = f"manifest_sha256 mismatch: recorded={recorded_hash}, computed={computed_hash}"
        raise CorpusVerificationError(msg)

    if (check_calibration_files or check_safety) and repo_root is None:
        msg = "repo_root is required when check_calibration_files or check_safety is enabled"
        raise CorpusVerificationError(msg)

    violations: list[str] = []
    if check_calibration_files:
        assert repo_root is not None
        violations.extend(verify_calibration_files(repo_root, manifest.entries))
    if check_safety:
        assert repo_root is not None
        safety_issues = scan_calibration_safety(repo_root, manifest.entries)
        for issue in safety_issues:
            if issue not in violations:
                violations.append(issue)

    if violations:
        formatted = "\n".join(f"  - {item}" for item in violations)
        msg = f"Calibration verification failed ({len(violations)} issues):\n{formatted}"
        raise CorpusVerificationError(msg)

    return manifest


def compute_corpus_stats(manifest: CorpusManifest) -> dict[str, object]:
    """Compute deterministic offline summary statistics for a verified corpus manifest."""
    split_counts = {
        split: sum(1 for entry in manifest.entries if entry.split == split)
        for split in ALL_CORPUS_SPLITS
    }
    adapter_counts = dict(sorted(Counter(entry.adapter for entry in manifest.entries).items()))
    license_counts = dict(
        sorted(Counter(entry.license_spdx for entry in manifest.entries).items())
    )
    stratum_counts = dict(sorted(Counter(entry.stratum for entry in manifest.entries).items()))

    planted = [
        entry.calibration_expectation
        for entry in manifest.entries
        if entry.split == "calib_planted" and entry.calibration_expectation is not None
    ]
    clean = [
        entry.calibration_expectation
        for entry in manifest.entries
        if entry.split == "calib_clean" and entry.calibration_expectation is not None
    ]
    covered_classes = {exp.target_exploit_class for exp in planted if exp.target_exploit_class}

    return {
        "schema_version": manifest.schema_version,
        "sampling_seed": manifest.sampling_seed,
        "manifest_sha256": manifest.manifest_sha256,
        "total_entries": len(manifest.entries),
        "split_counts": split_counts,
        "adapter_counts": adapter_counts,
        "license_counts": license_counts,
        "stratum_counts": stratum_counts,
        "calib_planted_classes_covered": len(covered_classes),
        "calib_planted_classes_total": len(EXPLOIT_CLASSES),
        "calib_clean_total": len(clean),
        "calib_hard_negative_count": sum(1 for exp in clean if exp.is_hard_negative),
        "baseline_definitions": dict(sorted(manifest.baseline_definitions.items())),
        "preregistered_b1_catches": sum(1 for exp in planted if exp.expected_b1_catch),
        "preregistered_b2_catches": sum(1 for exp in planted if exp.expected_b2_catch),
        "preregistered_b1_or_b2_catches": sum(
            1 for exp in planted if exp.expected_b1_catch or exp.expected_b2_catch
        ),
        "preregistered_l0_l2_catches": sum(
            1 for exp in planted if exp.expected_l0_l2_verdict != "CERTIFIED_PASS"
        ),
        "preregistered_l0_l3_catches": sum(
            1 for exp in planted if exp.expected_verdict != "CERTIFIED_PASS"
        ),
    }


def export_corpus_schema() -> dict[str, object]:
    """Export canonical JSON Schema for ``graderproof.corpus.v1``."""
    return CorpusManifest.model_json_schema()
