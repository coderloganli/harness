# Harness Engineering

一套围绕 AI Agent 协作开发设计的工程体系模板。适用于 **Claude Code** 和 **OpenAI Codex**（及任何能读文件的 AI Agent）。

下载 repo，启动 Agent，它自动读取指令完成初始化。

基于 [OpenAI Harness Engineering](https://openai.com/index/harness-engineering/) 原则。

## 使用方式

```bash
# 1. 下载模板
git clone https://github.com/coderloganli/harness-claude.git my-project
cd my-project
rm -rf .git && git init   # 重新初始化为你自己的 repo

# 2. 启动 Agent（Claude Code 或 Codex 均可）
claude   # 或 codex
```

Agent 启动后自动读取 `CLAUDE.md`（或 `AGENTS.md`），发现项目未初始化，会去读 `INIT.md` 并向你提问：

1. 项目名称
2. 一句话描述
3. 技术栈（Rust / Next.js / Go / Python / 其他）
4. 项目结构（单服务 / monorepo）
5. 额外约束

然后 Agent 自主完成全部初始化，你只需回答问题和最终确认。

## 支持的技术栈

| 技术栈 | 专用 Linter | 构建命令 |
|--------|------------|---------|
| Rust (Axum) | dependency-direction, sql-location, error-types, api-response-format, schema-coverage | `cargo check/test` |
| Next.js / TS | import-boundaries | `npm run lint/build` |
| Go | 通用（可按需添加） | `go vet/test` |
| Python | 通用（可按需添加） | `ruff/pytest` |

## 框架 5 大组件

| 组件 | 职责 | 核心文件 |
|------|------|---------|
| 知识库 | Agent 获取上下文 | `CLAUDE.md` / `AGENTS.md` + `docs/` + `schemas/` |
| 护栏系统 | 机械化强制执行规则 | `scripts/linters/` + `lint-all.sh` |
| 可观测栈 | Agent 看到运行效果 | 日志 + 指标（按项目配置） |
| Agent 工作流 | 标准化开发流程 | `docs/skills/` (7 个技能) |
| 熵管理 | 定期清理代码腐化 | `entropy-report.py` + `entropy.yml` |

## Agent Skills

所有技能文档在 `docs/skills/`，任何 Agent 均可直接阅读执行：

| 技能 | 文件 | 用途 |
|------|------|------|
| blueprint | `docs/skills/blueprint.md` | 生成或更新产品蓝图 |
| design | `docs/skills/design.md` | 需求深挖，生成 ExecPlan |
| implement | `docs/skills/implement.md` | 全自动开发流水线 |
| test | `docs/skills/test.md` | 为指定模块生成并运行测试 |
| code-review | `docs/skills/code-review.md` | 按 Harness 规则审查代码变更 |
| acceptance | `docs/skills/acceptance.md` | 对照功能契约逐条验收 |
| entropy-sweep | `docs/skills/entropy-sweep.md` | 扫描代码库不一致和腐化 |

## 项目结构

```
harness/
├── CLAUDE.md                         # 种子指令（引导 Agent 读 INIT.md）
├── AGENTS.md                         # 同上（Codex 用）
├── INIT.md                           # Agent 初始化指南（9 阶段）
├── agent-instructions.md.template    # 项目指令文件骨架
├── scripts/
│   ├── lint-all.sh                   # 统一 linter 入口（自动发现）
│   ├── entropy-report.py             # 熵报告（自动检测技术栈）
│   └── linters/                      # 通用 linter
├── docs/
│   ├── skills/                       # 7 个技能文档（Agent 通用）
│   ├── plans/TEMPLATE.md             # ExecPlan 模板
│   ├── manual/                       # 6 本使用手册
│   └── *.template                    # 初始化时处理的模板
├── .github/workflows/
│   ├── ci.yml.template               # CI 模板
│   └── entropy.yml                   # 每周熵扫描
├── schemas/validation/               # Schema 一致性验证
└── stacks/                           # 技术栈专用文件（初始化后删除）
    ├── rust/
    └── nextjs/
```

## 开发哲学

- **Agent 犯错不手动修代码** —— 改进 Harness（补规则/补文档/补测试），让错误不再发生
- **先文档后代码** —— 需求变更时先改功能契约，确认后再改代码
- **Schema 是唯一事实来源** —— 代码中的类型定义必须与 Schema 一致
- **Linter 自动拦截** —— 能被机器检查的规则不靠人记

## License

MIT
