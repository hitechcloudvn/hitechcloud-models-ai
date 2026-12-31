"""Print the workflow outputs `models` and `version`: which configs still need a release.

Usage: python -m pipeline.plan existing_tags.txt [config-name] [version]

The version defaults to the VERSION file; give one to patch a single model.
"""

import json
import sys
from pathlib import Path

import yaml


def plan(tags, wanted, version, folder=Path("configs")):
    models = []
    for path in sorted(folder.glob("*.yaml")):
        cfg = yaml.safe_load(path.read_text("utf-8"))
        runner, train = cfg["runner"], cfg["train"]
        hosted = isinstance(runner, str)
        # GPU configs need a self-hosted runner, so they only run when asked for by name.
        chosen = path.stem == wanted if wanted else hosted
        if chosen and f"{path.stem}-v{version}" not in tags:
            models.append(
                {
                    "model": path.stem,
                    "runner": json.dumps(runner),
                    "rounds": train.get("rounds", 1),
                    "resume_run_id": str(train.get("resume_run_id", "")),
                    "shards": json.dumps(list(range(cfg["eval"].get("shards", 1)))),
                }
            )
    if wanted and not (folder / f"{wanted}.yaml").exists():
        raise SystemExit(f"no such config: {wanted}")
    return models


if __name__ == "__main__":
    version = (sys.argv[3] if len(sys.argv) > 3 else "") or Path("VERSION").read_text().strip()
    tags = set(Path(sys.argv[1]).read_text().split())
    print("models=" + json.dumps(plan(tags, sys.argv[2] if len(sys.argv) > 2 else "", version)))
    print("version=" + version)
