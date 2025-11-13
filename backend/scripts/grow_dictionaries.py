"""Grow per-language dictionary.txt files using real wordlists only.

This script reads `packs/<language>/dictionary.txt` files containing lines of
the form `token frequency` (space separated, lowercase tokens), validates
existing tokens against a provided lexicon, and appends additional REAL words
from that lexicon until each file reaches a target number of entries.

No synthetic token generation is performed anymore.

Example:
    $ python backend/scripts/grow_dictionaries.py \
        --languages hi,bn,mr,te,ta --target 1000 --input packs \
        --lexicon backend/data/wordlists --validate-existing
"""

from __future__ import annotations

import argparse
import random
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Tuple, Optional


TOKEN_RE = re.compile(r"^[a-z][a-z]*\s+\d+$")


@dataclass
class DictEntry:
    token: str
    freq: int


def read_dictionary(path: Path) -> Tuple[List[DictEntry], List[str], int]:
    """Return entries, passthrough lines, and size of prior generated block.

    Any previous block written by this script (header starting with
    "# Auto-generated additions (") is excluded from `entries` and its size
    returned as `prev_generated` so it can be replaced one-for-one.
    """

    entries: List[DictEntry] = []
    passthrough_lines: List[str] = []
    prev_generated = 0
    if not path.exists():
        return entries, passthrough_lines, prev_generated

    in_generated = False
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if line.startswith("# Auto-generated additions ("):
            in_generated = True
            continue
        if in_generated and not line:
            in_generated = False
            continue
        if in_generated:
            if TOKEN_RE.match(line):
                prev_generated += 1
            continue
        if not line or line.startswith("#"):
            passthrough_lines.append(raw)
            continue
        parts = line.split()
        if len(parts) == 2 and parts[1].isdigit():
            token, freq = parts[0].lower(), int(parts[1])
            entries.append(DictEntry(token=token, freq=freq))
        else:
            passthrough_lines.append(raw)
    return entries, passthrough_lines, prev_generated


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


def load_wordlist(lang: str, lexicon_root: Optional[Path]) -> List[str]:
    """Load real words (romanized) from lexicon_root/<lang>.txt if present."""

    candidate = (lexicon_root or Path("backend/data/wordlists")) / f"{lang}.txt"
    if candidate.exists():
        words = [w.strip().lower() for w in candidate.read_text(encoding="utf-8").splitlines() if w.strip() and not w.startswith("#")]
        # Deduplicate but keep order
        seen = set()
        out: List[str] = []
        for w in words:
            if w not in seen:
                seen.add(w)
                out.append(w)
        return out
    return []


def grow_one_language(
    language: str,
    root: Path,
    target: int,
    seed: int | None,
    dry_run: bool,
    *,
    lexicon_root: Optional[Path] = None,
    replace_generated: bool = False,
    actual_only: bool = False,
    validate_existing: bool = False,
) -> Tuple[int, int]:
    path = root / language / "dictionary.txt"
    entries, _, prev_generated = read_dictionary(path)
    existing_tokens = {e.token for e in entries}
    rng = random.Random(seed if seed is not None else (hash(language) & 0xFFFFFFFF))

    if replace_generated and prev_generated == 0:
        replace_generated = False

    # Optionally validate existing entries against lexicon (keep only real words)
    wordlist = load_wordlist(language, lexicon_root)
    wordset = set(wordlist)
    if validate_existing and wordlist:
        entries = [e for e in entries if e.token in wordset]
        existing_tokens = {e.token for e in entries}

    target_add = prev_generated if replace_generated else max(0, target - len(existing_tokens))
    generated: List[DictEntry] = []

    # Prefer real words from lexicon (required; no synthetic fallback)
    pool = [w for w in wordlist if w not in existing_tokens] if wordlist else []
    if pool:
        rng.shuffle(pool)
        for w in pool[:target_add]:
            existing_tokens.add(w)
            generated.append(DictEntry(token=w, freq=assign_frequency(rng)))
        target_add -= len(generated)

    # If still short, fail with an actionable message
    if target_add > 0:
        where = (lexicon_root or Path("backend/data/wordlists")) / f"{language}.txt"
        raise RuntimeError(
            f"Lexicon for '{language}' does not have enough unique words to reach target. "
            f"Add at least {target_add} more entries to {where}."
        )

    if dry_run:
        return len(entries), len(entries) + len(generated)

    if generated:
        header = f"# Auto-generated additions ({language}) to reach ~{target} entries"
        write_dictionary(path, entries, generated, header)
    return len(entries), len(entries) + len(generated)


def discover_languages(root: Path) -> List[str]:
    return sorted([p.name for p in root.iterdir() if p.is_dir()])


def main() -> None:
    parser = argparse.ArgumentParser(description="Grow dictionary.txt files to a target size (real words only)")
    parser.add_argument("--languages", help="Comma-separated list (e.g. hi,bn,mr,te,ta). Default: discover all in packs", default="")
    parser.add_argument("--input", default="packs", help="Root packs directory")
    parser.add_argument("--target", type=int, default=1000, help="Desired number of entries per dictionary")
    parser.add_argument("--seed", type=int, default=None, help="Random seed for reproducibility")
    parser.add_argument("--dry-run", action="store_true", help="Compute numbers without writing files")
    parser.add_argument("--lexicon", default="backend/data/wordlists", help="Directory containing <lang>.txt wordlists (romanized)")
    parser.add_argument("--replace-generated", action="store_true", help="Replace the previous auto-generated block with real words of the same count")
    parser.add_argument("--actual-only", action="store_true", help="(deprecated; no synthetic generation path)")
    parser.add_argument("--validate-existing", action="store_true", help="Remove tokens not present in the lexicon before growing")
    args = parser.parse_args()

    root = Path(args.input)
    if args.languages:
        languages = [s.strip() for s in args.languages.split(",") if s.strip()]
    else:
        languages = discover_languages(root)

    lexicon_root = Path(args.lexicon) if args.lexicon else None
    for lang in languages:
        before, after = grow_one_language(
            lang,
            root,
            args.target,
            args.seed,
            args.dry_run,
            lexicon_root=lexicon_root,
            replace_generated=args.replace_generated,
            actual_only=bool(args.actual_only),
            validate_existing=bool(args.validate_existing),
        )
        action = "would become" if args.dry_run else "now"
        print(f"{lang}: {before} -> {after} entries ({action} ~{args.target})")


if __name__ == "__main__":
    main()
