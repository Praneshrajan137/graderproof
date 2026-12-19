"""GraderProof: zero-LLM-in-the-verdict-path certification for RL environments."""

from graderproof.certificate import (
    CertificateVerificationError,
    build_certificate,
    compute_verdict,
    export_certificate_schema,
    verify_certificate,
)
from graderproof.ir import (
    EXPLOIT_CLASSES,
    Certificate,
    ExploitClassId,
    ExploitClassSpec,
    ExploitWitness,
    FileDigest,
    ProbeId,
    ProbeResult,
    StaticFinding,
    TaskRef,
    Verdict,
)

__version__ = "0.1.0"

__all__ = [
    "EXPLOIT_CLASSES",
    "Certificate",
    "CertificateVerificationError",
    "ExploitClassId",
    "ExploitClassSpec",
    "ExploitWitness",
    "FileDigest",
    "ProbeId",
    "ProbeResult",
    "StaticFinding",
    "TaskRef",
    "Verdict",
    "__version__",
    "build_certificate",
    "compute_verdict",
    "export_certificate_schema",
    "verify_certificate",
]
