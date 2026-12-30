from __future__ import annotations

import json
import os

from intelbot.http_client import HttpError, request_bytes
from intelbot.models import Item


def resolve_llm() -> tuple[str, str, str] | None:
    key = (os.environ.get("INTEL_LLM_API_KEY") or "").strip()
    base = (os.environ.get("INTEL_LLM_BASE_URL") or "").strip()
    model = (os.environ.get("INTEL_LLM_MODEL") or "").strip()
    if not key:
        return None
    return key, (base or "https://api.openai.com/v1").rstrip("/"), (model or "gpt-4o-mini")


def polish_judgement(seed: str, items: list[Item], trends: list[dict]) -> str | None:
    resolved = resolve_llm()
    if resolved is None:
        return None
    key, base, model = resolved
    bullets = []
    for item in items[:12]:
        bullets.append(f"- [{item.kind}] {item.title} ({item.source}, heat={int(item.engagement)})")
    trend_line = "，".join(f"{row['topic']}:{row['change']}" for row in trends[:6]) or "无"
    user = (
        "你是技术情报编辑。只根据下面的材料写一段中文「今日判断」，120到180个汉字。\n"
        "不要编造材料里没有的产品、数字、融资或结论。不要用列表，不要加标题。\n"
        "点出最值得看的主题，并说明依据来自新闻、仓库还是论文。\n\n"
        f"规则摘要：{seed}\n"
        f"趋势：{trend_line}\n"
        "材料：\n" + "\n".join(bullets)
    )
    payload = {
        "model": model,
        "temperature": 0.2,
        "messages": [
            {"role": "system", "content": "只输出一段中文判断。"},
            {"role": "user", "content": user},
        ],
    }
    try:
        raw, _headers = request_bytes(
            f"{base}/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
            timeout=45,
            retries=0,
        )
        data = json.loads(raw.decode("utf-8"))
        text = data["choices"][0]["message"]["content"].strip().strip('"')
    except (HttpError, KeyError, IndexError, json.JSONDecodeError, TypeError):
        return None
    if len(text) < 40:
        return None
    return text
