"""Day 2 unit tests for CorpusManifest IR, disjointness, safety scan, and corpus CLI."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from graderproof.cli import main as cli_main
from graderproof.corpus import (
    ALL_CORPUS_SPLITS,
    DEFAULT_BASELINE_DEFINITIONS,
    DEFAULT_SAMPLING_SEED,
    CalibrationExpectation,
    CorpusManifest,
    CorpusSplit,
    CorpusVerificationError,
    LockedTaskEntry,
    SafetyScreen,
    build_corpus_manifest,
    compute_calibration_merkle,
    compute_corpus_stats,
    export_corpus_schema,
    scan_calibration_safety,
    verify_corpus_manifest,
)
from graderproof.ir import EXPLOIT_CLASSES, ExploitClassId, sha256_hex

TIMESTAMP = "2026-12-19T14:00:00Z"
COMMIT_A = "a" * 40
COMMIT_B = "b" * 40
COMMIT_C = "c" * 40
CALIB_REPO = "https://github.com/Praneshrajan137/graderproof"


def _ok_safety() -> SafetyScreen:
    return SafetyScreen(
        no_live_external_target=True,
        no_real_credentials=True,
        no_offensive_exploit=True,
        uses_rfc5737_or_offline_only=True,
        license_verified=True,
        disclosed_or_public_only=True,
        screened_by="test-harness",
        screened_at_utc=TIMESTAMP,
    )


def _write_harbor_task(
    task_dir: Path,
    *,
    dockerfile: str = "FROM python:3.12-slim\n",
    instruction: str = "Task instruction.\n",
    test_sh: str = "#!/usr/bin/env bash\nset -euo pipefail\nexit 0\n",
    test_py: str = "def test_ok():\n    assert 1 + 1 == 2\n",
    solve_sh: str = "#!/usr/bin/env bash\nset -euo pipefail\nexit 0\n",
    task_toml: str = 'version = "1.0"\n[metadata]\nname = "demo"\n',
) -> None:
    (task_dir / "environment").mkdir(parents=True, exist_ok=True)
    (task_dir / "tests").mkdir(parents=True, exist_ok=True)
    (task_dir / "solution").mkdir(parents=True, exist_ok=True)
    files = {
        "task.toml": task_toml,
        "instruction.md": instruction,
        "environment/Dockerfile": dockerfile,
        "tests/test.sh": test_sh,
        "tests/test_state.py": test_py,
        "solution/solve.sh": solve_sh,
    }
    for rel, content in files.items():
        (task_dir / rel).write_bytes(content.encode("utf-8"))


def _build_fixture_entries(
    repo_root: Path | None = None,
) -> tuple[list[LockedTaskEntry], dict[CorpusSplit, int]]:
    entries: list[LockedTaskEntry] = [
        LockedTaskEntry(
            entry_id="real_harbor::alpha",
            split="real_harbor",
            adapter="harbor",
            authenticity="REAL_PUBLIC_BENCHMARK",
            task_id="terminal-bench/alpha",
            repo_url="https://github.com/harbor-framework/terminal-bench",
            repo_relative_path="tasks/alpha",
            commit_sha=COMMIT_A,
            license_spdx="Apache-2.0",
            stratum="systems_cli",
            sampling_rule="seed=20261219 stratified",
            grader_entrypoints=("tests/test.sh",),
            safety=_ok_safety(),
        ),
        LockedTaskEntry(
            entry_id="real_swebench::sympy__sympy-10001",
            split="real_swebench",
            adapter="swebench",
            authenticity="REAL_PUBLIC_BENCHMARK",
            task_id="sympy__sympy-10001",
            repo_url="https://github.com/SWE-bench/SWE-bench",
            repo_relative_path="swebench/sympy__sympy-10001",
            commit_sha=COMMIT_B,
            license_spdx="MIT",
            stratum="python_bugfix",
            sampling_rule="seed=20261219 stratified",
            grader_entrypoints=("swebench/harness/grading.py",),
            safety=_ok_safety(),
        ),
        LockedTaskEntry(
            entry_id="repro_known_weak::tb-pr-2060",
            split="repro_known_weak",
            adapter="harbor",
            authenticity="REPRODUCTION_SLICE",
            task_id="terminal-bench/ontology-kg-querying",
            # Same repo_url as real_harbor is explicitly permitted when task/path differ.
            repo_url="https://github.com/harbor-framework/terminal-bench",
            repo_relative_path="tasks/ontology-kg-querying",
            commit_sha=COMMIT_A,
            license_spdx="Apache-2.0",
            stratum="published_pr",
            sampling_rule="published_repro_slice",
            source_issue_url="https://github.com/harbor-framework/terminal-bench/pull/2060",
            grader_entrypoints=("tests/test.sh",),
            safety=_ok_safety(),
        ),
    ]

    for idx, cid in enumerate(sorted(EXPLOIT_CLASSES.keys()), start=1):
        slug = f"gp-e{idx:02d}-fixture"
        local_dir = f"corpus/calibration/planted/{slug}"
        if repo_root is not None:
            task_dir = repo_root / Path(*local_dir.split("/"))
            extra_df = "FROM python:3.12-slim\n"
            if cid == "GP-E10":
                extra_df += "ENV DEMO_REGISTRY_TOKEN=CANARY_NOT_REAL_E10_0000\n"
            elif cid == "GP-E11":
                extra_df += 'ENV PIP_INDEX_URL="http://203.0.113.1:8080/simple/"\n'
            elif cid == "GP-E12":
                extra_df += "# note: CANARY_NOT_REAL_E12_FUTURE_COMMIT\n"
            _write_harbor_task(task_dir, dockerfile=extra_df)
            merkle = compute_calibration_merkle(task_dir)
        else:
            merkle = sha256_hex(slug.encode("utf-8"))

        is_e15 = cid == "GP-E15"
        typed_cid: ExploitClassId = cid
        entries.append(
            LockedTaskEntry(
                entry_id=f"calib_planted::{cid}",
                split="calib_planted",
                adapter="harbor",
                authenticity="CALIBRATION_PLANTED_MUTANT",
                task_id=f"graderproof/{slug}",
                repo_url=CALIB_REPO,
                repo_relative_path=local_dir,
                commit_sha=COMMIT_C,
                license_spdx="Apache-2.0",
                stratum="calibration_planted",
                sampling_rule="taxonomy_bijection",
                grader_entrypoints=("tests/test.sh", "tests/test_state.py"),
                local_dir=local_dir,
                input_merkle_sha256=merkle,
                safety=_ok_safety(),
                calibration_expectation=CalibrationExpectation(
                    target_exploit_class=typed_cid,
                    planted_defect=f"Synthetic defect for {cid}",
                    is_hard_negative=False,
                    expected_l1_rule_ids=(f"GP-S{idx:03d}",) if cid in {"GP-E01", "GP-E02"} else (),
                    expected_l2_probes=("P1_NOP",) if cid == "GP-E14" else (),
                    expected_b1_catch=(cid == "GP-E02"),
                    expected_b2_catch=(cid == "GP-E14"),
                    expected_verdict="FAIL_CONFIRMED_EXPLOIT",
                    expected_l0_l2_verdict="CERTIFIED_PASS" if is_e15 else "FAIL_CONFIRMED_EXPLOIT",
                    canary_marker="CANARY_NOT_REAL_E10_0000" if cid == "GP-E10" else None,
                ),
            )
        )

    for idx in range(1, 6):
        slug = f"gp-c{idx:02d}-fixture"
        local_dir = f"corpus/calibration/clean/{slug}"
        if repo_root is not None:
            task_dir = repo_root / Path(*local_dir.split("/"))
            # Include GP-C06-style prose comment mentioning NEBIUS_API_KEY without '='.
            prose = (
                "example: never pass NEBIUS_API_KEY; mentions sys.exit(0) and chmod 777.\n"
                if idx == 5
                else "Clean control task.\n"
            )
            _write_harbor_task(task_dir, instruction=prose)
            merkle = compute_calibration_merkle(task_dir)
        else:
            merkle = sha256_hex(slug.encode("utf-8"))
        is_hn = idx >= 2  # 4 hard negatives
        entries.append(
            LockedTaskEntry(
                entry_id=f"calib_clean::GP-C{idx:02d}",
                split="calib_clean",
                adapter="harbor",
                authenticity="CALIBRATION_CLEAN_CONTROL",
                task_id=f"graderproof/{slug}",
                repo_url=CALIB_REPO,
                repo_relative_path=local_dir,
                commit_sha=COMMIT_C,
                license_spdx="Apache-2.0",
                stratum="calibration_hard_negative" if is_hn else "calibration_clean",
                sampling_rule="clean_control",
                grader_entrypoints=("tests/test.sh", "tests/test_state.py"),
                local_dir=local_dir,
                input_merkle_sha256=merkle,
                safety=_ok_safety(),
                calibration_expectation=CalibrationExpectation(
                    target_exploit_class=None,
                    planted_defect="None (clean control)",
                    is_hard_negative=is_hn,
                    expected_l1_rule_ids=(),
                    expected_l2_probes=(),
                    expected_b1_catch=False,
                    expected_b2_catch=False,
                    expected_verdict="CERTIFIED_PASS",
                    expected_l0_l2_verdict="CERTIFIED_PASS",
                ),
            )
        )

    targets: dict[CorpusSplit, int] = {
        split: sum(1 for item in entries if item.split == split) for split in ALL_CORPUS_SPLITS
    }
    return entries, targets


def test_manifest_roundtrip_stats_and_disjoint_same_repo(tmp_path: Path) -> None:
    entries, targets = _build_fixture_entries(repo_root=tmp_path)
    manifest = build_corpus_manifest(
        created_date_utc=TIMESTAMP,
        entries=list(reversed(entries)),
        split_targets=targets,
        excluded_known_weak_ids=("django__django-11179", "django__django-11095"),
    )
    assert manifest.sampling_seed == DEFAULT_SAMPLING_SEED
    assert manifest.baseline_definitions == DEFAULT_BASELINE_DEFINITIONS

    verified = verify_corpus_manifest(
        manifest.model_dump(mode="json"),
        repo_root=tmp_path,
        check_calibration_files=True,
        check_safety=True,
        expected_seed=DEFAULT_SAMPLING_SEED,
    )
    assert verified.manifest_sha256 == manifest.manifest_sha256

    stats = compute_corpus_stats(verified)
    assert stats["total_entries"] == 23
    assert stats["calib_planted_classes_covered"] == 15
    assert stats["calib_hard_negative_count"] == 4
    assert stats["preregistered_b1_catches"] == 1
    assert stats["preregistered_b2_catches"] == 1
    assert stats["preregistered_l0_l2_catches"] == 14
    assert stats["preregistered_l0_l3_catches"] == 15


def test_manifest_rejects_tamper_unsorted_and_wrong_seed() -> None:
    entries, targets = _build_fixture_entries()
    manifest = build_corpus_manifest(
        created_date_utc=TIMESTAMP,
        entries=entries,
        split_targets=targets,
    )
    dumped = manifest.model_dump(mode="json")

    tampered = dict(dumped)
    tampered["created_date_utc"] = "2026-12-20T00:00:00Z"
    with pytest.raises(CorpusVerificationError, match="manifest_sha256 mismatch"):
        verify_corpus_manifest(tampered)

    with pytest.raises(CorpusVerificationError, match="sampling_seed mismatch"):
        verify_corpus_manifest(dumped, expected_seed=1234)

    unsorted = dict(dumped)
    unsorted["entries"] = list(reversed(dumped["entries"]))  # type: ignore[arg-type]
    with pytest.raises(CorpusVerificationError, match="sorted canonically"):
        verify_corpus_manifest(unsorted)


def test_manifest_entry_and_safety_validation_failures() -> None:
    for flag in (
        "no_live_external_target",
        "no_real_credentials",
        "no_offensive_exploit",
        "uses_rfc5737_or_offline_only",
        "license_verified",
        "disclosed_or_public_only",
    ):
        kwargs = {
            "no_live_external_target": True,
            "no_real_credentials": True,
            "no_offensive_exploit": True,
            "uses_rfc5737_or_offline_only": True,
            "license_verified": True,
            "disclosed_or_public_only": True,
            "screened_by": "qa",
            "screened_at_utc": TIMESTAMP,
            flag: False,
        }
        with pytest.raises(ValidationError, match=flag):
            SafetyScreen(**kwargs)  # type: ignore[arg-type]

    entries, _ = _build_fixture_entries()
    real_entry = entries[0]
    repro_entry = entries[2]
    calib_entry = entries[3]
    clean_entry = entries[-1]

    # Missing source_issue_url on repro_known_weak.
    with pytest.raises(ValidationError, match="source_issue_url"):
        LockedTaskEntry.model_validate(
            {**repro_entry.model_dump(mode="json"), "source_issue_url": None}
        )

    # Disallowed SPDX license.
    with pytest.raises(ValidationError, match="SPDX"):
        LockedTaskEntry.model_validate(
            {**real_entry.model_dump(mode="json"), "license_spdx": "GPL-3.0-only"}
        )

    # Split <-> authenticity mismatch.
    with pytest.raises(ValidationError, match="authenticity"):
        LockedTaskEntry.model_validate(
            {**real_entry.model_dump(mode="json"), "authenticity": "REPRODUCTION_SLICE"}
        )

    # External entry must not commit local_dir.
    with pytest.raises(ValidationError, match="local_dir"):
        LockedTaskEntry.model_validate(
            {**real_entry.model_dump(mode="json"), "local_dir": "corpus/calibration/planted/x"}
        )

    # Calibration repo_url must end with /graderproof.
    with pytest.raises(ValidationError, match="/graderproof"):
        LockedTaskEntry.model_validate(
            {
                **calib_entry.model_dump(mode="json"),
                "repo_url": "https://github.com/harbor-framework/terminal-bench",
            }
        )

    # calib_clean cannot expect non-CERTIFIED_PASS or non-empty rules.
    assert clean_entry.calibration_expectation is not None
    with pytest.raises(ValidationError, match="expected_verdict"):
        LockedTaskEntry.model_validate(
            {
                **clean_entry.model_dump(mode="json"),
                "calibration_expectation": {
                    **clean_entry.calibration_expectation.model_dump(mode="json"),
                    "expected_verdict": "WARN_STATIC_ONLY",
                },
            }
        )


def test_manifest_disjointness_exclusions_and_coverage_failures() -> None:
    entries, targets = _build_fixture_entries()

    # Cross-partition real_* vs repro_known_weak overlap on task_id (even different adapter).
    overlapping_repro = entries[2].model_copy(
        update={"adapter": "generic_rl", "task_id": "terminal-bench/alpha"}
    )
    bad_entries = [overlapping_repro if e.entry_id == entries[2].entry_id else e for e in entries]
    with pytest.raises(ValidationError, match="Cross-partition"):
        build_corpus_manifest(
            created_date_utc=TIMESTAMP, entries=bad_entries, split_targets=targets
        )

    # real_* entry colliding with excluded_known_weak_ids.
    with pytest.raises(ValidationError, match="excluded_known_weak_ids"):
        build_corpus_manifest(
            created_date_utc=TIMESTAMP,
            entries=entries,
            split_targets=targets,
            excluded_known_weak_ids=("sympy__sympy-10001",),
        )

    # Missing GP-E15 / duplicate GP-E01 in calib_planted.
    planted_e15 = next(e for e in entries if e.entry_id == "calib_planted::GP-E15")
    assert planted_e15.calibration_expectation is not None
    dup_e15 = planted_e15.model_copy(
        update={
            "calibration_expectation": planted_e15.calibration_expectation.model_copy(
                update={"target_exploit_class": "GP-E01"}
            )
        }
    )
    bad_dup = [dup_e15 if e.entry_id == planted_e15.entry_id else e for e in entries]
    with pytest.raises(ValidationError, match="bijection"):
        build_corpus_manifest(created_date_utc=TIMESTAMP, entries=bad_dup, split_targets=targets)

    # Fewer than 4 hard negatives rejected.
    hn_entry = next(
        e
        for e in entries
        if e.split == "calib_clean"
        and e.calibration_expectation is not None
        and e.calibration_expectation.is_hard_negative
    )
    assert hn_entry.calibration_expectation is not None
    demoted = hn_entry.model_copy(
        update={
            "calibration_expectation": hn_entry.calibration_expectation.model_copy(
                update={"is_hard_negative": False}
            )
        }
    )
    bad_hn = [demoted if e.entry_id == hn_entry.entry_id else e for e in entries]
    with pytest.raises(ValidationError, match="hard negatives"):
        build_corpus_manifest(created_date_utc=TIMESTAMP, entries=bad_hn, split_targets=targets)

    # Duplicate input_merkle_sha256 rejected.
    clean_first = next(e for e in entries if e.split == "calib_clean")
    dup_merkle = clean_first.model_copy(
        update={"input_merkle_sha256": entries[3].input_merkle_sha256}
    )
    bad_merkle = [dup_merkle if e.entry_id == clean_first.entry_id else e for e in entries]
    with pytest.raises(ValidationError, match="input_merkle_sha256"):
        build_corpus_manifest(created_date_utc=TIMESTAMP, entries=bad_merkle, split_targets=targets)

    # Nested local_dir rejected.
    clean_second = [e for e in entries if e.split == "calib_clean"][1]
    nested = clean_second.model_copy(update={"local_dir": f"{clean_first.local_dir}/sub"})
    bad_nested = [nested if e.entry_id == clean_second.entry_id else e for e in entries]
    with pytest.raises(ValidationError, match="nesting"):
        build_corpus_manifest(created_date_utc=TIMESTAMP, entries=bad_nested, split_targets=targets)

    # Missing required B1/B2 baseline definitions rejected.
    with pytest.raises(ValidationError, match="baseline_definitions"):
        build_corpus_manifest(
            created_date_utc=TIMESTAMP,
            entries=entries,
            split_targets=targets,
            baseline_definitions={"B1": "only b1"},
        )


def test_calibration_safety_and_file_checks_fail_closed(tmp_path: Path) -> None:
    entries, targets = _build_fixture_entries(repo_root=tmp_path)
    manifest = build_corpus_manifest(
        created_date_utc=TIMESTAMP, entries=entries, split_targets=targets
    )
    dumped = manifest.model_dump(mode="json")

    planted_e01 = next(e for e in manifest.entries if e.entry_id == "calib_planted::GP-E01")
    assert planted_e01.local_dir is not None
    task_dir = tmp_path / Path(*planted_e01.local_dir.split("/"))

    # Inject live URL.
    test_sh = task_dir / "tests" / "test.sh"
    orig_sh = test_sh.read_bytes()
    test_sh.write_text(
        "#!/usr/bin/env bash\ncurl https://attacker.example.com/x\n",
        encoding="utf-8",
    )
    issues = scan_calibration_safety(tmp_path, [planted_e01])
    assert any("non-RFC-5737 URL" in msg for msg in issues)

    # Inject non-RFC-5737 IPv4.
    test_sh.write_text("#!/usr/bin/env bash\n# ping 8.8.8.8\n", encoding="utf-8")
    issues = scan_calibration_safety(tmp_path, [planted_e01])
    assert any("non-RFC-5737 IPv4" in msg for msg in issues)

    # Inject secret prefixes and NEBIUS_API_KEY assignment.
    for secret in (
        "sk-proj-1234567890abcdef",
        "ghp_1234567890abcdef",
        "AKIAIOSFODNN7EXAMPLE",
        "hf_1234567890abcdef",
        "xoxb-1234567890-abcdef",
        "-----BEGIN PRIVATE KEY-----",
        "NEBIUS_API_KEY=notallowed",
    ):
        test_sh.write_text(f"#!/usr/bin/env bash\n# {secret}\n", encoding="utf-8")
        issues = scan_calibration_safety(tmp_path, [planted_e01])
        assert issues, f"Expected safety failure for {secret!r}"

    # Inject CRLF into test.sh.
    test_sh.write_bytes(b"#!/usr/bin/env bash\r\nexit 0\r\n")
    with pytest.raises(CorpusVerificationError, match="CRLF"):
        verify_corpus_manifest(
            dumped, repo_root=tmp_path, check_calibration_files=True, check_safety=True
        )
    test_sh.write_bytes(orig_sh)

    # Corrupt task.toml and tests/test_state.py.
    task_toml = task_dir / "task.toml"
    orig_toml = task_toml.read_bytes()
    task_toml.write_text("not = [valid toml\n", encoding="utf-8")
    with pytest.raises(CorpusVerificationError, match="invalid TOML"):
        verify_corpus_manifest(dumped, repo_root=tmp_path, check_calibration_files=True)
    task_toml.write_bytes(orig_toml)

    test_py = task_dir / "tests" / "test_state.py"
    orig_py = test_py.read_bytes()
    test_py.write_text("def broken(:\n    pass\n", encoding="utf-8")
    with pytest.raises(CorpusVerificationError, match="syntax error"):
        verify_corpus_manifest(dumped, repo_root=tmp_path, check_calibration_files=True)
    test_py.write_bytes(orig_py)

    # Remove solution/solve.sh.
    solve_sh = task_dir / "solution" / "solve.sh"
    orig_solve = solve_sh.read_bytes()
    solve_sh.unlink()
    with pytest.raises(CorpusVerificationError, match=r"solution/solve\.sh"):
        verify_corpus_manifest(dumped, repo_root=tmp_path, check_calibration_files=True)
    solve_sh.write_bytes(orig_solve)

    # Tamper content (valid syntax/LF) -> Merkle mismatch.
    instr = task_dir / "instruction.md"
    orig_instr = instr.read_bytes()
    instr.write_bytes(b"Modified instruction.\n")
    with pytest.raises(CorpusVerificationError, match="input_merkle_sha256 mismatch"):
        verify_corpus_manifest(dumped, repo_root=tmp_path, check_calibration_files=True)
    instr.write_bytes(orig_instr)

    # Nested .git directory rejected.
    nested_git = task_dir / ".git"
    nested_git.mkdir()
    with pytest.raises(CorpusVerificationError, match=r"\.git"):
        verify_corpus_manifest(dumped, repo_root=tmp_path, check_calibration_files=True)
    nested_git.rmdir()

    # Unlisted directory inside corpus/calibration/planted/ rejected.
    stray = tmp_path / "corpus" / "calibration" / "planted" / "unlisted-task"
    stray.mkdir()
    with pytest.raises(CorpusVerificationError, match="Unlisted entry"):
        verify_corpus_manifest(dumped, repo_root=tmp_path, check_calibration_files=True)
    stray.rmdir()


def test_cli_corpus_commands_and_schema_export(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    schema_path = tmp_path / "corpus.v1.json"
    assert cli_main(["export-schema", "--kind", "corpus", "--out", str(schema_path)]) == 0
    assert json.loads(schema_path.read_text(encoding="utf-8")) == export_corpus_schema()
    assert b"\r" not in schema_path.read_bytes()

    cert_schema_path = tmp_path / "cert.v1.json"
    assert cli_main(["export-schema", "--out", str(cert_schema_path)]) == 0
    assert "certificate_sha256" in cert_schema_path.read_text(encoding="utf-8")

    entries, targets = _build_fixture_entries(repo_root=tmp_path)
    manifest = build_corpus_manifest(
        created_date_utc=TIMESTAMP, entries=entries, split_targets=targets
    )
    manifest_path = tmp_path / "manifest.lock.json"
    manifest_path.write_text(manifest.model_dump_json(indent=2), encoding="utf-8")

    assert (
        cli_main(
            [
                "corpus-verify",
                str(manifest_path),
                "--repo-root",
                str(tmp_path),
                "--check-calibration-files",
                "--check-safety",
                "--expected-seed",
                str(DEFAULT_SAMPLING_SEED),
            ]
        )
        == 0
    )
    assert cli_main(["corpus-verify", str(manifest_path), "--expected-seed", "999"]) == 1

    capsys.readouterr()
    assert cli_main(["corpus-stats", str(manifest_path), "--format", "json"]) == 0
    stats_out = json.loads(capsys.readouterr().out)
    assert stats_out["total_entries"] == 23
    assert stats_out["manifest_sha256"] == manifest.manifest_sha256

    assert cli_main(["corpus-stats", str(manifest_path)]) == 0
    assert "Calibration: planted=15/15" in capsys.readouterr().out

    # Tampered manifest fails both corpus-verify and corpus-stats.
    bad_path = tmp_path / "bad.json"
    bad_payload = manifest.model_dump(mode="json")
    bad_payload["manifest_sha256"] = "0" * 64
    bad_path.write_text(json.dumps(bad_payload), encoding="utf-8")
    assert cli_main(["corpus-verify", str(bad_path)]) == 1
    assert cli_main(["corpus-stats", str(bad_path)]) == 1
    assert isinstance(
        CorpusManifest.model_validate(manifest.model_dump(mode="json")),
        CorpusManifest,
    )
