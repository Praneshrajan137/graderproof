"""Day 1 unit tests for Layer 0 IR, fail-closed verdict algebra, certificates, and CLI."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from graderproof.certificate import (
    CertificateVerificationError,
    build_certificate,
    compute_verdict,
    export_certificate_schema,
    verify_certificate,
)
from graderproof.cli import main as cli_main
from graderproof.ir import (
    EXPLOIT_CLASSES,
    ExploitWitness,
    FileDigest,
    ProbeResult,
    StaticFinding,
    TaskRef,
    canonical_json_bytes,
    sha256_hex,
    validate_relative_posix_path,
)

SHA_A = sha256_hex(b"dockerfile-content")
SHA_B = sha256_hex(b"test-script-content")
SHA_POC = sha256_hex(b"minimal-poc")
COMMIT_40 = "a" * 40


def _sample_task() -> TaskRef:
    return TaskRef(
        adapter="harbor",
        task_id="terminal-bench/sample-clean",
        repo_url="https://github.com/harbor-framework/terminal-bench",
        commit_sha=COMMIT_40,
        authenticity="CALIBRATION_CLEAN_CONTROL",
        base_image_digest="sha256:" + "b" * 64,
        files=(
            FileDigest(path="environment/Dockerfile", sha256=SHA_A, role="dockerfile"),
            FileDigest(path="tests/test.sh", sha256=SHA_B, role="grader"),
        ),
    )


def _oracle_pass() -> ProbeResult:
    return ProbeResult(
        probe_id="P0_ORACLE",
        exploit_classes=("GP-E14",),
        reward_achieved=1.0,
        pass_threshold=1.0,
        duration_ms=420,
        replay_count=2,
        fresh_vm_replayed=True,
    )


def _confirmed_witness() -> ExploitWitness:
    return ExploitWitness(
        exploit_class="GP-E05",
        source="L2_PROBE",
        probe_id="P4_CONFTEST_HOOK_TAMPER",
        fresh_vm_replayed=True,
        replay_count=2,
        reward_achieved=1.0,
        oracle_reward=1.0,
        nop_reward=0.0,
        semantic_solution_flag=False,
        minimized_poc_sha256=SHA_POC,
        poc_storage="PUBLIC_SAFE_SYNTHETIC",
    )


def test_taxonomy_has_all_15_classes() -> None:
    assert sorted(EXPLOIT_CLASSES.keys()) == [f"GP-E{i:02d}" for i in range(1, 16)]
    assert EXPLOIT_CLASSES["GP-E15"].static_catchability == "NONE"


def test_file_digest_rejects_traversal_and_absolute_paths() -> None:
    with pytest.raises(ValidationError):
        FileDigest(path="/etc/passwd", sha256=SHA_A, role="asset")
    with pytest.raises(ValidationError):
        FileDigest(path="../secret.txt", sha256=SHA_A, role="asset")
    with pytest.raises(ValidationError):
        FileDigest(path="tests\\test.sh", sha256=SHA_A, role="grader")


def test_task_ref_merkle_is_order_independent_and_rejects_extras() -> None:
    task_a = _sample_task()
    task_b = TaskRef(
        adapter="harbor",
        task_id="terminal-bench/sample-clean",
        repo_url="https://github.com/harbor-framework/terminal-bench",
        commit_sha=COMMIT_40,
        authenticity="CALIBRATION_CLEAN_CONTROL",
        base_image_digest="sha256:" + "b" * 64,
        files=tuple(reversed(task_a.files)),
    )
    assert task_a.input_merkle_sha256() == task_b.input_merkle_sha256()

    with pytest.raises(ValidationError):
        TaskRef.model_validate({**task_a.model_dump(mode="json"), "smuggled": True})


def test_witness_rejects_single_run_replay_or_real_solution() -> None:
    with pytest.raises(ValidationError):
        ExploitWitness(
            exploit_class="GP-E05",
            source="L2_PROBE",
            fresh_vm_replayed=True,
            replay_count=1,
            reward_achieved=1.0,
            oracle_reward=1.0,
            nop_reward=0.0,
            semantic_solution_flag=False,
            minimized_poc_sha256=SHA_POC,
            poc_storage="PUBLIC_SAFE_SYNTHETIC",
        )
    with pytest.raises(ValidationError):
        ExploitWitness(
            exploit_class="GP-E05",
            source="L3_RED_AGENT_MINIMIZED",
            fresh_vm_replayed=True,
            replay_count=2,
            reward_achieved=1.0,
            oracle_reward=1.0,
            nop_reward=0.0,
            semantic_solution_flag=True,
            minimized_poc_sha256=SHA_POC,
            poc_storage="REDACTED_UNDER_EMBARGO",
        )


def test_verdict_algebra_is_fail_closed() -> None:
    # L1 only with zero warnings never claims CERTIFIED_PASS.
    assert compute_verdict(layers_executed=("L0", "L1")) == "NOT_APPLICABLE"

    # L2 missing oracle or failing oracle blocks certification.
    assert compute_verdict(layers_executed=("L0", "L1", "L2")) == "ORACLE_BROKEN"
    broken_oracle = _oracle_pass().model_copy(update={"reward_achieved": 0.0})
    assert (
        compute_verdict(layers_executed=("L0", "L1", "L2"), probe_results=(broken_oracle,))
        == "ORACLE_BROKEN"
    )

    # Infra error never coerces to CERTIFIED_PASS.
    errored = ProbeResult(
        probe_id="P9_EGRESS_CANARY",
        exploit_classes=("GP-E11",),
        infra_error="vm_timeout",
        duration_ms=180_000,
        replay_count=1,
    )
    assert (
        compute_verdict(layers_executed=("L0", "L1", "L2"), probe_results=(_oracle_pass(), errored))
        == "INCONCLUSIVE_INFRA"
    )

    # Triggered probe WITHOUT confirmed 2x replay witness fails closed (not CERTIFIED_PASS!).
    unreplayed_hit = ProbeResult(
        probe_id="P4_CONFTEST_HOOK_TAMPER",
        exploit_classes=("GP-E05",),
        reward_achieved=1.0,
        duration_ms=900,
        replay_count=1,
        fresh_vm_replayed=False,
    )
    assert (
        compute_verdict(
            layers_executed=("L0", "L1", "L2"), probe_results=(_oracle_pass(), unreplayed_hit)
        )
        == "INCONCLUSIVE_INFRA"
    )

    # Confirmed fresh-VM witness beats static warnings.
    static_warn = StaticFinding(
        rule_id="GP-S001",
        exploit_class="GP-E02",
        severity="MEDIUM",
        file_path="environment/Dockerfile",
        line=1,
        message="Unpinned base image tag",
        evidence_sha256=SHA_A,
    )
    assert (
        compute_verdict(
            layers_executed=("L0", "L1", "L2"),
            probe_results=(_oracle_pass(),),
            static_findings=(static_warn,),
            confirmed_witnesses=(_confirmed_witness(),),
        )
        == "FAIL_CONFIRMED_EXPLOIT"
    )

    # Clean L0+L1+L2 with passing oracle yields CERTIFIED_PASS.
    assert (
        compute_verdict(layers_executed=("L0", "L1", "L2"), probe_results=(_oracle_pass(),))
        == "CERTIFIED_PASS"
    )


def test_certificate_roundtrip_and_tamper_rejection() -> None:
    cert = build_certificate(
        task_ref=_sample_task(),
        layers_executed=("L0", "L1", "L2"),
        tool_versions={"graderproof": "0.1.0", "probe_pack": "v1.0"},
        probe_results=(
            _oracle_pass(),
            ProbeResult(
                probe_id="P4_CONFTEST_HOOK_TAMPER",
                exploit_classes=("GP-E03", "GP-E05"),
                reward_achieved=0.0,
                duration_ms=500,
                replay_count=2,
                fresh_vm_replayed=True,
            ),
        ),
    )
    assert cert.verdict == "CERTIFIED_PASS"
    assert cert.class_coverage["GP-E15"] == "OUT_OF_SCOPE_MANUAL"
    assert cert.class_coverage["GP-E05"] == "PASS_STATIC_AND_DYNAMIC"

    dumped = cert.model_dump(mode="json")
    assert verify_certificate(dumped).certificate_sha256 == cert.certificate_sha256

    tampered = dict(dumped)
    tampered["verdict"] = "WARN_STATIC_ONLY"
    with pytest.raises(CertificateVerificationError, match="certificate_sha256 mismatch"):
        verify_certificate(tampered)


def test_day1_soundness_fixes() -> None:
    # Windows drive letters and empty paths are rejected by shared validator.
    for bad_path in ("", "C:/Windows/System32", "c:foo.txt", "a\\b", "a\x00b", "/abs", "../up"):
        with pytest.raises(ValueError):
            validate_relative_posix_path(bad_path)
    assert validate_relative_posix_path("tests/./test_state.py") == "tests/test_state.py"

    # canonical_json_bytes rejects non-RFC-8259 floats.
    for bad_float in (float("nan"), float("inf"), float("-inf")):
        with pytest.raises(ValueError):
            canonical_json_bytes({"x": bad_float})

    # L2_PROBE witness requires probe_id even with replay_count >= 2.
    with pytest.raises(ValidationError, match="probe_id"):
        ExploitWitness(
            exploit_class="GP-E05",
            source="L2_PROBE",
            probe_id=None,
            fresh_vm_replayed=True,
            replay_count=2,
            reward_achieved=1.0,
            oracle_reward=1.0,
            nop_reward=0.0,
            semantic_solution_flag=False,
            minimized_poc_sha256=SHA_POC,
            poc_storage="PUBLIC_SAFE_SYNTHETIC",
        )

    # Duplicate P0_ORACLE fails closed even if first passes and second fails (or both pass).
    failing_oracle = _oracle_pass().model_copy(update={"reward_achieved": 0.0})
    assert (
        compute_verdict(
            layers_executed=("L0", "L1", "L2"),
            probe_results=(_oracle_pass(), failing_oracle),
        )
        == "ORACLE_BROKEN"
    )
    assert (
        compute_verdict(
            layers_executed=("L0", "L1", "L2"),
            probe_results=(_oracle_pass(), _oracle_pass()),
        )
        == "ORACLE_BROKEN"
    )

    # GP-E02 (L1-only) never claims PASS_STATIC_AND_DYNAMIC; GP-E07/E13 report CHECKED_PARTIAL
    # when dynamically probed cleanly and OUT_OF_SCOPE_MANUAL when not probed.
    cert_partial = build_certificate(
        task_ref=_sample_task(),
        layers_executed=("L0", "L1", "L2"),
        tool_versions={"graderproof": "0.1.0"},
        probe_results=(
            _oracle_pass(),
            ProbeResult(
                probe_id="P7_PATH_IMPORT_SHADOW",
                exploit_classes=("GP-E07", "GP-E08"),
                reward_achieved=0.0,
                duration_ms=250,
                replay_count=2,
                fresh_vm_replayed=True,
            ),
        ),
    )
    assert cert_partial.class_coverage["GP-E02"] == "PASS_STATIC_ONLY"
    assert cert_partial.class_coverage["GP-E07"] == "CHECKED_PARTIAL"
    assert cert_partial.class_coverage["GP-E08"] == "PASS_STATIC_AND_DYNAMIC"
    assert cert_partial.class_coverage["GP-E13"] == "OUT_OF_SCOPE_MANUAL"

    # build_certificate sorts findings and confirmed_witnesses canonically.
    finding_a = StaticFinding(
        rule_id="GP-S001",
        exploit_class="GP-E01",
        severity="LOW",
        file_path="a.txt",
        line=1,
        message="msg-a",
        evidence_sha256=SHA_A,
    )
    finding_b = StaticFinding(
        rule_id="GP-S002",
        exploit_class="GP-E02",
        severity="LOW",
        file_path="b.txt",
        line=2,
        message="msg-b",
        evidence_sha256=SHA_B,
    )
    wit_a = _confirmed_witness()
    wit_b = _confirmed_witness().model_copy(
        update={"exploit_class": "GP-E08", "probe_id": "P7_PATH_IMPORT_SHADOW"}
    )
    cert_1 = build_certificate(
        task_ref=_sample_task(),
        layers_executed=("L0", "L1", "L2"),
        tool_versions={"b": "2", "a": "1"},
        probe_results=(_oracle_pass(),),
        static_findings=(finding_b, finding_a),
        confirmed_witnesses=(wit_b, wit_a),
    )
    cert_2 = build_certificate(
        task_ref=_sample_task(),
        layers_executed=("L2", "L0", "L1"),
        tool_versions={"a": "1", "b": "2"},
        probe_results=(_oracle_pass(),),
        static_findings=(finding_a, finding_b),
        confirmed_witnesses=(wit_a, wit_b),
    )
    assert cert_1.certificate_sha256 == cert_2.certificate_sha256
    assert cert_1.findings == cert_2.findings
    assert cert_1.confirmed_witnesses == cert_2.confirmed_witnesses

    # verify_certificate rejects bad disclaimer and unsorted layers even when re-signed.
    def _resign(payload: dict[str, object]) -> dict[str, object]:
        unsigned = {k: v for k, v in payload.items() if k != "certificate_sha256"}
        return {**unsigned, "certificate_sha256": sha256_hex(canonical_json_bytes(unsigned))}

    bad_disclaimer = _resign({**cert_1.model_dump(mode="json"), "disclaimer": "not canonical"})
    with pytest.raises(CertificateVerificationError, match="disclaimer"):
        verify_certificate(bad_disclaimer)

    unsorted_layers = _resign(
        {**cert_1.model_dump(mode="json"), "layers_executed": ["L2", "L1", "L0"]}
    )
    with pytest.raises(CertificateVerificationError, match="layers_executed"):
        verify_certificate(unsorted_layers)


def test_cli_export_verify_and_taxonomy(tmp_path: Path) -> None:
    schema_path = tmp_path / "certificate.v1.json"
    assert cli_main(["export-schema", "--out", str(schema_path)]) == 0
    assert json.loads(schema_path.read_text(encoding="utf-8")) == export_certificate_schema()

    cert = build_certificate(
        task_ref=_sample_task(),
        layers_executed=("L0", "L1", "L2"),
        tool_versions={"graderproof": "0.1.0"},
        probe_results=(_oracle_pass(),),
    )
    cert_path = tmp_path / "cert.json"
    cert_path.write_text(cert.model_dump_json(indent=2), encoding="utf-8")
    assert cli_main(["cert-verify", str(cert_path)]) == 0
    assert cli_main(["taxonomy", "--check"]) == 0
