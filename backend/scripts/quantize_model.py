"""Quantise TensorFlow models to INT8 with NNAPI hints for ARM devices."""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path

try:  # TensorFlow is optional at generation time.
    import tensorflow as tf  # type: ignore
except Exception:  # pragma: no cover
    tf = None  # type: ignore


def quantize(model_path: Path, output_path: Path) -> Path:
    """Quantise the provided model or fallback to copying the file."""

    if "<" in model_path.as_posix() or ">" in model_path.as_posix():
        raise ValueError(
            "Replace the <name> placeholder with an actual model path (e.g. models/demo_lm/model.tflite)."
        )
    if not model_path.exists():
        raise FileNotFoundError(
            f"Model path '{model_path}' does not exist. Generate a SavedModel or point to a .tflite file."
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    if tf is None:
        if model_path.is_dir():
            raise RuntimeError(
                "TensorFlow is not installed, so SavedModel directories cannot be quantised. "
                "Install tensorflow or pass an existing .tflite file."
            )
        return Path(shutil.copy(model_path, output_path))

    converter = tf.lite.TFLiteConverter.from_saved_model(str(model_path))
    converter.optimizations = [tf.lite.Optimize.DEFAULT]
    converter.target_spec.supported_types = [tf.float16]
    converter.target_spec.supported_ops = [tf.lite.OpsSet.TFLITE_BUILTINS_INT8]
    converter.experimental_new_converter = True
    converter.target_spec.supported_backends = ["NNAPI"]
    tflite_model = converter.convert()
    output_path.write_bytes(tflite_model)
    return output_path


def main() -> None:
    """CLI wrapper to quantise a model for ARM deployment.

    Example:
        $ python quantize_model.py --model models/lm --output dist/lm_quant.tflite
    """

    parser = argparse.ArgumentParser(description="LingoType quantiser")
    parser.add_argument("--model", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    result = quantize(Path(args.model), Path(args.output))
    print(f"Quantised model stored at {result}")


if __name__ == "__main__":
    main()
