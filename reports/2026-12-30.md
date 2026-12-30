# AI 情报日报 · 2026-12-30

生成时间：2026-12-30 14:27（Asia/Shanghai）  
回溯：新闻和仓库 36 小时，论文近 7 天  
写入：新闻 10 · 开源 8 · 论文 6 · 窗口内去重 88

## 今日判断

过去一个采集窗口写入 24 条信号：新闻 10、开源动态 8、论文 6。热度靠前的主题是 大模型（上升）、推理加速（上升）、开源权重（回落）。传播最广的新闻是「Marlin-4B, 2.6 GB model beating Mistral 24B and Gemma 12B at 115T/s」，来自 Hacker News 首页。关注列表里最近有推送的是 sgl-project/sglang。论文侧最新的一条是「Toner: Improving Muon and AdamW with Input Geometry」。今天优先跟进：大模型、推理加速、基础设施。

## 技术趋势

| 主题 | 热度 | 相对上一期 | 在说什么 |
| --- | ---: | --- | --- |
| 大模型 | 35.2 | 上升 | 通用语言模型和厂商模型 |
| 推理加速 | 6.9 | 上升 | 推理服务、加速或 reasoning |
| 开源权重 | 5.1 | 回落 | 可获取的权重或开源实现 |
| 基础设施 | 4.8 | 上升 | GPU、服务化和推理引擎 |
| 智能体 | 3.8 | 回落 | 工具调用、MCP 或多步代理 |
| 多模态 | 3.0 | 持平 | 图像、视频或语音与文本一起出现 |
| 开发工具 | 1.4 | 新出现 | 编程助手和应用框架 |

热度是窗口内的加权提及：越新、互动越高，权重越大。它描述讨论分布，不是预测。

## 领域新闻

### 大模型与智能体

1. **Marlin-4B, 2.6 GB model beating Mistral 24B and Gemma 12B at 115T/s**  
   Hacker News 首页 · 494 分 · 12-29 23:45 · 123 评论  
   https://github.com/simeronAI/marlin

2. **Small, quirky, needy: building language models from scratch [video]**  
   Hacker News 首页 · 254 分 · 12-30 00:30 · 32 评论  
   https://media.ccc.de/v/40c3-3594-small-quirky-needy-building-language-models-from-scratch

3. **ChatGPT is not your friend**  
   Hacker News 首页 · 156 分 · 12-30 09:09 · 173 评论  
   http://schwitzsplinters.blogspot.com/2026/05/chatgpt-is-not-your-friend-guest-post.html

4. **Claude Opus 5.6 silently sabotaged project over its own ethical judgments**  
   Hacker News 首页 · 72 分 · 12-30 12:39 · 28 评论  
   https://news.ycombinator.com/item?id=51114459

