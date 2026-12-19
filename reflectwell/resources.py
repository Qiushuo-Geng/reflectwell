"""Sample community-resource guide loaded from data/resources.json."""

import json
from pathlib import Path

from .corpus import RESOURCES_PATH

REQUIRED_FIELDS = ("name", "phone", "description")


def load_resources(path: Path | str = RESOURCES_PATH) -> dict[str, list[dict]]:
    guide = json.loads(Path(path).read_text(encoding="utf-8"))
    for category, entries in guide.items():
        if not entries:
            raise ValueError(f"Resource category '{category}' has no entries")
        for entry in entries:
            missing = [f for f in REQUIRED_FIELDS if not entry.get(f)]
            if missing:
                raise ValueError(
                    f"Resource entry in '{category}' missing fields: {missing}"
                )
    return guide


def get_resources(guide: dict[str, list[dict]], category: str) -> list[dict]:
    return guide.get(category, [])
