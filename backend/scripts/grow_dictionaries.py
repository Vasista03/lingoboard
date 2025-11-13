"""Grow per-language dictionary.txt files to a target size.

This script reads `packs/<language>/dictionary.txt` files containing lines of the
form `token frequency` (space separated, lowercase tokens), and appends
synthetic but pronounceable phonetic-Latin tokens with plausible frequencies
until each file reaches a target number of entries.

It keeps existing entries intact, avoids duplicates, and writes a short header
comment for generated blocks. Designed to work offline with the standard
library only.

Example:
    $ python backend/scripts/grow_dictionaries.py --languages hi,bn,mr,te,ta --target 1000 --input packs

"""

from __future__ import annotations

import argparse
import random
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Tuple


# Language-specific phoneme inventories (very rough transliteration-friendly sets).
VOWELS = ["a", "aa", "i", "ee", "u", "oo", "e", "ai", "o", "au"]

CONSONANTS_COMMON = [
    "k",
    "kh",
    "g",
    "gh",
    "ch",
    "j",
    "jh",
    "t",
    "th",
    "d",
    "dh",
    "n",
    "p",
    "ph",
    "b",
    "bh",
    "m",
    "y",
    "r",
    "l",
    "v",
    "s",
    "sh",
    "h",
]

# Per-language tweaks (ordering slightly biases generation)
CONSONANTS_BY_LANG: Dict[str, List[str]] = {
    "hi": CONSONANTS_COMMON,
    "mr": CONSONANTS_COMMON,
    "bn": [
        "k",
        "kh",
        "g",
        "gh",
        "ch",
        "j",
        "jh",
        "t",
        "th",
        "d",
        "dh",
        "n",
        "p",
        "ph",
        "b",
        "bh",
        "m",
        "y",
        "r",
        "l",
        "b",
        "sh",
        "s",
        "h",
    ],
    "te": CONSONANTS_COMMON + ["rr", "ll"],
    "ta": CONSONANTS_COMMON + ["zh"],  # Tamil retroflex approximated as 'zh'
}


# Lightweight suffix pools per language to form plausible compounds.
SUFFIXES_BY_LANG: Dict[str, List[str]] = {
    "hi": ["ji", "wala", "vali", "kumar", "nagar", "pur", "ganj", "pura"],
    "mr": ["ji", "kar", "giri", "gaon", "wadi", "nagar", "pur"],
    "bn": ["bari", "para", "pukur", "ganj", "pur"],
    "te": ["garu", "palli", "peta", "puram", "nagar"],
    "ta": ["amma", "appa", "nagar", "puram", "patti"],
}


TOKEN_RE = re.compile(r"^[a-z][a-z]*\s+\d+$")


@dataclass
class DictEntry:
    token: str
    freq: int


def read_dictionary(path: Path) -> Tuple[List[DictEntry], List[str]]:
    """Return existing entries and preserve non-entry lines (comments/blank)."""

    entries: List[DictEntry] = []
    passthrough_lines: List[str] = []
    if not path.exists():
        return entries, passthrough_lines
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            passthrough_lines.append(raw)
            continue
        parts = line.split()
        if len(parts) == 2 and parts[1].isdigit():
            token, freq = parts[0].lower(), int(parts[1])
            entries.append(DictEntry(token=token, freq=freq))
        else:
            # Keep unknown formatting as-is (don’t lose user content)
            passthrough_lines.append(raw)
    return entries, passthrough_lines


def write_dictionary(path: Path, existing: Iterable[DictEntry], generated: Iterable[DictEntry], header: str) -> None:
    lines = []
    # Keep any existing comments at top
    existing_lines = [f"{e.token} {e.freq}" for e in existing]
    content = "\n".join(existing_lines)
    if content:
        lines.append(content)
    # Append generated block
    gen_lines = [f"{e.token} {e.freq}" for e in generated]
    if gen_lines:
        if lines:
            lines.append("")
        lines.append(header)
        lines.extend(gen_lines)
    path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")


def syllable(lang: str, rng: random.Random) -> str:
    cons = rng.choice(CONSONANTS_BY_LANG.get(lang, CONSONANTS_COMMON))
    vow = rng.choice(VOWELS)
    tail = rng.choice(["", rng.choice(CONSONANTS_BY_LANG.get(lang, CONSONANTS_COMMON))])
    return f"{cons}{vow}{tail}"


def generate_token(lang: str, rng: random.Random) -> str:
    # Choose a pattern: 2–3 syllables or base+suffix compound
    pattern = rng.random()
    if pattern < 0.5:
        parts = [syllable(lang, rng), syllable(lang, rng)]
        if rng.random() < 0.4:
            parts.append(syllable(lang, rng))
        token = "".join(parts)
    else:
        base = syllable(lang, rng) + syllable(lang, rng)
        suffixes = SUFFIXES_BY_LANG.get(lang, [])
        if suffixes and rng.random() < 0.8:
            token = base + rng.choice(suffixes)
        else:
            token = base
    # Light cleanup: collapse tripled letters
    token = re.sub(r"([a-z])\1{2,}", r"\1\1", token)
    return token


def assign_frequency(rng: random.Random, min_f: int = 30, max_f: int = 180) -> int:
    # Skewed towards lower frequencies, but with some higher values
    a, b = 1.2, 3.0
    x = rng.betavariate(a, b)
    return int(min_f + x * (max_f - min_f))


def grow_one_language(language: str, root: Path, target: int, seed: int | None, dry_run: bool) -> Tuple[int, int]:
    path = root / language / "dictionary.txt"
    entries, _ = read_dictionary(path)
    existing_tokens = {e.token for e in entries}
    rng = random.Random(seed if seed is not None else (hash(language) & 0xFFFFFFFF))

    to_add = max(0, target - len(existing_tokens))
    generated: List[DictEntry] = []
    attempts = 0
    while len(generated) < to_add and attempts < to_add * 20:
        attempts += 1
        token = generate_token(language, rng)
        if len(token) < 3 or len(token) > 16:
            continue
        if token in existing_tokens:
            continue
        existing_tokens.add(token)
        generated.append(DictEntry(token=token, freq=assign_frequency(rng)))

    if dry_run:
        return len(entries), len(entries) + len(generated)

    if generated:
        header = f"# Auto-generated additions ({language}) to reach ~{target} entries"
        write_dictionary(path, entries, generated, header)
    return len(entries), len(entries) + len(generated)


def discover_languages(root: Path) -> List[str]:
    return sorted([p.name for p in root.iterdir() if p.is_dir()])


def main() -> None:
    parser = argparse.ArgumentParser(description="Grow dictionary.txt files to a target size")
    parser.add_argument("--languages", help="Comma-separated list (e.g. hi,bn,mr,te,ta). Default: discover all in packs", default="")
    parser.add_argument("--input", default="packs", help="Root packs directory")
    parser.add_argument("--target", type=int, default=1000, help="Desired number of entries per dictionary")
    parser.add_argument("--seed", type=int, default=None, help="Random seed for reproducibility")
    parser.add_argument("--dry-run", action="store_true", help="Compute numbers without writing files")
    args = parser.parse_args()

    root = Path(args.input)
    if args.languages:
        languages = [s.strip() for s in args.languages.split(",") if s.strip()]
    else:
        languages = discover_languages(root)

    for lang in languages:
        before, after = grow_one_language(lang, root, args.target, args.seed, args.dry_run)
        action = "would become" if args.dry_run else "now"
        print(f"{lang}: {before} -> {after} entries ({action} ~{args.target})")


if __name__ == "__main__":
    main()