5. **Ask HN: With cheap cracked LLMs – will jailbreaking "freemium" services bloom?**  
   Hacker News · 73 分 · 12-29 22:28 · 63 评论  
   with jailbroken OWM becoming easily available (e.g. https://openuncensored.com/ ) sound like an easy thing to decompile & cricumvent ads on e.g. Spotify / Youtube / others. One ca…  
   https://news.ycombinator.com/item?id=51104172

6. **Tell HN: I am still not convinced**  
   Hacker News · 302 分 · 12-29 03:28 · 263 评论  
   I still don't think AI code output is that great. I don't think that humans can reason about all the code LLMs output. And I don't think that not knowing your codebase in any stro…  
   https://news.ycombinator.com/item?id=51092820

7. **Niels Provos on bcrypt, honeypots, AI agents, and imagining how things go wrong**  
   Hacker News · 44 分 · 12-30 00:35  
   https://blog.github.com/security/niels-provos-on-bcrypt-honeypots-ai-agents-and-imagining-how-things-go-wrong/

8. **Jarvis**  
   Simon Willison · 12-30 09:28  
   Using OpenAI's Skydive to voice control Bambu Studio on my Mac, describing a simple 3D object out loud which it then models and sends to the printer , is the most Tony Stark Jarvi…  
   https://simonwillison.net/2026/Dec/30/jarvis/

9. **Quoting Amos Wenger**  
   Simon Willison · 12-30 09:19  
   I did enjoy writing code by hand, just like I enjoyed arguing over the merits of zero-based indexing over one-based indexing, in my twenties. Your mileage may vary: you’re entitle…  
   https://simonwillison.net/2026/Dec/30/amos-wenger/

10. **Datasette video advent calendar retrospective**  
   Simon Willison · 12-30 04:24  
   From December 1st to 25th I published a short daily video illustrating one of the features that we added to the Datasette ecosystem of tools over the course of 2026. I recorded 22…  
   https://simonwillison.net/2026/Dec/29/advent-calendar-retrospective/

## 开源项目更新

1. **sgl-project/sglang** · ★ 40.3k · Python · 关注列表  
   最近推送 12-30 14:23  
   SGLang is a high-performance serving framework for large language models and multimodal models.  
   https://github.com/sgl-project/sglang

2. **vllm-project/vllm** · ★ 99.9k · Python · 关注列表  
   最近推送 12-30 14:21  
   A high-throughput and memory-efficient inference and serving engine for LLMs  
   https://github.com/vllm-project/vllm

3. **ggml-org/llama.cpp** · ★ 141.2k · C++ · 关注列表  
   最近推送 12-30 13:51  
   LLM inference in C/C++  
   https://github.com/ggml-org/llama.cpp

4. **ollama/ollama** · ★ 191.9k · Go · 关注列表  
   最近推送 12-30 13:04  
   Get up and running with Inkling, Kimi, GLM, MiniMax, DeepSeek, gpt-oss, Qwen, Gemma and other models.  
   https://github.com/ollama/ollama

5. **huggingface/transformers** · ★ 170.5k · Python · 关注列表  
   最近推送 12-30 06:54  
   🤗 Transformers: the model-definition framework for state-of-the-art machine learning models in text, vision, audio, and multimodal models, for both inference and training.  
   https://github.com/huggingface/transformers

6. **ModelCloud/GPTQModel** · ★ 1.3k · Python  
   最近推送 12-30 14:27  
   LLM model quantization (compression) toolkit with HW acceleration support for Nvidia CUDA, AMD ROCm, Intel XPU, Tenstorrent, Huawei Ascent NPU, and Intel/AMD/Apple CPU via HF, vLL…  
   https://github.com/ModelCloud/GPTQModel

7. **flyhero/antumi** · ★ 1.6k · TypeScript  
   最近推送 12-30 14:27  
   多Agent工作台，额度看得见、用完不断档、多个Agent相互协作，多任务并行开发。| Multi-agent workbench for Claude Code, Codex, Cursor and more. See your quota, keep working when it runs out, run tasks in parallel, le…  
   https://github.com/flyhero/antumi

8. **stablyai/orca** · ★ 223.9k · TypeScript  
   最近推送 12-30 14:26  
   Orca lets you run a fleet of bots with your own subscription (e.g. Claude Code, Grok, Agy, Codex). Available on desktop, mobile and remote runtime.  
   https://github.com/stablyai/orca

## 论文与研究

1. **Toner: Improving Muon and AdamW with Input Geometry**  
   arXiv · 12-30 02:55  
   In transformers, layer inputs are strongly anisotropic: they have much larger components along a few directions than along the rest. Yet standard pretraining optimizers such as Muon and AdamW do not explicitly account for this input geomet…  
   https://arxiv.org/abs/2612.47176v1

2. **WoRV-0: Native Robot Control with Memory and Reasoning from Simulated Demonstrations**  
   arXiv · 12-30 02:51  
   Frontier vision-language models (VLMs) can control robots through their native text interface even on tasks that require memory and reasoning. On RoboMME, zero-shot success reaches 92.1% for GPT-6 Astra but only 2.6-18.5% for the three ope…  
   https://arxiv.org/abs/2612.47164v1

3. **Federated Multimodal Learning for Multilabel Thoracic Disease Classification with LLaVA-Med**  
   arXiv · 12-30 02:48  
   Automated multilabel thoracic disease classification has substantial clinical value, yet multimodal data and patient privacy constraints complicate AI deployment. We present a federated multimodal learning framework for classifying 14 thor…  
   https://arxiv.org/abs/2612.47157v1

4. **Trojan Workers in Decentralized LLM Inference**  
   arXiv · 12-30 02:47  
   Decentralized AI worms such as Akvan shard an open-weight large language model (LLM) across compromised edge and IoT devices to generate exploits without a central server or kill switch. Because the weights are public, a defender can join…  
   https://arxiv.org/abs/2612.47153v1

5. **PixelWorld: Physically Consistent Video Generation with Pixel Programming**  
   arXiv · 12-30 02:44  
   Video generators produce visually realistic videos, yet still struggle with physical consistency. To better model physics, recent hybrid approaches decouple 3D simulation from diffusion rendering, but 3D scene construction can distort geom…  
   https://arxiv.org/abs/2612.47147v1

6. **Grounding Video Understanding in 4D Motion Evidence**  
   arXiv · 12-30 02:35  
   Despite recent advances in video understanding, vision-language models (VLMs) still struggle to understand and reason about motion. A key challenge is establishing how a scene changes across frames and connecting those dynamics to the obje…  
   https://arxiv.org/abs/2612.47136v1

## 今天值得点开

- 新闻热度最高：[Marlin-4B, 2.6 GB model beating Mistral 24B and Gemma 12B at 115T/s](https://github.com/simeronAI/marlin)
- 仓库有新提交：[sgl-project/sglang](https://github.com/sgl-project/sglang)
- 最新预印本：[Toner: Improving Muon and AdamW with Input Geometry](https://arxiv.org/abs/2612.47176v1)

## 采集状态

| 来源 | 窗口内 | 状态 |
| --- | ---: | --- |
| Hacker News | 11 | 正常 |
| GitHub | 53 | 正常 |
| arXiv | 20 | 正常 |
| RSS | 23 | 正常 |

标题保留原文，避免改写造成事实漂移。领域和关键词在 `config.yaml`。
