# AI 情报收集 Bot

自动追踪你指定的领域，收集公开新闻和开源项目更新，算出这一窗里的技术热度，并写成一份中文日报。

默认盯着三块：

- 大模型与智能体
- 开源基础设施
- AI 产品

不配密钥也能跑。规则负责筛选、去重和趋势；只有当你自己提供大模型接口时，才会把「今日判断」改写成一段编辑摘要。

## 每天怎么更新

GitHub Actions 在北京时间 08:00 跑一次（`0 0 * * *` UTC），把报告提交回这个仓库：

- 当天全文：[reports/latest.md](reports/latest.md)
- 按日期归档：`reports/YYYY-MM-DD.md`
- 用来对比下一期的快照：`reports/history/`

也可以在 Actions 页手动跑 **daily-intel**。仓库需要打开 Actions，第一次如果按钮是灰的，进 Actions 页点启用。

## 改追踪领域

编辑 [config.yaml](config.yaml)。

- `domains`：领域名和关键词。英文短词按整词匹配，`rag` 不会命中 `fragile`。
- `lookback_hours`：新闻和仓库回溯多少小时，默认 36。
- `paper_lookback_hours`：论文回溯，默认 168（7 天）。预印本按天发布，只看 36 小时经常是空的。
- `sources.github.watch`：这些仓库只要在窗口内有推送，就会进日报。
- `sources.github.queries`：`{since}` 会换成窗口起始日期。
- `limits`：新闻、仓库、论文各留几条。

## 报告里有什么

1. **今日判断**：这一窗的数量、最热主题、传播最广的新闻和仓库。
2. **技术趋势**：主题热度。有了上一期快照之后，会标出上升、回落或新出现。
3. **领域新闻**：Hacker News、OpenAI News、Simon Willison。
4. **开源项目更新**：GitHub 搜索，加上关注列表。
5. **论文与研究**：arXiv 上 cs.CL / cs.AI / cs.LG 的新预印本。
6. **采集状态**：某个源失败时，其余源照常出报。

标题保留原文。热度是窗口内的加权提及，不是预测。

## 可选：用大模型写判断

仓库 Settings → Secrets → Actions，加上：

| Secret | 作用 |
| --- | --- |
| `INTEL_LLM_API_KEY` | 接口密钥 |
| `INTEL_LLM_BASE_URL` | 兼容 OpenAI 的地址，例如 `https://api.openai.com/v1`、`https://api.x.ai/v1` |
| `INTEL_LLM_MODEL` | 模型名 |

不填这三项时，日报仍会生成，只是「今日判断」用规则写。模型被要求只根据已采集的标题下结论，不补材料里没有的数字。

## 本地运行

```bash
pip install -r requirements.txt
python -m intelbot
python -m intelbot --no-llm
python -m intelbot --dry-run
```

`GITHUB_TOKEN` 或 `GH_TOKEN` 会提高 GitHub API 限额。没有它，公开接口也够每天跑一轮。

```bash
python -m unittest discover -s tests -v
```

## 来源与边界

只用公开接口：Hacker News Algolia、GitHub Search、arXiv API、公开 RSS。不登录、不抓私有数据。一个源超时或 404 不会让整份日报失败。

## 相关项目

- [adaptionlabs-free-credits](https://github.com/pastimess/adaptionlabs-free-credits)：Adaption Labs 平台介绍——训练自己的模型 + 一个 API 调用 DeepSeek/GLM/Qwen 等多个大模型，新账号 1,000 credits、邀请注册再 +250。中英双文。
