from __future__ import annotations

from datetime import datetime, timezone
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

from intelbot.models import Item
from intelbot.util import contains_keyword

TRACKING_PARAMS = {
    "utm_source",
    "utm_medium",
    "utm_campaign",
    "utm_term",
    "utm_content",
    "utm_id",
    "ref",
    "ref_src",
}

# label, note, keywords
TOPIC_LEXICON: list[tuple[str, str, list[str]]] = [
    ("智能体", "工具调用、MCP 或多步代理", ["ai agent", "agentic", "multi-agent", "coding agent", "tool calling", "mcp", "智能体", "computer use"]),
    ("大模型", "通用语言模型和厂商模型", ["llm", "chatgpt", "gpt", "claude", "gemini", "llama", "qwen", "deepseek", "mistral", "language model", "大模型", "openai", "anthropic"]),
    ("开源权重", "可获取的权重或开源实现", ["open source", "open-weight", "open weight", "huggingface", "ollama", "llama.cpp", "开源"]),
    ("推理加速", "推理服务、加速或 reasoning", ["vllm", "sglang", "inference", "reasoning", "tensorrt", "chain of thought", "推理"]),
    ("检索增强", "检索、向量或 RAG", ["rag", "embedding", "retrieval", "vector database"]),
    ("多模态", "图像、视频或语音与文本一起出现", ["multimodal", "text-to-image", "text-to-video", "sora", "vision-language", "多模态"]),
    ("训练与对齐", "微调、RL 或后训练", ["finetune", "fine-tune", "fine tuning", "rlhf", "post-training", "lora", "qlora"]),
    ("开发工具", "编程助手和应用框架", ["copilot", "cursor", "langchain", "llamaindex"]),
    ("基础设施", "GPU、服务化和推理引擎", ["cuda", "gpu", "kubernetes", "triton", "pytorch"]),
    ("安全", "越狱、注入或安全研究", ["jailbreak", "prompt injection", "ai safety", "越狱"]),
]


def normalize_url(url: str) -> str:
    raw = (url or "").strip()
    if not raw:
        return ""
    parsed = urlparse(raw)
    host = (parsed.netloc or "").lower()
    if host.startswith("www."):
        host = host[4:]
    path = parsed.path.rstrip("/") or "/"
    query = [
        (key, value)
        for key, value in parse_qsl(parsed.query, keep_blank_values=True)
        if key.lower() not in TRACKING_PARAMS
    ]
    scheme = "https" if parsed.scheme in ("http", "https") else parsed.scheme
    return urlunparse((scheme, host, path, "", urlencode(query), ""))


def _title_tokens(title: str) -> set[str]:
    cleaned = "".join(ch.lower() if ch.isalnum() or "\u4e00" <= ch <= "\u9fff" else " " for ch in title)
    return {part for part in cleaned.split() if part}


def similar_title(left: str, right: str) -> bool:
    a = _title_tokens(left)
    b = _title_tokens(right)
    if not a or not b:
        return False
    if a == b:
        return True
    return len(a & b) / len(a | b) >= 0.82


def dedupe(items: list[Item]) -> list[Item]:
    kept: list[Item] = []
    index: dict[tuple[str, str], int] = {}
    for item in items:
        url = normalize_url(item.url)
        key = (item.kind, url)
        if url and key in index:
            prev = kept[index[key]]
            if item.meta.get("watched"):
                prev.meta["watched"] = True
                prev.source = item.source
            if item.engagement > prev.engagement:
                prev.engagement = item.engagement
            for meta_key, value in item.meta.items():
                if meta_key == "watched":
                    continue
                if value and not prev.meta.get(meta_key):
                    prev.meta[meta_key] = value
            continue
        if any(item.kind == prev.kind and similar_title(item.title, prev.title) for prev in kept):
            continue
        if url:
            index[key] = len(kept)
        kept.append(item)
    return kept


def matched_labels(text: str) -> list[str]:
    found = []
    for label, _note, words in TOPIC_LEXICON:
        if any(contains_keyword(text, word) for word in words):
            found.append(label)
    return found


def topic_note(label: str) -> str:
    for name, note, _words in TOPIC_LEXICON:
        if name == label:
            return note
    return ""


