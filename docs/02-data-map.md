# 02 · 数据地图：三份数据里有什么、字段怎么读、坑在哪

> 一句话：**先看字段口径，再看数字。** 口径错了，结论一定错。

## 数据从哪来

| 数据集 | 来源页面 | 抓取方式 | 记录数 |
|---|---|---|---|
| `data/businesses.csv` / `.json` | `starterstory.com/data`（Idea Database 列表页 + 标签筛选页） | 从筛选链接做广度优先遍历，单线程低频抓取 | 见 `stats.json → businesses.n` |
| `data/explore-cases.csv` / `.json` | `starterstory.com/explore`（案例数据库） | 按 51 个 category × 5 种 sort + 4 个 business_type × 5 种 sort 切片抓取 | 见 `stats.json → explore_cases.n` |
| `data/stories-detail.csv` | `starterstory.com/stories/<slug>` | 按 sitemap 中的公开 URL 抓取（抽样） | 见 `stats.json → stories_detail.n` |

抓取时间：**2026-12-17**。全部来自**不用登录的公开页面**，没有绕过任何付费墙或登录墙。
（注意：`/data` 页的 `revenue` 筛选需要留下邮箱，我们的抓取脚本**没有**使用该参数，只用了公开可见的筛选/排序参数。）

## 1) businesses —— 生意数据库

每种生意一行（按 slug 去重）。**重要：这是公开页面的可见样本，不是全站 4,414 个的完整导出。**

| 字段 | 含义 | 示例 | 注意 |
|---|---|---|---|
| `slug` | Starter Story 的页面标识 | `brumate` | 去重主键 |
| `idea` | 一句话生意描述（页面标题） | `Insulated drinkware brand` | 英文原文 |
| `host` | 网站域名 | `brumate.com` | 可能为空 |
| `description` | 页面上的简介 | `...` | 标题党居多，不可尽信 |
| `url` | 来源页面链接 | `https://www.starterstory.com/businesses/...` | **回源核对用这个** |
| `business_id` | Starter Story 内部 ID | `12345` | 可能为空 |
| `revenue_text` | 页面显示的月收入 | `$100K` | 原始字符串，保留原样 |
| `revenue_monthly_usd` | 上面字符串换算成的数字（月） | `100000` | 由脚本换算，可能有四舍五入 |
| `revenue_source` | 收入口径 | `Reported` / `Estimated` | **Reported = 创始人自报；Estimated = 平台估算** |
| `models` | 商业模式标签（`; ` 分隔） | `Subscription; SaaS` | 可多个；已把 E Commerce 等变体归一 |
| `growth` | 获客渠道标签（`; ` 分隔） | `SEO; Word of mouth` | 自报，多个可并存 |
| `icp` | 目标客户标签 | `Entrepreneurs` | 覆盖不全 |
| `solo_score` | 「单人适配度」评分（0–100） | `72` | 平台算法打分，**不是**客观测量 |
| `founded_year` | 成立年份 | `2016` | 从事实列解析，可能空 |
| `team` | 团队规模描述 | `Solo founder` / `Team (5 people)` | 文字不统一 |
| `start_cost_text` | 启动成本（原文） | `$500` | — |
| `start_cost_usd` | 启动成本（数字） | `500` | — |
| `visits_text` / `visits_monthly` | 月访问量（原文 / 数字） | `600K visits/mo` → `600000` | 只在部分记录里有 |
| `industry_guess` | 从事实列里"猜"出的行业词 | `SaaS` | **启发式提取，噪声大，只做参考** |
| `facts` | 页面上「事实」那一段原文 | `Founded 2016 / Solo founder / $500 to start` | 字段解析失败时的原始依据 |

### 换算规则

- `$100K` → 100,000；`$1.2M` → 1,200,000；`$500` → 500；`$1B` → 1,000,000,000。
- 收入区间（`stats.json → revenue_bands`）：`<$1K`、`$1K–10K`、`$10K–50K`、`$50K–100K`、`$100K–1M`、`≥$1M`。

### 已知偏差（务必读）

1. **非随机样本**：来自筛选链接 BFS，天然偏向"被打了标签、被编辑推荐"的生意。**不要**拿样本的中位数当全站中位数。
   全站口径（Starter Story 官方页头）是：4,414 个生意、中位月收入 $20K、中间一半 $4K–$100K、58% 为创始人自报。
2. **大公司混入**：列表里既有 solo 创业者，也有 Carvana、Anthropic 这类巨头的 breakdown。均值会被这些极端值拉爆——**看中位数，别只看均值**。
3. **口径混用**：`revenue` 在 explore 卡片和 stories 详情页上可能是不同月份、不同定义（月收入 vs 年收入 vs GMV）。同一个生意出现两个数字时，以原页面说明为准——我们在 `08` 里专门留了一个例子。
4. **标签自报**：`models`/`growth` 是创始人自述或编辑标签，可能有水分；百分比只能说明「出现频率」，不是「因果关系」。
5. **去重与合并**：同一 slug 在多个筛选页出现时，取标签集合更大的一条，并合并缺失字段。

## 2) explore-cases —— Explore 案例卡片

`/explore` 的每个筛选切片渲染 12 张卡片（分类少的切片会更少），把各切片里的卡片按 slug 去重合并。

| 字段 | 含义 |
|---|---|
| `slug` / `url` / `kind` | 页面标识、链接、类型（story=故事页 / idea=选题页） |
| `title` / `desc` | 卡片标题与一句话简介 |
| `meta` | 卡片上的元信息，` · ` 分隔：`类型 · 分类 · 地区` |
| `business_type` / `category` / `location` | 由 `meta` 拆出来的三列（CSV 里是独立列） |
| `revenue` | 卡片上的月收入（原文，如 `$10M/mo`） |
| `start_cost` | 启动成本（原文，如 `$5K to start`） |
| `reads` | 阅读量（卡片上的热度） |
| `tags` | 卡片上的标签 |

> 注意：同一张卡片在不同切片里 `reads` 会变；去重时保留第一次见到的值。

## 3) stories-detail —— 故事详情页（抽样）

| 字段 | 含义 |
|---|---|
| `slug` / `url` | 页面标识与链接 |
| `title` / `author` / `published` / `modified` | 标题、作者、发布与修改日期 |
| `founder_name` / `founder_title` | 创始人姓名 / 头衔 |
| `company` / `website` / `location` | 公司名、官网、所在地 |
| `started` | 开始时间（如 `Jan 2016`） |
| `category` | 分类 |
| `revenue_text` | 页面上的收入数字（原文） |
| `founders` / `employees` | 创始人数、员工数（文字，如 `1 founder`） |
| `story_id` | Starter Story 内部 ID |

> 这一份是**小样本**（不足全站 3,344 个故事页的十分之一），主要用于看「故事页上到底有哪些字段」，不代表全站分布。

## 怎么复核

- 任何一个数字，点 `url` 回到原页面看；页面变了，以原页面为准。
- 重跑：`python3 scripts/analyze.py && python3 scripts/build_site.py && python3 scripts/check.py`。
- 问数据问题请开 GitHub Issue 并附 `slug` 与原始链接。