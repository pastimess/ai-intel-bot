from __future__ import annotations

import tempfile
import unittest
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from pathlib import Path

from intelbot.analyze import (
    dedupe,
    heuristic_judgement,
    normalize_url,
    similar_title,
    trend_rows,
    within_window,
)
from intelbot.collectors import parse_feed
from intelbot.config import load_config
from intelbot.models import Item
from intelbot.pipeline import select_items, write_outputs
from intelbot.report import render_report
from intelbot.util import contains_keyword as util_contains
from intelbot.util import parse_dt


NOW = datetime(2026, 12, 28, 0, 0, tzinfo=timezone.utc)


def item(**kwargs) -> Item:
    base = dict(
        title="A new LLM agent",
        url="https://example.com/a",
        source="Test",
        kind="news",
        summary="agentic tool calling for llm",
        published=NOW - timedelta(hours=2),
        engagement=100,
    )
    base.update(kwargs)
    return Item(**base)


class AnalyzeTests(unittest.TestCase):
    def test_keyword_boundaries(self):
        self.assertFalse(util_contains("fragile storage", "rag"))
        self.assertTrue(util_contains("a rag pipeline", "rag"))
        self.assertTrue(util_contains("这是大模型发布", "大模型"))
        self.assertTrue(util_contains("Can AI Agents plan", "ai agent"))
        self.assertTrue(util_contains("language models", "language model"))
        self.assertFalse(util_contains("chatgpt launch", "gpt"))
        self.assertTrue(util_contains("open source weights", "open source"))

    def test_url_and_title_dedupe(self):
        self.assertEqual(
            normalize_url("http://www.Example.com/a/?utm_source=hn&ref=1"),
            "https://example.com/a",
        )
        rows = dedupe(
            [
                item(url="https://example.com/a?utm_source=x"),
                item(url="https://www.example.com/a/"),
                item(title="a new llm agent", url="https://example.com/b"),
                item(title="Completely different paper", url="https://example.com/c", kind="paper"),
            ]
        )
        self.assertEqual(len(rows), 2)
        self.assertTrue(similar_title("A new LLM agent", "a new llm agent"))
        self.assertFalse(similar_title("A new LLM agent", "Quarterly earnings call"))

    def test_window(self):
        self.assertTrue(within_window(item(), NOW, 36))
        self.assertFalse(within_window(item(published=NOW - timedelta(hours=40)), NOW, 36))
        self.assertFalse(within_window(item(published=None), NOW, 36))

    def test_trends_without_history(self):
        rows = trend_rows({"大模型": 4.2, "智能体": 0.2}, None)
        self.assertEqual(rows[0]["change"], "本期")
        self.assertEqual(len(rows), 1)
        text = heuristic_judgement([item()], rows, has_previous=False)
        self.assertIn("第一份", text)

    def test_trends_delta(self):
        rows = trend_rows({"智能体": 8, "大模型": 2}, {"智能体": 4, "大模型": 3})
        changes = {row["topic"]: row["change"] for row in rows}
        self.assertEqual(changes["智能体"], "上升")
        self.assertEqual(changes["大模型"], "回落")


class FeedTests(unittest.TestCase):
    def test_rss_and_atom(self):
        rss = """<?xml version="1.0"?>
        <rss version="2.0"><channel>
          <item>
            <title>LLM <b>release</b></title>
            <link>https://example.com/post</link>
            <pubDate>Sat, 27 Dec 2026 12:00:00 GMT</pubDate>
            <description><p>Hello &amp; world</p></description>
          </item>
        </channel></rss>"""
        parsed = parse_feed(rss, "Feed", kind="news")
        self.assertEqual(parsed[0].title, "LLM release")
        self.assertEqual(parsed[0].url, "https://example.com/post")
        self.assertIsNotNone(parse_dt("2026-12-27T12:00:00Z"))
        self.assertIn("Hello", parsed[0].summary)

        atom = """<?xml version="1.0"?>
        <feed xmlns="http://www.w3.org/2005/Atom">
          <entry>
            <title>Agent paper</title>
            <id>http://arxiv.org/abs/1234.5678</id>
            <published>2026-12-27T00:00:00Z</published>
            <summary>We study agents.</summary>
            <link rel="alternate" href="https://arxiv.org/abs/1234.5678"/>
          </entry>
        </feed>"""
        papers = parse_feed(atom, "arXiv", kind="paper")
        self.assertEqual(papers[0].kind, "paper")
        self.assertEqual(papers[0].url, "https://arxiv.org/abs/1234.5678")
        ET.fromstring(atom)


class ReportTests(unittest.TestCase):
    def test_config_and_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "config.yaml"
            path.write_text(
                """
timezone: Asia/Shanghai
lookback_hours: 36
output_dir: reports
domains:
  - id: llm
    name: 大模型与智能体
    keywords: [llm, agentic, 大模型]
limits:
  news: 5
  oss: 3
  papers: 2
sources:
  hackernews:
    enabled: false
  github:
    enabled: false
  arxiv:
    enabled: false
  rss:
    enabled: false
""",
                encoding="utf-8",
            )
            cfg = load_config(path)
            news = [
                item(
                    title="Agentic LLM stack",
                    summary="agentic llm release",
                    url="https://news.example/1",
                    engagement=320,
                    meta={"comments": 40},
                )
            ]
            oss = [
                item(
                    title="vllm-project/vllm",
                    url="https://github.com/vllm-project/vllm",
                    kind="oss",
                    source="GitHub 关注",
                    summary="inference engine",
                    engagement=40000,
                    meta={"stars": 40000, "language": "Python", "watched": True},
                )
            ]
            papers = [
                item(
                    title="Agents that plan",
                    url="https://arxiv.org/abs/1",
                    kind="paper",
                    source="arXiv",
                    summary="A paper about agents and language models.",
                    engagement=1,
                )
            ]
            selected_news, selected_oss, selected_papers, _fresh, kept, widened = select_items(
                cfg, news + oss + papers, NOW
            )
            self.assertEqual(len(selected_news), 1)
            self.assertIn("llm", selected_news[0].domain_ids)
            self.assertTrue(selected_oss[0].meta.get("watched"))
            markdown = render_report(
                cfg,
                now=NOW,
                news=selected_news,
                oss=selected_oss,
                papers=selected_papers,
                trends=[{"topic": "大模型", "weight": 3.0, "change": "本期", "note": "模型"}],
                statuses=[],
                judgement="今天的信号集中在智能体。",
                kept=kept,
                widened=widened,
                has_previous=False,
            )
            for heading in ("今日判断", "技术趋势", "领域新闻", "开源项目更新", "论文与研究"):
                self.assertIn(heading, markdown)
            self.assertIn("vllm-project/vllm", markdown)
            cfg.output_dir = str(Path(tmp) / "reports")
            write_outputs(
                cfg,
                "2026-12-28",
                markdown,
                {"date": "2026-12-28", "topic_weights": {"大模型": 3}, "items": []},
            )
            self.assertTrue((Path(cfg.output_dir) / "latest.md").exists())
            self.assertIn("2026-12-28", (Path(cfg.output_dir) / "README.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