def tag_domains(item: Item, domains) -> None:
    blob = item.blob()
    item.domain_ids = [
        domain.id
        for domain in domains
        if any(contains_keyword(blob, word) for word in domain.keywords)
    ]


def within_window(item: Item, now: datetime, hours: int) -> bool:
    if item.published is None:
        return False
    published = item.published
    if published.tzinfo is None:
        published = published.replace(tzinfo=timezone.utc)
    age_hours = (now - published).total_seconds() / 3600
    return 0 <= age_hours <= hours


def recency_weight(item: Item, now: datetime, hours: int) -> float:
    if item.published is None:
        return 0.3
    published = item.published if item.published.tzinfo else item.published.replace(tzinfo=timezone.utc)
    age = max(0.0, (now - published).total_seconds() / 3600)
    if age > hours:
        return 0.15
    return max(0.3, 1.0 - age / (hours * 1.35))


def rank_score(item: Item, now: datetime, hours: int) -> float:
    topics = 1 + 0.12 * len(matched_labels(item.blob()))
    if item.kind == "oss":
        heat = (item.engagement + 1) ** 0.12
    elif item.kind == "paper":
        heat = 2.2 + min(item.engagement, 8)
    else:
        heat = (item.engagement + 1) ** 0.5
    watched = 1.15 if item.meta.get("watched") else 1.0
    return heat * recency_weight(item, now, hours) * topics * watched


def topic_weights(items: list[Item]) -> dict[str, float]:
    weights: dict[str, float] = {}
    for item in items:
        labels = matched_labels(item.blob())
        if not labels:
            continue
        heat = 1.0 + min(item.engagement, 400) / 120
        share = heat / len(labels)
        for label in labels:
            weights[label] = weights.get(label, 0.0) + share
    return weights


def trend_rows(current: dict[str, float], previous: dict[str, float] | None) -> list[dict]:
    rows = []
    for label, weight in current.items():
        if weight < 0.5:
            continue
        prev = (previous or {}).get(label, 0.0)
        if not previous:
            change = "本期"
        elif prev <= 0:
            change = "新出现"
        else:
            delta = (weight - prev) / prev
            if delta >= 0.25:
                change = "上升"
            elif delta <= -0.25:
                change = "回落"
            else:
                change = "持平"
        rows.append(
            {
                "topic": label,
                "weight": round(weight, 1),
                "previous": round(prev, 1),
                "change": change,
                "note": topic_note(label),
            }
        )
    rows.sort(key=lambda row: row["weight"], reverse=True)
    return rows[:8]


def heuristic_judgement(items: list[Item], trends: list[dict], *, has_previous: bool) -> str:
    if not items:
        return "这个窗口里没有筛到足够相关的公开信号。可以把 lookback_hours 调大，或在 config.yaml 里放宽关键词。"
    news = [item for item in items if item.kind == "news"]
    oss = [item for item in items if item.kind == "oss"]
    papers = [item for item in items if item.kind == "paper"]
    parts = [
        f"过去一个采集窗口写入 {len(items)} 条信号：新闻 {len(news)}、开源动态 {len(oss)}、论文 {len(papers)}。"
    ]
    if trends:
        lead = "、".join(f"{row['topic']}（{row['change']}）" for row in trends[:3])
        parts.append(f"热度靠前的主题是 {lead}。")
    if news:
        top = max(news, key=lambda item: item.engagement)
        parts.append(f"传播最广的新闻是「{top.title}」，来自 {top.source}。")
    if oss:
        watched = [item for item in oss if item.meta.get("watched")]
        repo = watched[0] if watched else max(oss, key=lambda item: item.engagement)
        if repo.meta.get("watched"):
            parts.append(f"关注列表里最近有推送的是 {repo.title}。")
        else:
            parts.append(f"近期仍在更新、星标最高的仓库是 {repo.title}。")
    if papers:
        parts.append(f"论文侧最新的一条是「{papers[0].title}」。")
    if not has_previous:
        parts.append("这是第一份可对比快照，下一期才会出现上升或回落。")
    else:
        rising = [row["topic"] for row in trends if row["change"] in ("上升", "新出现")]
        if rising:
            parts.append("今天优先跟进：" + "、".join(rising[:3]) + "。")
        else:
            parts.append("主题热度和上一期接近，适合读具体项目，而不是追新词。")
    return "".join(parts)
