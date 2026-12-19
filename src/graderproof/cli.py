"""Command-line entry point for GraderProof (Day-1 Layer 0 commands)."""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from pathlib import Path

from graderproof.certificate import (
    CertificateVerificationError,
    export_certificate_schema,
    verify_certificate,
)
from graderproof.ir import EXPLOIT_CLASSES


def _cmd_export_schema(out_path: Path) -> int:
    schema = export_certificate_schema()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(schema, indent=2, sort_keys=True) + "\n"
    out_path.write_text(text, encoding="utf-8")
    print(f"Wrote JSON Schema to {out_path}")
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

    p_schema = sub.add_parser("export-schema", help="Export certificate.v1 JSON Schema.")
    p_schema.add_argument("--out", type=Path, required=True)

    p_verify = sub.add_parser("cert-verify", help="Verify schema and SHA-256 of a certificate.")
    p_verify.add_argument("path", type=Path)

    p_tax = sub.add_parser("taxonomy", help="Print or validate the 15-class exploit taxonomy.")
    p_tax.add_argument("--check", action="store_true")

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "export-schema":
        return _cmd_export_schema(args.out)
    if args.command == "cert-verify":
        return _cmd_cert_verify(args.path)
    if args.command == "taxonomy":
        return _cmd_taxonomy(args.check)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
