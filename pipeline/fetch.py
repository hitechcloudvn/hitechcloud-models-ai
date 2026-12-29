"""Download a config's pinned base model, waiting out Hugging Face rate limits.

Usage: python -m pipeline.fetch configs/x.yaml   (then set HF_HUB_OFFLINE=1)
"""

import sys
import time
from pathlib import Path

import yaml
from huggingface_hub import snapshot_download


def main():
    cfg = yaml.safe_load(Path(sys.argv[1]).read_text("utf-8"))
    for attempt in range(8):
        try:
            snapshot_download(
                cfg["base_model"],
                revision=cfg["revision"],
                allow_patterns=["*.json", "*.jinja", "*.safetensors", "*.model", "*.txt"],
                max_workers=2,
            )
            return
        except Exception as e:  # any network or rate-limit error is worth another try
            print(f"attempt {attempt + 1} failed: {e}", flush=True)
            time.sleep(60 * (attempt + 1))
    raise SystemExit("could not download the base model")


if __name__ == "__main__":
    main()
