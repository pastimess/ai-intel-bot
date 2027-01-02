# AI 情报日报 · 2027-01-02

生成时间：2027-01-02 12:35（Asia/Shanghai）  
回溯：新闻和仓库 36 小时，论文近 7 天  
写入：新闻 6 · 开源 8 · 论文 6 · 窗口内去重 82

## 今日判断

过去一个采集窗口写入 20 条信号：新闻 6、开源动态 8、论文 6。热度靠前的主题是 大模型（持平）、推理加速（上升）、开源权重（持平）。传播最广的新闻是「Ask HN: What tools are you using to avoid AI lock in?」，来自 Hacker News。关注列表里最近有推送的是 sgl-project/sglang。论文侧最新的一条是「Silent Influence: How Minimal Inter-Agent Context Shapes LLM Behavior」。今天优先跟进：推理加速、智能体、开发工具。

## 技术趋势

| 主题 | 热度 | 相对上一期 | 在说什么 |
| --- | ---: | --- | --- |
| 大模型 | 23.1 | 持平 | 通用语言模型和厂商模型 |
| 推理加速 | 8.1 | 上升 | 推理服务、加速或 reasoning |
| 开源权重 | 7.4 | 持平 | 可获取的权重或开源实现 |
| 智能体 | 6.5 | 上升 | 工具调用、MCP 或多步代理 |
| 基础设施 | 3.4 | 持平 | GPU、服务化和推理引擎 |
| 多模态 | 2.3 | 持平 | 图像、视频或语音与文本一起出现 |
| 开发工具 | 2.2 | 新出现 | 编程助手和应用框架 |
| 训练与对齐 | 0.5 | 新出现 | 微调、RL 或后训练 |

热度是窗口内的加权提及：越新、互动越高，权重越大。它描述讨论分布，不是预测。

## 领域新闻

### 大模型与智能体

1. **Ask HN: What tools are you using to avoid AI lock in?**  
   Hacker News · 391 分 · 01-01 22:12 · 351 评论  
   If 2026 has taught us anything, it's that AI coding agents have become an irreplaceable critical piece of business infrastructure and that they will only become more important mov…  
   https://news.ycombinator.com/item?id=51147014

2. **Newer Claude seems more willing to implement user tracking**  
   Hacker News 首页 · 279 分 · 01-02 00:38 · 100 评论  
   https://www.lesswrong.com/posts/3YpwxujY8wJmrtRgo/newer-claude-seems-more-willing-to-implement-user-tracking

3. **2026 in LLMs: The year of tools in a loop**  
   Hacker News · 99 分 · 01-02 09:14 · 40 评论  
   https://simonwillison.net/2027/Jan/1/2026-in-llms/

4. **Ask HN: What explains Anthropic's recent string of unpopular decisions?**  
   Hacker News · 156 分 · 01-01 07:58 · 144 评论  
   Over the past month, many Anthropic decisions have completely changed how I see the company: - An Anthropic RL researcher wrote in a since-deleted personal post that "Claude shoul…  
   https://news.ycombinator.com/item?id=51140488

5. **Grok 5 and River-1-Base**  
   Simon Willison · 01-01 07:33  
   It's the last day of 2026 and two separate labs are rushing out one last model. SpaceX Super Intelligence (they embraced the "SI" embarrassment by renaming from SpaceXSI earlier t…  
   https://simonwillison.net/2026/Dec/31/grok-5-river-1/

### 开源基础设施

1. **unkernel**  
   Simon Willison · 01-01 07:47  
   unkernel unkernel describes itself as "a real Linux kernel, compiled to WebAssembly". It's a new project from Pooya Parsa , who has serious open source credentials as maintainer/c…  
   https://simonwillison.net/2026/Dec/31/unkernel/

## 开源项目更新

1. **sgl-project/sglang** · ★ 40.4k · Python · 关注列表  
   最近推送 01-02 12:27  
   SGLang is a high-performance serving framework for large language models and multimodal models.  
   https://github.com/sgl-project/sglang

2. **ggml-org/llama.cpp** · ★ 141.6k · C++ · 关注列表  
   最近推送 01-02 12:16  
   LLM inference in C/C++  
   https://github.com/ggml-org/llama.cpp

3. **ollama/ollama** · ★ 192.2k · Go · 关注列表  
   最近推送 01-02 10:51  
   Get up and running with Inkling, Kimi, GLM, MiniMax, DeepSeek, gpt-oss, Qwen, Gemma and other models.  
   https://github.com/ollama/ollama

4. **vllm-project/vllm** · ★ 100k · Python · 关注列表  
   最近推送 01-02 10:10  
   A high-throughput and memory-efficient inference and serving engine for LLMs  
   https://github.com/vllm-project/vllm

