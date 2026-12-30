from __future__ import annotations

import xml.etree.ElementTree as ET
import re
from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode

from intelbot.config import Config
from intelbot.http_client import HttpError, request_json, request_text
from intelbot.models import Item
from intelbot.util import parse_dt, strip_html


def collect_hackernews(cfg: Config, now: datetime) -> tuple[list[Item], str | None]:
    since = int((now - timedelta(hours=cfg.lookback_hours)).timestamp())
    items: list[Item] = []
    errors: list[str] = []
    for query in cfg.hn_queries:
        url = "https://hn.algolia.com/api/v1/search?" + urlencode(
            {
                "query": query,
                "tags": "story",
                "hitsPerPage": 30,
                "numericFilters": f"created_at_i>{since},points>{cfg.hn_min_points}",
            }
        )
        try:
            payload = request_json(url, timeout=20)
        except HttpError as exc:
            errors.append(str(exc))
            continue
        for hit in payload.get("hits") or []:
            title = (hit.get("title") or "").strip()
            if not title:
                continue
            object_id = hit.get("objectID")
            link = hit.get("url") or f"https://news.ycombinator.com/item?id={object_id}"
            created = hit.get("created_at_i")
            published = datetime.fromtimestamp(int(created), tz=timezone.utc) if created else None
            points = float(hit.get("points") or 0)
            items.append(
                Item(
                    title=title,
                    url=link,
                    source="Hacker News",
                    kind="news",
                    summary=strip_html(hit.get("story_text") or "")[:400],
                    published=published,
                    engagement=points,
                    meta={"points": points, "comments": int(hit.get("num_comments") or 0)},
                )
            )
    return items, _join(errors, items)


def collect_github(cfg: Config, now: datetime) -> tuple[list[Item], str | None]:
    since = (now - timedelta(hours=cfg.lookback_hours)).date().isoformat()
    items: list[Item] = []
    errors: list[str] = []
    for query in cfg.github_queries:
        rendered = query.replace("{since}", since)
        url = "https://api.github.com/search/repositories?" + urlencode(
            {"q": rendered, "sort": "updated", "order": "desc", "per_page": 12}
        )
        try:
            payload = request_json(url, timeout=20)
        except HttpError as exc:
            errors.append(str(exc))
            continue
        for repo in payload.get("items") or []:
            items.append(_repo_item(repo, watched=False))
    for full_name in cfg.github_watch:
        url = f"https://api.github.com/repos/{full_name}"
        try:
            repo = request_json(url, timeout=20)
        except HttpError as exc:
            if exc.status == 404:
                errors.append(f"{full_name} 不存在")
            else:
                errors.append(str(exc))
            continue
        items.append(_repo_item(repo, watched=True))
    return items, _join(errors, items)


def _repo_item(repo: dict, *, watched: bool) -> Item:
    description = (repo.get("description") or "").strip()
    topics = repo.get("topics") or []
    return Item(
        title=repo.get("full_name") or "",
        url=repo.get("html_url") or "",
        source="GitHub 关注" if watched else "GitHub",
        kind="oss",
        summary=description,
        published=parse_dt(repo.get("pushed_at")),
        engagement=float(repo.get("stargazers_count") or 0),
        meta={
            "stars": int(repo.get("stargazers_count") or 0),
            "language": repo.get("language") or "",
            "forks": int(repo.get("forks_count") or 0),
            "topics": topics,
            "watched": watched,
        },
    )


def collect_arxiv(cfg: Config, now: datetime) -> tuple[list[Item], str | None]:
    del now
    if not cfg.arxiv_query:
        return [], "未配置 arXiv 查询"
    url = "https://export.arxiv.org/api/query?" + urlencode(
        {
            "search_query": cfg.arxiv_query,
            "start": 0,
            "max_results": 20,
            "sortBy": "submittedDate",
            "sortOrder": "descending",
        }
    )
    try:
        xml_text = request_text(url, timeout=35)
        return parse_feed(xml_text, "arXiv", kind="paper"), None
    except (HttpError, ET.ParseError) as exc:
        return [], str(exc)


