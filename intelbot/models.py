from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass
class Item:
    title: str
    url: str
    source: str
    kind: str
    summary: str = ""
    published: datetime | None = None
    engagement: float = 0.0
    domain_ids: list[str] = field(default_factory=list)
    meta: dict = field(default_factory=dict)

    def blob(self) -> str:
        extra = " ".join(str(x) for x in self.meta.get("topics") or [])
        return f"{self.title} {self.summary} {extra}"


@dataclass
class SourceStatus:
    name: str
    fetched: int
    error: str | None = None


def utcnow() -> datetime:
    return datetime.now(timezone.utc)