5. **huggingface/transformers** · ★ 170.6k · Python · 关注列表  
   最近推送 01-02 06:52  
   🤗 Transformers: the model-definition framework for state-of-the-art machine learning models in text, vision, audio, and multimodal models, for both inference and training.  
   https://github.com/huggingface/transformers

6. **Ebony-Vinyl/dsh-our-free-model** · ★ 104.2k · JavaScript  
   最近推送 01-02 12:35  
   无需其它操作，安装即可免费使用kimi k3.1pro，deepseek v4.1 flash等前沿模型，完全免费不限量，本地 AI 路由网关 + Agent 客户端接管：复用各家客户端登录态，一键为你设备本地的agent接入 170+ 家模型额度，统一 OpenAI / Anthropic / 接口，多账号路由、签到、余额与请求报表统一管理，长期记忆，智…  
   https://github.com/Ebony-Vinyl/dsh-our-free-model

7. **BitterSecurity/Decepticon** · ★ 34.4k · Python  
   最近推送 01-02 12:34  
   Autonomous Hacking Agent for Red Team  
   https://github.com/BitterSecurity/Decepticon

8. **CopilotKit/OpenBot** · ★ 17.2k · TypeScript  
   最近推送 01-02 12:34  
   The open, self-hostable alternative to closed AI bots. Production-ready, fully customizable, and plugs into every stack: any agent, any model, any tool.  
   https://github.com/CopilotKit/OpenBot

## 论文与研究

1. **Silent Influence: How Minimal Inter-Agent Context Shapes LLM Behavior**  
   arXiv · 01-01 02:57  
   Language models are increasingly deployed as agents that interact with other agents, raising the possibility that information from prior interactions may shape subsequent behavior. We investigate whether a minimal amount of inter-agent con…  
   https://arxiv.org/abs/2612.51184v1

2. **Sapience: A Hybrid Architecture for Long-Context Reasoning and Continual Learning**  
   arXiv · 01-01 02:45  
   Frontier models meet long inputs by widening the context window. Complementary learning systems theory predicts that a transformer alone is incomplete: like a neocortex without a hippocampus, one substrate cannot serve both fast episodic r…  
   https://arxiv.org/abs/2612.51130v1

3. **Understanding State Tracking in Multimodal LLMs: A Study of Final-State Sufficiency in Graph Reasoning**  
   arXiv · 01-01 02:41  
   State tracking asks a model to answer questions about the state that a sequence of updates produces. A multimodal large language model can answer such a question correctly under two orders of the same updates even when the relative likelih…  
   https://arxiv.org/abs/2612.51117v1

4. **Modeling Longitudinal Patient States with an EHR World Model**  
   arXiv · 01-01 02:39  
   Medical world models offer a framework for representing evolving patient states and anticipating future clinical outcomes. Longitudinal electronic health records (EHRs) provide a rich foundation for this goal, but their long, irregular eve…  
   https://arxiv.org/abs/2612.51114v1

5. **Forgetting Is the Easy Part: What Continual Learning Actually Requires, from Corrections to Shared Memory**  
   arXiv · 01-01 02:36  
   A deployed language model stays fixed, whereas the libraries and facts it was trained on continue to change. We ask what continued training from a store of versioned facts must contain for a model to retain prior knowledge, to learn that a…  
   https://arxiv.org/abs/2612.51103v1

6. **Scaffolding Compression, Not Latent Composition: Controlled GRPO Token Squeezing on a Variable-Loop Transformer**  
   arXiv · 01-01 02:32  
   Variable-loop transformers spend test-time compute vertically by repeating a recurrent layer block L times per token, rather than horizontally via longer Chain-of-Thought (CoT) traces. One might expect length-penalized reinforcement learni…  
   https://arxiv.org/abs/2612.51096v1

## 今天值得点开

- 新闻热度最高：[Ask HN: What tools are you using to avoid AI lock in?](https://news.ycombinator.com/item?id=51147014)
- 仓库有新提交：[sgl-project/sglang](https://github.com/sgl-project/sglang)
- 最新预印本：[Silent Influence: How Minimal Inter-Agent Context Shapes LLM Behavior](https://arxiv.org/abs/2612.51184v1)

## 采集状态

| 来源 | 窗口内 | 状态 |
| --- | ---: | --- |
| Hacker News | 5 | 正常 |
| GitHub | 50 | 正常 |
| arXiv | 20 | 正常 |
| RSS | 24 | 正常 |

标题保留原文，避免改写造成事实漂移。领域和关键词在 `config.yaml`。
