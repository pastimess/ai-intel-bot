from __future__ import annotations

import html
import re
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime


def parse_dt(value: str | None) -> datetime | None:
    if not value:
        return None
    text = value.strip()
    if not text:
        return None
    iso = text[:-1] + "+00:00" if text.endswith("Z") else text
    try:
        parsed = datetime.fromisoformat(iso)
    except ValueError:
        try:
            parsed = parsedate_to_datetime(text)
        except (TypeError, ValueError, IndexError):
            return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def strip_html(value: str) -> str:
    text = re.sub(r"(?is)<script\b.*?>.*?</script>", " ", value or "")
    text = re.sub(r"(?is)<style\b.*?>.*?</style>", " ", text)
    text = re.sub(r"(?s)<[^>]+>", " ", text)
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def contains_keyword(blob: str, keyword: str) -> bool:
    hay = blob.lower()
    kw = keyword.lower().strip()
    if not kw:
        return False
    if any("\u4e00" <= char <= "\u9fff" for char in kw):
        return kw in hay
    pattern = r"(?<![a-z0-9])" + re.escape(kw) + r"s?(?![a-z0-9])"
    return re.search(pattern, hay) is not None


def clip(text: str, limit: int = 220) -> str:
    clean = " ".join((text or "").split())
    if len(clean) <= limit:
        return clean
    return clean[: limit - 1].rstrip() + "…"
