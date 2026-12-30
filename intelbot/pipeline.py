from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from intelbot.analyze import (
    dedupe,
    heuristic_judgement,
    rank_score,
    tag_domains,
    topic_weights,
    trend_rows,
    within_window,
)
from intelbot.collectors import collect_arxiv, collect_github, collect_hackernews, collect_rss
from intelbot.config import Config, load_config
from intelbot.llm import polish_judgement
from intelbot.models import Item, SourceStatus, utcnow
from intelbot.report import local_zone, render_report


def select_items(cfg: Config, raw: list[Item], now: datetime) -> tuple[list[Item], list[Item], list[Item], list[Item], int, bool]:
    fresh = []
    for item in raw:
        if not item.title or not item.url:
            continue
        if item.meta.get("points") is not None and item.meta["points"] < cfg.hn_min_points:
            continue
        hours = cfg.paper_lookback_hours if item.kind == "paper" else cfg.lookback_hours
        if not within_window(item, now, hours):
            continue
        fresh.append(item)
    fresh = dedupe(fresh)
    for item in fresh:
        tag_domains(item, cfg.domains)
    matched = [item for item in fresh if item.domain_ids or item.meta.get("watched")]
    widened = len(matched) < 5
    pool = fresh if widened else matched

    def top_news_or_papers(kind: str, limit: int) -> list[Item]:
        rows = [item for item in pool if item.kind == kind]
        rows.sort(key=lambda item: (-rank_score(item, now, cfg.lookback_hours), item.title))
        return rows[:limit]

    def top_oss(limit: int) -> list[Item]:
        rows = [item for item in pool if item.kind == "oss"]
        rows.sort(
            key=lambda item: (
                0 if item.meta.get("watched") else 1,
                -(item.published.timestamp() if item.published else 0),
                -item.engagement,
            )
        )
        return rows[:limit]

    def top_papers(limit: int) -> list[Item]:
        rows = [item for item in pool if item.kind == "paper"]
        rows.sort(
            key=lambda item: (
                -(item.published.timestamp() if item.published else 0),
                -rank_score(item, now, cfg.paper_lookback_hours),
            )
        )
        return rows[:limit]

    news = top_news_or_papers("news", cfg.news_limit)
    oss = top_oss(cfg.oss_limit)
    papers = top_papers(cfg.paper_limit)
    return news, oss, papers, fresh, len(fresh), widened


def load_previous(output_dir: Path, today: str) -> dict | None:
    history = output_dir / "history"
    if not history.exists():
        return None
    for path in sorted(history.glob("*.json"), reverse=True):
        if path.stem == today:
            continue
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
    return None


def write_outputs(cfg: Config, date_label: str, markdown: str, snapshot: dict) -> None:
    root = Path(cfg.output_dir)
    history = root / "history"
    history.mkdir(parents=True, exist_ok=True)
    (root / f"{date_label}.md").write_text(markdown, encoding="utf-8")
    (root / "latest.md").write_text(markdown, encoding="utf-8")
    (history / f"{date_label}.json").write_text(
        json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    dates = sorted(path.stem for path in root.glob("????-??-??.md"))
    lines = ["# 日报归档", "", "最新一篇：[latest.md](latest.md)", ""]
    for day in reversed(dates):
        lines.append(f"- [{day}]({day}.md)")
    lines.append("")
    (root / "README.md").write_text("\n".join(lines), encoding="utf-8")


def run(cfg: Config, *, use_llm: bool, write: bool, now: datetime | None = None) -> tuple[str, int]:
    now = now or utcnow()
    zone = local_zone(cfg.timezone)
    date_label = now.astimezone(zone).strftime("%Y-%m-%d")
    raw: list[Item] = []
    statuses: list[SourceStatus] = []

    jobs = []
    if cfg.hn_enabled:
        jobs.append(("Hacker News", lambda: collect_hackernews(cfg, now)))
    if cfg.github_enabled:
        jobs.append(("GitHub", lambda: collect_github(cfg, now)))
    if cfg.arxiv_enabled:
        jobs.append(("arXiv", lambda: collect_arxiv(cfg, now)))
    if cfg.rss_enabled and cfg.rss_feeds:
        jobs.append(("RSS", lambda: collect_rss(cfg)))

    for name, fn in jobs:
        try:
            items, error = fn()
        except Exception as exc:  # one source must not kill the brief
            items, error = [], str(exc)
        hours = cfg.paper_lookback_hours if name == "arXiv" else cfg.lookback_hours
        items = [item for item in items if within_window(item, now, hours)]
        raw.extend(items)
        statuses.append(SourceStatus(name, len(items), error))

    news, oss, papers, _fresh, kept, widened = select_items(cfg, raw, now)
    selected = news + oss + papers
    previous = load_previous(Path(cfg.output_dir), date_label)
    previous_weights = (previous or {}).get("topic_weights") if previous else None
    weights = topic_weights(selected)
    trends = trend_rows(weights, previous_weights if previous else None)
    judgement = heuristic_judgement(selected, trends, has_previous=previous is not None)
    if use_llm and selected:
        polished = polish_judgement(judgement, selected, trends)
        if polished:
            judgement = polished
    markdown = render_report(
        cfg,
        now=now,
        news=news,
        oss=oss,
        papers=papers,
        trends=trends,
        statuses=statuses,
        judgement=judgement,
        kept=kept,
        widened=widened,
        has_previous=previous is not None,
    )
    snapshot = {
        "date": date_label,
        "generated_at": now.astimezone(timezone.utc).isoformat(),
        "topic_weights": {key: round(value, 3) for key, value in weights.items()},
        "counts": {"news": len(news), "oss": len(oss), "papers": len(papers), "kept": kept},
        "items": [
            {
                "title": item.title,
                "url": item.url,
                "kind": item.kind,
                "source": item.source,
                "engagement": item.engagement,
            }
            for item in selected
        ],
    }
    if write:
        write_outputs(cfg, date_label, markdown, snapshot)
    failed = bool(statuses) and all(status.error and status.fetched == 0 for status in statuses)
    if not selected and failed:
        return markdown, 1
    return markdown, 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="生成 AI 情报日报")
    parser.add_argument("--config", default="config.yaml")
    parser.add_argument("--no-llm", action="store_true", help="不要调用大模型，只用规则判断")
    parser.add_argument("--dry-run", action="store_true", help="只打印报告，不写文件")
    args = parser.parse_args(argv)
    cfg = load_config(args.config)
    markdown, code = run(cfg, use_llm=not args.no_llm, write=not args.dry_run)
    if args.dry_run:
        print(markdown)
    else:
        print(f"wrote report to {cfg.output_dir} ({len(markdown)} chars)")
    return code


if __name__ == "__main__":
    raise SystemExit(main())
