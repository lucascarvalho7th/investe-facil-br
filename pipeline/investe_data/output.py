"""Writes the JSON files the site reads, each wrapped with where the data came from and when."""

from __future__ import annotations

import json
import math
from dataclasses import asdict, dataclass
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

BRT = timezone(timedelta(hours=-3), "BRT")  # Brasília time (no DST since 2019)


def now_brt() -> datetime:
    return datetime.now(BRT).replace(microsecond=0)


@dataclass
class Source:
    """A citation shown next to each number on the site (the ⓘ badge)."""

    id: str
    name: str  # e.g. "Banco Central do Brasil — SGS 432 (Meta Selic)"
    url: str  # page a person can open to check the number
    reference_date: str | None = None  # date the value refers to (ISO), e.g. last quote date
    fetched_at: str | None = None  # when our script downloaded it (ISO, BRT)
    note: str | None = None

    def stamp(self, reference_date: date | str | None = None) -> "Source":
        if reference_date is not None:
            self.reference_date = reference_date if isinstance(reference_date, str) else reference_date.isoformat()
        self.fetched_at = now_brt().isoformat()
        return self


def _clean(obj: Any) -> Any:
    """Make data JSON-safe: NaN/inf -> None, dates -> ISO strings, dataclasses -> dicts."""
    if isinstance(obj, float):
        return None if math.isnan(obj) or math.isinf(obj) else round(obj, 6)
    if isinstance(obj, (date, datetime)):
        return obj.isoformat()
    if isinstance(obj, Source):
        return _clean(asdict(obj))
    if isinstance(obj, dict):
        return {k: _clean(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_clean(v) for v in obj]
    return obj


def write_json(out_dir: Path, name: str, payload: dict[str, Any]) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{name}.json"
    body = {"generated_at": now_brt().isoformat(), **payload}
    path.write_text(json.dumps(_clean(body), ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return path


def read_json(out_dir: Path, name: str) -> dict[str, Any] | None:
    path = out_dir / f"{name}.json"
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return None
