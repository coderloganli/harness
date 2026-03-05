# Harness Engineering

一套围绕 AI Agent 协作开发设计的工程体系模板。适用于 **Claude Code** 和 **OpenAI Codex**。

复制到新项目，告诉 Agent 阅读 `INIT.md`，它会自动完成全部初始化。

基于 [OpenAI Harness Engineering](https://openai.com/index/harness-engineering/) 原则。

## 使用方式

```bash
# 1. 复制模板到新项目
cp -r harness/* /path/to/your-project/
cp -r harness/.claude harness/.github harness/.gitignore /path/to/your-project/

# 2. 打开 AI Agent
cd /path/to/your-project

# Claude Code:
claude
# 然后输入 /init-project 或告诉 Agent "阅读 INIT.md 初始化项目"

# Codex:
codex
# 告诉 Agent "阅读 INIT.md 初始化项目"
```

Agent 会向你询问项目名称、技术栈等信息，然后自主完成：
- 生成 `CLAUDE.md` + `AGENTS.md`（内容相同，分别供两个 Agent 读取）
- 生成 CI 配置
- 复制技术栈专用 linter
- 创建脚手架目录和文档
- 清理引导文件
- 运行护栏检查验证

## 双栈兼容

| 层面 | Claude Code | OpenAI Codex |
|------|-------------|--------------|
| 项目指令文件 | `CLAUDE.md` | `AGENTS.md` |
| 斜杠命令 | `.claude/commands/` (薄壳) | 不适用 |
| 技能文档 | `docs/skills/` (通用) | `docs/skills/` (通用) |
| 初始化入口 | `/init-project` 或读 `INIT.md` | 读 `INIT.md` |

核心设计：**技能逻辑全部在 `docs/skills/`**，任何 Agent 都能读取执行。`.claude/commands/` 只是指向 `docs/skills/` 的薄壳。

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

Claude Code 用户也可通过 `/implement`、`/test` 等斜杠命令触发（自动转到对应技能文档）。

## 项目结构

```
harness/
├── INIT.md                           # Agent 初始化指南（9 阶段，通用）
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
├── .claude/commands/                 # Claude Code 斜杠命令（薄壳 -> docs/skills/）
├── .github/workflows/
│   ├── ci.yml.template               # CI 模板
│   └── entropy.yml                   # 每周熵扫描
├── schemas/validation/               # Schema 一致性验证
└── stacks/                           # 技术栈专用文件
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
