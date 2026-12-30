from __future__ import annotations

from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from intelbot.analyze import heuristic_judgement
from intelbot.config import Config, Domain
from intelbot.models import Item, SourceStatus
from intelbot.util import clip


def local_zone(name: str):
    try:
        return ZoneInfo(name)
    except Exception:
        return timezone.utc


def render_report(
    cfg: Config,
    *,
    now: datetime,
    news: list[Item],
    oss: list[Item],
    papers: list[Item],
    trends: list[dict],
    statuses: list[SourceStatus],
    judgement: str,
    kept: int,
    widened: bool,
    has_previous: bool,
) -> str:
    zone = local_zone(cfg.timezone)
    local_now = now.astimezone(zone)
    date_label = local_now.strftime("%Y-%m-%d")
    clock = local_now.strftime("%Y-%m-%d %H:%M")
    selected = news + oss + papers
    if not judgement:
        judgement = heuristic_judgement(selected, trends, has_previous=has_previous)

    paper_days = max(1, round(cfg.paper_lookback_hours / 24))
    lines = [
        f"# AI 情报日报 · {date_label}",
        "",
        f"生成时间：{clock}（{cfg.timezone}）  ",
        f"回溯：新闻和仓库 {cfg.lookback_hours} 小时，论文近 {paper_days} 天  ",
        f"写入：新闻 {len(news)} · 开源 {len(oss)} · 论文 {len(papers)} · 窗口内去重 {kept}",
        "",
        "## 今日判断",
        "",
        judgement,
        "",
    ]
    if widened:
        lines.extend(
            [
                "关键词命中偏少，本篇保留了一部分未命中领域词、但来源热度高的条目。",
                "",
            ]
        )
    lines.extend(["## 技术趋势", ""])
    if trends:
        lines.extend(
            [
                "| 主题 | 热度 | 相对上一期 | 在说什么 |",
                "| --- | ---: | --- | --- |",
            ]
        )
        for row in trends:
            lines.append(
                f"| {row['topic']} | {row['weight']} | {row['change']} | {row['note']} |"
            )
        lines.extend(
            [
                "",
                "热度是窗口内的加权提及：越新、互动越高，权重越大。它描述讨论分布，不是预测。",
                "",
            ]
        )
    else:
        lines.extend(["这一窗里没有形成稳定主题。", ""])

    lines.extend(["## 领域新闻", ""])
    lines.extend(_news_sections(cfg.domains, news, zone))
    lines.extend(["## 开源项目更新", ""])
    lines.extend(_oss_section(oss, zone))
    lines.extend(["## 论文与研究", ""])
    lines.extend(_paper_section(papers, zone))
    lines.extend(["## 今天值得点开", ""])
    lines.extend(_follow_section(news, oss, papers))
    lines.extend(["## 采集状态", ""])
    lines.extend(
        [
            "| 来源 | 窗口内 | 状态 |",
            "| --- | ---: | --- |",
        ]
    )
    for status in statuses:
        state = status.error or "正常"
        lines.append(f"| {status.name} | {status.fetched} | {state} |")
    lines.extend(
        [
            "",
            "标题保留原文，避免改写造成事实漂移。领域和关键词在 `config.yaml`。",
            "",
        ]
    )
    return "\n".join(lines)


def _news_sections(domains: list[Domain], news: list[Item], zone) -> list[str]:
    if not news:
        return ["这一窗没有够格的新闻。", ""]
    buckets: dict[str, list[Item]] = {domain.id: [] for domain in domains}
    other: list[Item] = []
    for item in news:
        placed = False
        for domain in domains:
            if domain.id in item.domain_ids:
                buckets[domain.id].append(item)
                placed = True
                break
        if not placed:
            other.append(item)
    lines: list[str] = []
    for domain in domains:
        rows = buckets[domain.id]
        if not rows:
            continue
        lines.extend([f"### {domain.name}", ""])
        lines.extend(_news_items(rows, zone))
    if other:
        lines.extend(["### 其他高热条目", ""])
        lines.extend(_news_items(other, zone))
    return lines


def _news_items(items: list[Item], zone) -> list[str]:
    lines: list[str] = []
    for index, item in enumerate(items, start=1):
        when = _fmt_time(item.published, zone)
        points = int(item.engagement) if item.engagement > 1 else None
        heat = f"{points} 分 · " if points else ""
        comments = item.meta.get("comments")
        comment_bit = f" · {comments} 评论" if comments else ""
        lines.append(f"{index}. **{item.title}**  ")
        lines.append(f"   {item.source} · {heat}{when}{comment_bit}  ")
        if item.summary:
            lines.append(f"   {clip(item.summary, 180)}  ")
        lines.append(f"   {item.url}")
        lines.append("")
    return lines


def _oss_section(items: list[Item], zone) -> list[str]:
    if not items:
        return ["关注的仓库在这个窗口里没有新推送，搜索也没有命中。", ""]
    lines: list[str] = []
    for index, item in enumerate(items, start=1):
        stars = _fmt_stars(item.meta.get("stars", item.engagement))
        language = item.meta.get("language") or "未知语言"
        watched = " · 关注列表" if item.meta.get("watched") else ""
        lines.append(f"{index}. **{item.title}** · ★ {stars} · {language}{watched}  ")
        lines.append(f"   最近推送 {_fmt_time(item.published, zone)}  ")
        if item.summary:
            lines.append(f"   {clip(item.summary, 180)}  ")
        lines.append(f"   {item.url}")
        lines.append("")
    return lines


def _paper_section(items: list[Item], zone) -> list[str]:
    if not items:
        return ["这一窗没有命中领域的新预印本。", ""]
    lines: list[str] = []
    for index, item in enumerate(items, start=1):
        lines.append(f"{index}. **{item.title}**  ")
        lines.append(f"   {item.source} · {_fmt_time(item.published, zone)}  ")
        if item.summary:
            lines.append(f"   {clip(item.summary, 240)}  ")
        lines.append(f"   {item.url}")
        lines.append("")
    return lines


def _follow_section(news: list[Item], oss: list[Item], papers: list[Item]) -> list[str]:
    picks: list[tuple[str, Item]] = []
    if news:
        picks.append(("新闻热度最高", max(news, key=lambda item: item.engagement)))
    if oss:
        watched = [item for item in oss if item.meta.get("watched")]
        picks.append(("仓库有新提交", watched[0] if watched else oss[0]))
    if papers:
        picks.append(("最新预印本", papers[0]))
    if not picks:
        return ["今天没有足够信号。", ""]
    lines = []
    for reason, item in picks:
        lines.append(f"- {reason}：[{item.title}]({item.url})")
    lines.append("")
    return lines


def _fmt_time(value: datetime | None, zone) -> str:
    if value is None:
        return "时间不详"
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.astimezone(zone).strftime("%m-%d %H:%M")


def _fmt_stars(value) -> str:
    number = int(value or 0)
    if number >= 1000:
        text = f"{number / 1000:.1f}k"
        return text.replace(".0k", "k")
    return str(number)
