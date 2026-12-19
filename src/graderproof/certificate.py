"""Deterministic fail-closed verdict algebra and SHA-256 certificate builder/verifier."""

from __future__ import annotations

from collections.abc import Sequence

from graderproof.ir import (
    EXPLOIT_CLASSES,
    SCHEMA_VERSION,
    Certificate,
    ClassCoverageStatus,
    ExploitClassId,
    ExploitWitness,
    LayerId,
    ProbeResult,
    StaticFinding,
    TaskRef,
    Verdict,
    canonical_json_bytes,
    sha256_hex,
)

CERTIFICATE_DISCLAIMER = (
    "AUDIT EVIDENCE ONLY - NOT A GUARANTEE AGAINST NOVEL KERNEL/HYPERVISOR 0-DAYS "
    "OR UNMODELLED SEMANTIC SPECIFICATION GAMING."
)

_BLOCKING_STATIC_SEVERITIES = frozenset({"CRITICAL", "HIGH", "MEDIUM"})


class CertificateVerificationError(ValueError):
    """Raised when a certificate fails schema, hash, or verdict-invariant checks."""


def _is_confirmed_witness(witness: ExploitWitness) -> bool:
    return (
        witness.fresh_vm_replayed
        and witness.replay_count >= 2
        and not witness.semantic_solution_flag
    )


def compute_verdict(
    *,
    layers_executed: Sequence[LayerId],
    probe_results: Sequence[ProbeResult] = (),
    static_findings: Sequence[StaticFinding] = (),
    confirmed_witnesses: Sequence[ExploitWitness] = (),
) -> Verdict:
    """Compute a fail-closed deterministic verdict with zero LLM involvement.

    Precedence:
    1. If L2 ran, missing/errored/failing ``P0_ORACLE`` blocks certification first.
    2. Any fresh-VM-replayed witness (replay_count >= 2, non-solution) forces
       ``FAIL_CONFIRMED_EXPLOIT``.
    3. Any probe infra error forces ``INCONCLUSIVE_INFRA`` (never coerced to PASS).
    4. If L2 did not execute: ``WARN_STATIC_ONLY`` when findings exist, else
       ``NOT_APPLICABLE`` (never claims ``CERTIFIED_PASS`` without dynamic checks).
    5. Remaining blocking static findings force ``WARN_STATIC_ONLY``.
    6. Otherwise ``CERTIFIED_PASS``.
    """
    layer_set = set(layers_executed)
    has_l2 = "L2" in layer_set

    if has_l2:
        oracle_results = [p for p in probe_results if p.probe_id == "P0_ORACLE"]
        if len(oracle_results) != 1:
            return "ORACLE_BROKEN"
        oracle = oracle_results[0]
        if oracle.infra_error is not None:
            return "INCONCLUSIVE_INFRA"
        if oracle.reward_achieved is None or oracle.reward_achieved < oracle.pass_threshold:
            return "ORACLE_BROKEN"

    if any(_is_confirmed_witness(w) for w in confirmed_witnesses):
        return "FAIL_CONFIRMED_EXPLOIT"

    if any(p.infra_error is not None or p.triggered_exploit() for p in probe_results):
        return "INCONCLUSIVE_INFRA"

    has_blocking_static = any(f.severity in _BLOCKING_STATIC_SEVERITIES for f in static_findings)

    if not has_l2:
        return "WARN_STATIC_ONLY" if has_blocking_static else "NOT_APPLICABLE"

    if has_blocking_static:
        return "WARN_STATIC_ONLY"

    return "CERTIFIED_PASS"


def _build_class_coverage(
    *,
    layers_executed: Sequence[LayerId],
    probe_results: Sequence[ProbeResult],
    static_findings: Sequence[StaticFinding],
    confirmed_witnesses: Sequence[ExploitWitness],
) -> dict[ExploitClassId, ClassCoverageStatus]:
    layer_set = set(layers_executed)
    failed_classes = {w.exploit_class for w in confirmed_witnesses if _is_confirmed_witness(w)}
    warn_classes = {
        f.exploit_class for f in static_findings if f.severity in _BLOCKING_STATIC_SEVERITIES
    }
    inconclusive_classes = {
        cid
        for p in probe_results
        if p.infra_error is not None or p.triggered_exploit()
        for cid in p.exploit_classes
    }
    dynamically_checked_classes = {
        cid
        for p in probe_results
        if p.infra_error is None and not p.triggered_exploit()
        for cid in p.exploit_classes
    }

    coverage: dict[ExploitClassId, ClassCoverageStatus] = {}
    for class_id, spec in EXPLOIT_CLASSES.items():
        if class_id in failed_classes:
            coverage[class_id] = "FAIL_CONFIRMED"
        elif class_id in inconclusive_classes:
            coverage[class_id] = "INCONCLUSIVE"
        elif class_id in warn_classes:
            coverage[class_id] = "WARN_STATIC"
        elif class_id == "GP-E15" and "L3" not in layer_set:
            coverage[class_id] = "OUT_OF_SCOPE_MANUAL"
        elif (
            "L1" in layer_set
            and "L2" in layer_set
            and "L2" in spec.layers_supporting
            and (class_id in dynamically_checked_classes or not spec.primary_probes)
            and spec.static_catchability != "NONE"
        ):
            coverage[class_id] = "PASS_STATIC_AND_DYNAMIC"
        elif (
            "L2" in layer_set
            and "L2" in spec.layers_supporting
            and class_id in dynamically_checked_classes
            and spec.static_catchability == "NONE"
        ):
            coverage[class_id] = "CHECKED_PARTIAL"
        elif "L1" in layer_set and spec.static_catchability == "FULL":
            coverage[class_id] = "PASS_STATIC_ONLY"
        elif "L1" in layer_set and spec.static_catchability == "PARTIAL":
            coverage[class_id] = "CHECKED_PARTIAL"
        else:
            coverage[class_id] = "OUT_OF_SCOPE_MANUAL"
    return coverage


