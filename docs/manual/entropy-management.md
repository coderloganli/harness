# 熵管理

> Updated: 2026-03-05

代码库随时间腐化是必然的。熵管理通过定期扫描发现偏差，保持代码库一致和健康。

---

## 两条执行路径

| 路径 | 触发方式 | 执行者 | 产物 |
|------|---------|--------|------|
| 手动 | `/entropy-sweep` | Agent | 分优先级的扫描报告 |
| 自动 | `entropy.yml` 定时 | GitHub Actions | `entropy-report.md` artifact |

## /entropy-sweep 的 7 个扫描维度

| # | 维度 | 检查方式 |
|---|------|---------|
| 1 | 文档时效 | docs/ 下 .md 的 Updated 日期超 30 天 |
| 2 | Schema 一致性 | Schema 字段 vs 代码类型定义 |
| 3 | CLAUDE.md 规则审计 | 代码是否遵守规则，规则是否过时 |
| 4 | 死代码检测 | 未引用的公开接口、未使用 import、空模块 |
| 5 | 依赖清理 | 配置中列出但未使用的依赖 |
| 6 | 命名一致性 | 同一概念多种命名 |
| 7 | TODO/FIXME 审计 | 残留标注 |

## entropy-report.py 评分算法

```
score = passed / (total - skipped) × 100%
```

跳过的检查不参与评分（避免因环境缺工具而降分）。

## 修复策略

| 类型 | Agent 行为 |
|------|-----------|
| 死代码、未使用 import | 直接删除 |
| 过期文档日期 | 检查内容后更新日期 |
| 命名不一致 | 统一为 CLAUDE.md 约定 |
| 其他问题 | 列出但不自动修复 |

## 品质等级追踪

`docs/quality-grades.md` 记录每个模块的品质等级（A/B/C/D/-），每次 `/entropy-sweep` 后更新。
