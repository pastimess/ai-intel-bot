from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import yaml


@dataclass
class Domain:
    id: str
    name: str
    keywords: list[str]


@dataclass
class RssFeed:
    name: str
    url: str


@dataclass
class Config:
    domains: list[Domain]
    lookback_hours: int = 36
    paper_lookback_hours: int = 168
    news_limit: int = 12
    oss_limit: int = 8
    paper_limit: int = 6
    output_dir: str = "reports"
    timezone: str = "Asia/Shanghai"
    hn_enabled: bool = True
    hn_queries: list[str] = field(default_factory=list)
    hn_min_points: int = 40
    github_enabled: bool = True
    github_queries: list[str] = field(default_factory=list)
    github_watch: list[str] = field(default_factory=list)
    arxiv_enabled: bool = True
    arxiv_query: str = ""
    rss_enabled: bool = True
    rss_feeds: list[RssFeed] = field(default_factory=list)


def load_config(path: str | Path) -> Config:
    raw = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
    if not isinstance(raw, dict):
        raise ValueError("config.yaml 必须是一个映射")
    domains = []
    for entry in raw.get("domains") or []:
        keywords = [str(k).strip() for k in entry.get("keywords") or [] if str(k).strip()]
        if not entry.get("id") or not entry.get("name") or not keywords:
            raise ValueError("每个领域都需要 id、name 和 keywords")
        domains.append(Domain(id=str(entry["id"]), name=str(entry["name"]), keywords=keywords))
    if not domains:
        raise ValueError("至少配置一个领域")

    limits = raw.get("limits") or {}
    sources = raw.get("sources") or {}
    hn = sources.get("hackernews") or {}
    gh = sources.get("github") or {}
    ax = sources.get("arxiv") or {}
    rss = sources.get("rss") or {}
    feeds = [
        RssFeed(name=str(item["name"]), url=str(item["url"]))
        for item in (rss.get("feeds") or [])
        if item.get("name") and item.get("url")
    ]
    return Config(
        domains=domains,
        lookback_hours=int(raw.get("lookback_hours") or 36),
        paper_lookback_hours=int(raw.get("paper_lookback_hours") or 168),
        news_limit=int(limits.get("news") or 12),
        oss_limit=int(limits.get("oss") or 8),
        paper_limit=int(limits.get("papers") or 6),
        output_dir=str(raw.get("output_dir") or "reports"),
        timezone=str(raw.get("timezone") or "Asia/Shanghai"),
        hn_enabled=bool(hn.get("enabled", True)),
        hn_queries=[str(q) for q in (hn.get("queries") or [])],
        hn_min_points=int(hn.get("min_points") or 40),
        github_enabled=bool(gh.get("enabled", True)),
        github_queries=[str(q) for q in (gh.get("queries") or [])],
        github_watch=[str(q) for q in (gh.get("watch") or [])],
        arxiv_enabled=bool(ax.get("enabled", True)),
        arxiv_query=str(ax.get("query") or ""),
        rss_enabled=bool(rss.get("enabled", True)),
        rss_feeds=feeds,
    )
