"""Utility helpers for normalisation, tokenisation, and pack caching."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List

SUPPORTED_LANGUAGES = ["hi", "bn", "mr", "te", "ta", "en"]


def normalize_text(text: str) -> str:
    """Lowercase and strip surrounding whitespace.

    Example:
        >>> normalize_text("  Va?i  ")
        'va?i'
    """

    return text.strip().lower()


def tokenize(text: str) -> List[str]:
    """Split text on whitespace while respecting basic punctuation."""

    return [token for token in normalize_text(text).replace("\n", " ").split(" ") if token]


@dataclass
class PackMetadata:
    """Lightweight pack manifest kept in-process."""

    version: str
    installed: bool = False
    size_mb: float = 12.0
    path: Path | None = None


@dataclass
class PackRegistry:
    """In-memory registry mirroring pack availability and installs."""

    packs: Dict[str, PackMetadata] = field(
        default_factory=lambda: {
            lang: PackMetadata(version="1.0.0", installed=False)
            for lang in SUPPORTED_LANGUAGES
        }
    )

    def has(self, language: str) -> bool:
        """Return True when the registry knows the language."""

        return language in self.packs

    def is_installed(self, language: str) -> bool:
        """Check if a pack was downloaded and unpacked."""

        return self.packs.get(language, PackMetadata("0")).installed

    def mark_installed(self, language: str) -> None:
        """Flag the pack as installed and allocate a pretend path."""

        meta = self.packs[language]
        meta.installed = True
        meta.path = Path("packs") / language

    def bump_version(self, language: str) -> None:
        """Increment semantic version for simulated updates."""

        meta = self.packs[language]
        major, minor, patch = map(int, meta.version.split("."))
        meta.version = f"{major}.{minor}.{patch + 1}"

    def version(self, language: str) -> str:
        """Fetch the installed version string."""

        return self.packs[language].version

    def remove(self, language: str) -> None:
        """Remove installation flag and path reference."""

        meta = self.packs[language]
        meta.installed = False
        meta.path = None

    def describe_all(self) -> Dict[str, Dict[str, str]]:
        """Return serialisable metadata for REST exposure."""

        return {
            lang: {
                "version": meta.version,
                "installed": str(meta.installed).lower(),
                "size_mb": f"{meta.size_mb:.1f}",
            }
            for lang, meta in self.packs.items()
        }
