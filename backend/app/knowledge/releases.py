"""Supported, immutable identifiers for knowledge releases used by readings."""

KNOWLEDGE_V1 = "knowledge-v1"
SUPPORTED_KNOWLEDGE_RELEASES = frozenset({KNOWLEDGE_V1})


def validate_knowledge_version(version: str) -> str:
    """Return *version* when it names a release this application understands."""
    if version not in SUPPORTED_KNOWLEDGE_RELEASES:
        raise ValueError(f"unsupported knowledge release: {version}")
    return version
