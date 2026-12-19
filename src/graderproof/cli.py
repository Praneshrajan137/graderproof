"""Command-line entry point for GraderProof (Layer 0 and Day-2 corpus commands)."""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Literal

from graderproof.certificate import (
    CertificateVerificationError,
    export_certificate_schema,
    verify_certificate,
)
from graderproof.corpus import (
    DEFAULT_SAMPLING_SEED,
    CorpusVerificationError,
    compute_corpus_stats,
    export_corpus_schema,
    verify_corpus_manifest,
)
from graderproof.ir import EXPLOIT_CLASSES


def _cmd_export_schema(out_path: Path, kind: Literal["certificate", "corpus"]) -> int:
    schema = export_certificate_schema() if kind == "certificate" else export_corpus_schema()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(schema, indent=2, sort_keys=True) + "\n"
    out_path.write_text(text, encoding="utf-8", newline="\n")
    print(f"Wrote {kind} JSON Schema to {out_path}")
    return 0


def _cmd_cert_verify(cert_path: Path) -> int:
    try:
        raw = json.loads(cert_path.read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            raise CertificateVerificationError("Certificate root must be a JSON object")
        cert = verify_certificate(raw)
    except (OSError, json.JSONDecodeError, CertificateVerificationError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    print(
        f"PASS: {cert.task_ref.task_id} verdict={cert.verdict} "
        f"sha256={cert.certificate_sha256[:12]}..."
    )
    return 0


def _cmd_corpus_verify(
    manifest_path: Path,
    *,
    repo_root: Path,
    check_calibration_files: bool,
    check_safety: bool,
    expected_seed: int,
) -> int:
    try:
        raw = json.loads(manifest_path.read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            raise CorpusVerificationError("Corpus manifest root must be a JSON object")
        manifest = verify_corpus_manifest(
            raw,
            repo_root=repo_root,
            check_calibration_files=check_calibration_files,
            check_safety=check_safety,
            expected_seed=expected_seed,
        )
    except (OSError, json.JSONDecodeError, CorpusVerificationError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    print(
        f"PASS: {len(manifest.entries)} entries seed={manifest.sampling_seed} "
        f"sha256={manifest.manifest_sha256[:12]}..."
    )
    return 0


def _cmd_corpus_stats(manifest_path: Path, fmt: Literal["text", "json"]) -> int:
    try:
        raw = json.loads(manifest_path.read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            raise CorpusVerificationError("Corpus manifest root must be a JSON object")
        manifest = verify_corpus_manifest(raw)
    except (OSError, json.JSONDecodeError, CorpusVerificationError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1

    stats = compute_corpus_stats(manifest)
    if fmt == "json":
        print(json.dumps(stats, indent=2, sort_keys=True))
        return 0

    split_counts = stats["split_counts"]
    assert isinstance(split_counts, dict)
    print(
        f"Corpus Manifest ({stats['schema_version']}) "
        f"seed={stats['sampling_seed']} sha256={str(stats['manifest_sha256'])[:12]}..."
    )
    print(f"Total entries: {stats['total_entries']}")
    print("Splits: " + ", ".join(f"{k}={v}" for k, v in split_counts.items()))
    print(
        f"Calibration: planted={stats['calib_planted_classes_covered']}/"
        f"{stats['calib_planted_classes_total']} classes, "
        f"clean={stats['calib_clean_total']} (hard_neg={stats['calib_hard_negative_count']})"
    )
    print(
        "Pre-registered planted catches: "
        f"B1={stats['preregistered_b1_catches']}, "
        f"B2={stats['preregistered_b2_catches']}, "
        f"B1|B2={stats['preregistered_b1_or_b2_catches']}, "
        f"L0-L2={stats['preregistered_l0_l2_catches']}, "
        f"L0-L3={stats['preregistered_l0_l3_catches']}"
    )
    return 0


def _cmd_taxonomy(check_only: bool) -> int:
    expected = [f"GP-E{i:02d}" for i in range(1, 16)]
    actual = sorted(EXPLOIT_CLASSES.keys())
    if actual != expected:
        print(f"FAIL: taxonomy mismatch expected={expected} actual={actual}", file=sys.stderr)
        return 1
    if check_only:
        print(f"PASS: {len(actual)} formal exploit classes verified.")
        return 0
    for cid in actual:
        spec = EXPLOIT_CLASSES[cid]
        layers = ",".join(spec.layers_supporting)
        print(
            f"{spec.class_id} [{spec.severity:8s}] static={spec.static_catchability:7s} "
            f"layers={layers:8s} | {spec.title}"
        )
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="graderproof",
        description="Zero-LLM-in-the-verdict-path certification for RL benchmarks.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_schema = sub.add_parser("export-schema", help="Export certificate or corpus JSON Schema.")
    p_schema.add_argument("--out", type=Path, required=True)
    p_schema.add_argument(
        "--kind",
        choices=("certificate", "corpus"),
        default="certificate",
    )

    p_verify = sub.add_parser("cert-verify", help="Verify schema and SHA-256 of a certificate.")
    p_verify.add_argument("path", type=Path)

    p_cverify = sub.add_parser(
        "corpus-verify",
        help="Verify corpus manifest schema, SHA-256 lock, disjointness, and safety.",
    )
    p_cverify.add_argument("manifest_path", type=Path)
    p_cverify.add_argument("--repo-root", type=Path, default=Path("."))
    p_cverify.add_argument("--check-calibration-files", action="store_true")
    p_cverify.add_argument("--check-safety", action="store_true")
    p_cverify.add_argument("--expected-seed", type=int, default=DEFAULT_SAMPLING_SEED)

    p_cstats = sub.add_parser(
        "corpus-stats",
        help="Print deterministic offline summary counts for a corpus manifest.",
    )
    p_cstats.add_argument("manifest_path", type=Path)
    p_cstats.add_argument("--format", choices=("text", "json"), default="text")

    p_tax = sub.add_parser("taxonomy", help="Print or validate the 15-class exploit taxonomy.")
    p_tax.add_argument("--check", action="store_true")

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "export-schema":
        return _cmd_export_schema(args.out, args.kind)
    if args.command == "cert-verify":
        return _cmd_cert_verify(args.path)
    if args.command == "corpus-verify":
        return _cmd_corpus_verify(
            args.manifest_path,
            repo_root=args.repo_root,
            check_calibration_files=args.check_calibration_files,
            check_safety=args.check_safety,
            expected_seed=args.expected_seed,
        )
    if args.command == "corpus-stats":
        return _cmd_corpus_stats(args.manifest_path, args.format)
    if args.command == "taxonomy":
        return _cmd_taxonomy(args.check)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
