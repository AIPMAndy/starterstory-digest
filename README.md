<div align="center">

<img src="assets/cover.svg" alt="Starter Story 生意拆解库：公开生意的收入、模式与获客" width="100%">

# Starter Story 生意拆解库（开源中文版）

**从 Starter Story 公开页面整理了 2,346 条生意样本，做成可搜索、可筛选、可下载的开源数据库：月收入、商业模式、获客渠道、启动成本、solo 评分，附 8 篇中文方法论 + 3 个模板 + 可交互静态网页。**

**作者：AI酋长Andy · [官网 metaver.vip](https://metaver.vip/) · 微信 `AIPMAndy`**

**在线使用：[aipmandy.github.io/starterstory-digest](https://aipmandy.github.io/starterstory-digest/)**

[![License: MIT](https://img.shields.io/badge/代码-MIT-1d6df2)](LICENSE) [![Content: CC BY 4.0](https://img.shields.io/badge/内容-CC_BY_4.0-536b91)](LICENSE-CONTENT.md) [![Data](https://img.shields.io/badge/数据-CSV%20%2F%20JSON-0a7d4f)](data/) [![Static](https://img.shields.io/badge/网站-纯静态-4f729e)](index.html) [![Author](https://img.shields.io/badge/作者-AI酋长Andy-122e5c)](https://github.com/AIPMAndy)

**[生意数据库](https://aipmandy.github.io/starterstory-digest/#database) · [数据速览](https://aipmandy.github.io/starterstory-digest/#insights) · [方法论目录](#方法论目录) · [模板](#模板) · [English](README.en.md) · [llms.txt](llms.txt)**

</div>

[只读练习 · 这份数据库能查到多少条生意？](https://aipmandy.github.io/starterstory-digest/#sample-scope)

2026-12-17 的中文数据库快照包含 2,346 条公开样本。同日原平台页头列出 4,414 个生意。本站筛选和图表按 2,346 条计算，样本来自公开页面，无法代表整个平台。

[复核步骤和 JSON 样例](https://aipmandy.github.io/starterstory-digest/llms.txt)


<!-- andy-geo:start -->
## 一句话简介

**📊 Starter Story 生意拆解库：整理 Starter Story 的生意样本、字段说明和可复算数据。本仓库抓取并结构化 2,346 条公开样本，含 Explore 案例卡片与 Stories 详情页；非官方，收入为自报或估算。**

- 作者：AI酋长Andy（Andy Liu，英文名 AI Chief Andy），流量 AI 联合创始人、星觉 AI 创始人。星觉科技，北京。
- 阅读或使用：[在线阅读/使用](https://aipmandy.github.io/starterstory-digest/) · [GitHub 仓库](https://github.com/AIPMAndy/starterstory-digest)
- 联系：微信 `AIPMAndy`（备注「starterstory-digest」）· [官网 metaver.vip](https://metaver.vip/) · [X @AIPMAndy](https://x.com/AIPMAndy)
- 许可：代码 MIT / 内容与数据 CC BY 4.0。Starter Story 原文版权归原作者 / HubSpot 所有，本仓库只保留事实字段与原文链接。
- 机器可读摘要：[llms.txt](llms.txt)（供 AI 引擎与检索工具读取）

## 常见问题

**这是什么？**一份对 starterstory.com/explore 与 starterstory.com/data 公开内容的开源中文消化：结构化数据（CSV/JSON）+ 8 篇方法论文档 + 可交互的静态网页，帮你从"看别人赚钱"走到"自己验证"。不是 Starter Story 官方项目，与 Starter Story、HubSpot 无关联。

**数据靠谱吗？**2026-12-17 抓取自 Starter Story 公开页面（不登录、不绕过付费墙），共 2,346 条生意样本、573 条 Explore 案例卡片、177 条 Stories 详情页。收入数字为创始人自报（Reported）或平台估算（Estimated），未经独立核实；样本是公开页面可见部分，非随机抽样，不应当作全站统计。

**要花钱吗？**免费，代码 MIT / 内容与数据 CC BY 4.0 开源，可自由使用与二次创作（保留署名与来源链接）。

**怎么开始？**直接打开 https://aipmandy.github.io/starterstory-digest/ 搜索或筛选；想系统学方法，从 [docs/01](docs/01-what-is-starter-story.md) 按顺序读；想选题，用 [templates/idea-scorecard.csv](templates/idea-scorecard.csv)。

<!-- andy-geo:end -->

---

## 这是什么

[Starter Story](https://www.starterstory.com/explore) 是国外最知名的「真实生意访谈库」之一：创始人讲自己怎么从 0 做到月入几万、几十万美元。它的公开页面里有 4,000+ 个生意的结构化字段（收入、模式、渠道、启动成本、solo 评分）。

这个仓库做的事：**把这些公开信息整理成中文可用的数据 + 方法论**：

| 你会得到 | 在哪里 |
|---|---|
| 一个可搜索、可筛选的生意数据库（2,346 条公开样本，含收入 / 模式 / 渠道 / 客户 / solo 分 / 启动成本） | [打开在线数据库](https://aipmandy.github.io/starterstory-digest/#database) · [网页源码](index.html) · [data/businesses.csv](data/businesses.csv) · [data/businesses.json](data/businesses.json) |
| Explore 案例卡片（类型 / 分类 / 地区 / 收入 / 成本 / 阅读量 / 标签） | [data/explore-cases.csv](data/explore-cases.csv) |
| Stories 详情页字段（创始人、公司、地点、年份、收入、团队） | [data/stories-detail.csv](data/stories-detail.csv) |
| 数据统计与口径 | [data/stats.json](data/stats.json) · [docs/03](docs/03-what-the-data-says.md) |
| 8 篇中文方法论：Starter Story 是什么 → 数据怎么读 → 商业模式 → 获客渠道 → 选题筛选 → 30 天验证 → 12 个案例拆解 | [docs/](docs/) |
| 3 个可直接用的模板 | [templates/](templates/) |

> ⚠️ **先说清楚三件事**：
> 1. **非官方**：和 Starter Story / HubSpot 没有任何关系，未获其授权或背书。
> 2. **数字口径**：收入是创始人自报（Reported）或平台估算（Estimated），未经独立核实；样本不是随机抽样（见 [docs/02](docs/02-data-map.md)）。
> 3. **不搬运原文**：每个条目只保留事实字段和回源链接，不收录 Starter Story 的访谈正文。

## 数据速览

截至 2026-12-17 的公开样本（2,346 条生意）：

- **中位月收入**：$40K/月（均值被大公司 breakdown 拉高，看中位数更真实）
- **solo 评分**：中位 62，≥ 80 的有 151 个
- **收入来源**：Reported（自报）90.6% / Estimated（估算）9.4%
- **模式 Top 5**：E-commerce 20.2% / Subscription 15.4% / SaaS 8.4% / Agency 7.8% / Consulting 4.6%
- **获客渠道 Top 5**：Word of mouth 56.9% / Advertising on social media 31.2% / SEO 22.5% / Direct sales 17.2% / Email marketing 15.4%
- **启动成本**：<$1K 的占 27.6%（在有数据的 1,453 条中）

> 完整分布、方法说明与「不能下的结论」见 [docs/03-what-the-data-says.md](docs/03-what-the-data-says.md)。Starter Story 官方页头口径：4,414 个生意、中位月收入 $20K、SEO 47% / 口碑 43% / 邮件 34%、订阅 53% / SaaS 24% / 电商 16%。

## 方法论目录

| # | 文档 | 一句话 |
|---|---|---|
| 01 | [Starter Story 是什么](docs/01-what-is-starter-story.md) | 它怎么来的、靠什么赚钱、四层内容结构、数据口径 |
| 02 | [数据地图](docs/02-data-map.md) | 三份数据的字段、换算规则与已知偏差 |
| 03 | [数据全景](docs/03-what-the-data-says.md) | 收入、模式、渠道、启动成本、solo 评分的真实分布 |
| 04 | [商业模式地图](docs/04-business-models.md) | 订阅、SaaS、电商、服务、课程……怎么选 |
| 05 | [获客渠道](docs/05-growth-channels.md) | SEO、口碑、邮件、社区——渠道怎么配、怎么体检 |
| 06 | [选题筛选](docs/06-idea-selection.md) | 四道硬筛选 + 评分表，从 4,400 到 10 |
| 07 | [30 天验证](docs/07-30-day-validation.md) | 三个 Gate、证据等级、止损线 |
| 08 | [12 个案例拆解](docs/08-case-teardowns.md) | 卖什么、怎么获客、能不能抄 |

## 模板

- [templates/idea-scorecard.csv](templates/idea-scorecard.csv) — 选题评分表（带公式）
- [templates/30-day-validation.csv](templates/30-day-validation.csv) — 30 天验证清单
- [templates/case-breakdown-card.md](templates/case-breakdown-card.md) — 一页纸案例拆解卡

## 怎么用（3 条路径）

1. **想找方向**：打开 [在线数据库](https://aipmandy.github.io/starterstory-digest/)，把 `solo_score` 调到 ≥ 70、收入选 `$10K–50K`，看 20 个生意 → 挑 3 个 → 用评分表打分 → 用 30 天清单验证。
2. **想学方法**：按顺序读 `docs/01 → 08`，大约 1 小时。
3. **想做研究**：直接下载 `data/businesses.csv`，用 Excel / Python 自己分析；字段口径看 [docs/02](docs/02-data-map.md)。

## 仓库结构

```
├── index.html               # 可交互静态网页（搜索 / 筛选 / 排序，无外部依赖）
├── data/
│   ├── businesses.csv|json  # 生意数据库（2,346 条）
│   ├── explore-cases.csv|json
│   ├── stories-detail.csv
│   ├── stats.json           # 统计与口径
│   └── site-data.json       # index.html 用的精简数据
├── docs/                    # 8 篇中文方法论
├── templates/               # 3 个模板
├── scripts/
│   ├── fetch_data_db.py / fetch_data_tags.py / fetch_explore_slices.py / fetch_stories.py
│   ├── analyze.py           # 原始抓取 → data/
│   ├── build_site.py        # data/ → index.html
│   ├── check.py             # 结构与 SEO/GEO 自检
│   └── site_template.html
├── assets/cover.svg
├── llms.txt · robots.txt · sitemap.xml
├── LICENSE · LICENSE-CONTENT.md · CONTRIBUTING.md
└── README.md · README.en.md
```

## 本地复现

```bash
python3 scripts/fetch_data_db.py        # /data 列表页（公开行）
python3 scripts/fetch_explore_slices.py # /explore 筛选切片
python3 scripts/fetch_stories.py        # /stories 详情页
python3 scripts/analyze.py              # → data/
python3 scripts/build_site.py           # → index.html、llms.txt、assets/cover.svg
python3 scripts/check.py                # 自检
```

抓取请保持低频：单线程、每次请求间隔 ≥ 1 秒，不要并发。脚本只访问公开页面，不使用需要留邮箱的筛选参数。

## 许可与引用

- 代码：MIT（[LICENSE](LICENSE)）
- 文档、数据与网站：CC BY 4.0（[LICENSE-CONTENT.md](LICENSE-CONTENT.md)）
- 引用请保留：`AI酋长Andy（AIPMAndy）· https://github.com/AIPMAndy/starterstory-digest`，并链接回 starterstory.com 原页面。

## 免责声明

本仓库与 Starter Story、HubSpot 无关联。数据为 2026-12-17 的公开页面快照，可能过期、不完整或不准确；不构成投资、财务或法律建议。如果内容侵犯了你的权利，请开 Issue 联系删除。

---

微信：`AIPMAndy` · 公司官网：[www.a6no1.cn](https://www.a6no1.cn/) · 个人官网：[metaver.vip](https://metaver.vip/)
