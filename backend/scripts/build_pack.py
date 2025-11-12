"""Assemble per-language packs by bundling dictionaries and models."""

from __future__ import annotations

import argparse
import json
import zipfile
from pathlib import Path

PACK_CONTENTS = [
    "dictionary.txt",
    "symspell.bin",
    "lid_model.tflite",
    "lm_quantized.tflite",
    "transliteration.fst",
]


def assemble_pack(language: str, input_root: Path, output_root: Path) -> Path:
    """Bundle artefacts into a compressed pack for distribution."""

    output_root.mkdir(parents=True, exist_ok=True)
    pack_path = output_root / f"{language}_pack.zip"
    manifest = {"language": language, "files": []}
    with zipfile.ZipFile(pack_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for filename in PACK_CONTENTS:
            file_path = input_root / language / filename
            if not file_path.exists():
                file_path.parent.mkdir(parents=True, exist_ok=True)
                file_path.write_text(f"placeholder for {filename}\n", encoding="utf-8")
            archive.write(file_path, arcname=file_path.name)
            manifest["files"].append(file_path.name)
        archive.writestr("manifest.json", json.dumps(manifest, indent=2))
    return pack_path


def main() -> None:
    """Parse arguments and build packs for requested languages.

    Example:
        $ python build_pack.py --language hi --input packs --output dist
    """

    parser = argparse.ArgumentParser(description="LingoType pack builder")
    parser.add_argument("--language", required=True)
    parser.add_argument("--input", default="packs")
    parser.add_argument("--output", default="dist")
    args = parser.parse_args()

    pack_path = assemble_pack(args.language, Path(args.input), Path(args.output))
    print(f"Pack created at {pack_path}")


if __name__ == "__main__":
    main()
