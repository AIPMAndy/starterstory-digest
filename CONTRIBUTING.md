# 参与贡献

欢迎提交 Issue 和 Pull Request，特别是：

- **数据纠错**：哪条生意的收入、模式、渠道写错了？请附上 starterstory 原始链接。
- **新数据**：Starter Story 新增的公开生意 / 案例。
- **方法论**：30 天验证、选题评分表的改进。

## 原则

1. **只整理公开信息，不搬运原文**：保留字段事实（收入、模式、渠道、成本）和链接，不复制 Starter Story 的访谈正文。
2. **标注来源与口径**：收入数字必须区分 `Reported`（创始人自报）和 `Estimated`（平台估算）。
3. **不要美化数字**：宁可留空，也不要猜测。
4. **不写一次性报告**：文档只写能长期复用的内容。

## 本地运行

```bash
python3 scripts/analyze.py       # data_rows.jsonl → data/*.csv|json|stats.json
python3 scripts/build_site.py    # data/ → index.html
python3 scripts/check.py         # 结构与 SEO/GEO 自检
```

抓取脚本需要 `data_rows.jsonl` / `explore_cards.jsonl` / `stories_raw.jsonl` 作为输入（仓库不包含抓取缓存；脚本会从 starterstory.com 的公开页面重新抓）。请保持低频（单线程 + 1–1.5 秒间隔），不要把站点打挂。
