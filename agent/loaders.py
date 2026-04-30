from __future__ import annotations

import json
from pathlib import Path

from agent.models import ApiSpec, DefectRecord


def load_requirements(path: str | Path) -> str:
    return Path(path).read_text(encoding="utf-8")


def load_defects(path: str | Path) -> list[DefectRecord]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return [DefectRecord.model_validate(item) for item in data]


def load_api_spec(path: str | Path) -> ApiSpec:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return ApiSpec.model_validate(data)
