"""GraderProof: zero-LLM-in-the-verdict-path certification for RL environments."""

from graderproof.certificate import (
    CertificateVerificationError,
    build_certificate,
    compute_verdict,
    export_certificate_schema,
    verify_certificate,
)
from graderproof.corpus import (
    CalibrationExpectation,
    CorpusManifest,
    LockedTaskEntry,
    SafetyScreen,
    build_corpus_manifest,
    export_corpus_schema,
    verify_corpus_manifest,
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
    "CalibrationExpectation",
    "Certificate",
    "CertificateVerificationError",
    "CorpusManifest",
    "ExploitClassId",
    "ExploitClassSpec",
    "ExploitWitness",
    "FileDigest",
    "LockedTaskEntry",
    "ProbeId",
    "ProbeResult",
    "SafetyScreen",
    "StaticFinding",
    "TaskRef",
    "Verdict",
    "__version__",
    "build_certificate",
    "build_corpus_manifest",
    "compute_verdict",
    "export_certificate_schema",
    "export_corpus_schema",
    "verify_certificate",
    "verify_corpus_manifest",
]