def collect_rss(cfg: Config) -> tuple[list[Item], str | None]:
    items: list[Item] = []
    errors: list[str] = []
    for feed in cfg.rss_feeds:
        try:
            xml_text = request_text(feed.url, timeout=20)
            items.extend(_prepare_rss_item(entry) for entry in parse_feed(xml_text, feed.name, kind="news"))
        except (HttpError, ET.ParseError) as exc:
            errors.append(f"{feed.name}: {exc}")
    return items, _join(errors, items)


def _prepare_rss_item(item: Item) -> Item:
    text = item.summary or ""
    points = re.search(r"Points:\s*(\d+)", text)
    comments = re.search(r"#\s*Comments:\s*(\d+)", text)
    if points or "Article URL:" in text or "Comments URL:" in text:
        article = re.search(r"Article URL:\s*(\S+)", text)
        comments_url = re.search(r"Comments URL:\s*(\S+)", text)
        if article and comments_url and any(host in article.group(1) for host in ("twitter.com", "x.com", "nitter.")):
            item.url = comments_url.group(1)
        if points:
            item.engagement = float(points.group(1))
            item.meta["points"] = int(points.group(1))
        if comments:
            item.meta["comments"] = int(comments.group(1))
        item.summary = ""
    return item


def parse_feed(xml_text: str, source: str, *, kind: str) -> list[Item]:
    root = ET.fromstring(xml_text)
    if _local(root.tag) == "feed" or root.tag.endswith("feed"):
        return [_atom_entry(entry, source, kind) for entry in _children(root, "entry")]
    channel = root.find("channel")
    if channel is None:
        return []
    return [_rss_item(node, source, kind) for node in channel.findall("item")]


def _atom_entry(entry: ET.Element, source: str, kind: str) -> Item:
    title = _collapse(_child_text(entry, "title"))
    summary = _collapse(_child_text(entry, "summary"))
    summary = strip_html(summary)
    published = parse_dt(_child_text(entry, "published") or _child_text(entry, "updated"))
    link = ""
    for node in _children(entry, "link"):
        href = node.attrib.get("href") or ""
        rel = node.attrib.get("rel") or "alternate"
        if href and rel == "alternate":
            link = href
            break
        if href and not link:
            link = href
    arxiv_id = ""
    ident = _child_text(entry, "id")
    if "arxiv.org" in ident:
        arxiv_id = ident.rsplit("/", 1)[-1]
        if not link:
            link = f"https://arxiv.org/abs/{arxiv_id}"
    return Item(
        title=title,
        url=link or ident,
        source=source,
        kind=kind,
        summary=summary[:700],
        published=published,
        engagement=1.0,
        meta={"arxiv_id": arxiv_id} if arxiv_id else {},
    )


def _rss_item(node: ET.Element, source: str, kind: str) -> Item:
    title = _collapse(_direct_text(node, "title"))
    link = _direct_text(node, "link").strip()
    summary = strip_html(_direct_text(node, "description"))[:400]
    published = parse_dt(_direct_text(node, "pubDate") or _direct_text(node, "date"))
    return Item(
        title=title,
        url=link,
        source=source,
        kind=kind,
        summary=summary,
        published=published,
        engagement=1.0,
    )


def _direct_text(node: ET.Element, name: str) -> str:
    child = node.find(name)
    if child is None:
        return ""
    return "".join(child.itertext())


def _children(node: ET.Element, name: str) -> list[ET.Element]:
    return [child for child in list(node) if _local(child.tag) == name]


def _child_text(node: ET.Element, name: str) -> str:
    for child in _children(node, name):
        return "".join(child.itertext())
    return ""


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _collapse(text: str) -> str:
    return " ".join(text.split())


def _join(errors: list[str], items: list[Item]) -> str | None:
    if not errors:
        return None
    if items:
        return "部分失败：" + "；".join(errors[:3])
    return "；".join(errors[:3])