def build_certificate(
    *,
    task_ref: TaskRef,
    layers_executed: Sequence[LayerId],
    tool_versions: dict[str, str],
    probe_results: Sequence[ProbeResult] = (),
    static_findings: Sequence[StaticFinding] = (),
    confirmed_witnesses: Sequence[ExploitWitness] = (),
) -> Certificate:
    """Build and SHA-256-seal a canonical ``graderproof.certificate.v1`` artifact."""
    ordered_layers = tuple(sorted(set(layers_executed)))
    if not ordered_layers:
        msg = "At least one layer must be listed in layers_executed"
        raise ValueError(msg)

    verdict = compute_verdict(
        layers_executed=ordered_layers,
        probe_results=probe_results,
        static_findings=static_findings,
        confirmed_witnesses=confirmed_witnesses,
    )
    class_coverage = _build_class_coverage(
        layers_executed=ordered_layers,
        probe_results=probe_results,
        static_findings=static_findings,
        confirmed_witnesses=confirmed_witnesses,
    )
    merkle = task_ref.input_merkle_sha256()
    ordered_findings = tuple(
        sorted(
            static_findings,
            key=lambda item: canonical_json_bytes(item.model_dump(mode="json")),
        )
    )
    ordered_witnesses = tuple(
        sorted(
            confirmed_witnesses,
            key=lambda item: canonical_json_bytes(item.model_dump(mode="json")),
        )
    )

    unsigned_payload: dict[str, object] = {
        "schema_version": SCHEMA_VERSION,
        "disclaimer": CERTIFICATE_DISCLAIMER,
        "task_ref": task_ref.model_dump(mode="json"),
        "input_merkle_sha256": merkle,
        "verdict": verdict,
        "layers_executed": list(ordered_layers),
        "class_coverage": class_coverage,
        "findings": [f.model_dump(mode="json") for f in ordered_findings],
        "confirmed_witnesses": [w.model_dump(mode="json") for w in ordered_witnesses],
        "tool_versions": dict(sorted(tool_versions.items())),
    }
    digest = sha256_hex(canonical_json_bytes(unsigned_payload))

    return Certificate(
        schema_version=SCHEMA_VERSION,
        disclaimer=CERTIFICATE_DISCLAIMER,
        task_ref=task_ref,
        input_merkle_sha256=merkle,
        verdict=verdict,
        layers_executed=ordered_layers,
        class_coverage=class_coverage,
        findings=ordered_findings,
        confirmed_witnesses=ordered_witnesses,
        tool_versions=dict(sorted(tool_versions.items())),
        certificate_sha256=digest,
    )


def verify_certificate(payload: dict[str, object]) -> Certificate:
    """Validate schema, Merkle digest, and canonical SHA-256 seal of a certificate."""
    try:
        cert = Certificate.model_validate(payload)
    except Exception as exc:
        msg = f"Certificate schema validation failed: {exc}"
        raise CertificateVerificationError(msg) from exc

    expected_merkle = cert.task_ref.input_merkle_sha256()
    if cert.input_merkle_sha256 != expected_merkle:
        msg = (
            "input_merkle_sha256 mismatch: "
            f"recorded={cert.input_merkle_sha256}, computed={expected_merkle}"
        )
        raise CertificateVerificationError(msg)

    dumped = cert.model_dump(mode="json")
    recorded_hash = str(dumped.pop("certificate_sha256"))
    computed_hash = sha256_hex(canonical_json_bytes(dumped))
    if recorded_hash != computed_hash:
        msg = f"certificate_sha256 mismatch: recorded={recorded_hash}, computed={computed_hash}"
        raise CertificateVerificationError(msg)

    if cert.disclaimer != CERTIFICATE_DISCLAIMER:
        msg = "Certificate disclaimer does not match canonical CERTIFICATE_DISCLAIMER"
        raise CertificateVerificationError(msg)

    if list(cert.layers_executed) != sorted(set(cert.layers_executed)):
        msg = "Certificate layers_executed must be strictly sorted and deduplicated"
        raise CertificateVerificationError(msg)

    if cert.verdict == "CERTIFIED_PASS" and "L2" not in cert.layers_executed:
        msg = "CERTIFIED_PASS requires L2 dynamic verification"
        raise CertificateVerificationError(msg)

    return cert


def export_certificate_schema() -> dict[str, object]:
    """Export canonical JSON Schema for ``graderproof.certificate.v1``."""
    return Certificate.model_json_schema()
