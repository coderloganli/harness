# Harness Engineering 模板

> 一套围绕 AI Agent 协作开发设计的工程体系模板。
> 基于 [OpenAI Harness Engineering](https://openai.com/index/harness-engineering/) 原则。

## 模板结构

```
harness/
├── INIT.md                          # 本文件（初始化指南）
├── CLAUDE.md.template               # 根 CLAUDE.md 模板（需定制）
├── scripts/
│   ├── lint-all.sh                  # 统一 linter 入口（通用）
│   ├── entropy-report.py            # 熵报告生成器（通用）
│   └── linters/
│       ├── check-env-files.sh       # .env 泄露检查（通用）
│       └── check-doc-freshness.py   # 文档时效检查（通用）
├── .github/workflows/
│   ├── ci.yml.template              # CI 配置（需定制 build 命令）
│   └── entropy.yml                  # 熵管理定时扫描（通用）
├── .claude/commands/                # 8 个 Agent Skill（通用）
│   ├── implement.md
│   ├── code-review.md
│   ├── test.md
│   ├── acceptance.md
│   ├── entropy-sweep.md
│   ├── blueprint.md
│   ├── design.md
│   └── init-project.md
├── docs/
│   ├── plans/TEMPLATE.md            # ExecPlan 模板（通用）
│   ├── manual/                      # 6 本使用手册（通用）
│   ├── harness-log.md               # Harness 改进日志模板
│   ├── quality-grades.md.template   # 品质等级追踪模板（需填入模块）
│   └── how-to-develop.md.template   # 使用手册入口（需定制）
├── schemas/validation/
│   └── check-consistency.py         # Schema ↔ Model 一致性（Rust 项目通用）
├── stacks/
│   ├── rust/                        # Rust 技术栈专用
│   │   ├── linters/
│   │   │   ├── check-dependency-direction.sh
│   │   │   ├── check-sql-location.sh
│   │   │   ├── check-error-types.sh
│   │   │   └── check-api-response-format.sh
│   │   ├── clippy.toml
│   │   └── CLAUDE.md.example        # services/CLAUDE.md 参考
│   └── nextjs/                      # Next.js 技术栈专用
│       ├── linters/
│       │   └── check-import-boundaries.sh
│       └── CLAUDE.md.example        # apps/CLAUDE.md 参考
└── .gitignore
```

## 初始化新项目

### 步骤 1：复制通用文件

```bash
# 在新项目根目录执行
PROJECT_ROOT=$(pwd)
HARNESS=/c/dev/harness

# 通用脚本
cp -r $HARNESS/scripts $PROJECT_ROOT/
cp -r $HARNESS/.github $PROJECT_ROOT/

# 重命名 ci.yml.template → ci.yml（后续需编辑）
mv $PROJECT_ROOT/.github/workflows/ci.yml.template $PROJECT_ROOT/.github/workflows/ci.yml

# Agent Skills
cp -r $HARNESS/.claude $PROJECT_ROOT/

# 文档模板
cp -r $HARNESS/docs $PROJECT_ROOT/
mv $PROJECT_ROOT/docs/quality-grades.md.template $PROJECT_ROOT/docs/quality-grades.md
mv $PROJECT_ROOT/docs/how-to-develop.md.template $PROJECT_ROOT/docs/how-to-develop.md

# Schema 验证（Rust 项目）
cp -r $HARNESS/schemas $PROJECT_ROOT/

# .gitignore
cp $HARNESS/.gitignore $PROJECT_ROOT/
```

### 步骤 2：复制技术栈专用文件

```bash
# Rust 项目
cp $HARNESS/stacks/rust/linters/* $PROJECT_ROOT/scripts/linters/
cp $HARNESS/stacks/rust/clippy.toml $PROJECT_ROOT/

# Next.js 项目
cp $HARNESS/stacks/nextjs/linters/* $PROJECT_ROOT/scripts/linters/
```

### 步骤 3：定制（必须手动完成）

| 文件 | 定制内容 |
|------|---------|
| `CLAUDE.md` | 参照 `CLAUDE.md.template`，填入项目架构、不变量、文档路径 |
| `.github/workflows/ci.yml` | 修改 build/test 命令（cargo/npm/go/...） |
| `docs/quality-grades.md` | 填入项目模块列表 |
| `docs/how-to-develop.md` | 修改项目名和文档链接 |
| `scripts/lint-all.sh` | 修改第 13 行的 banner 名称 |

### 步骤 4：验证

```bash
bash scripts/lint-all.sh
```

全部通过即可开始开发。

## 技术栈适配

| 技术栈 | 通用文件 | 专用 linter | 编译命令 |
|--------|---------|------------|---------|
| Rust (Axum) | 全部 | check-dependency-direction, check-sql-location, check-error-types, check-api-response-format | `cargo check/test` |
| Next.js/TS | 全部 | check-import-boundaries | `npm run lint/build` |
| Go | 全部 | 需自建（check-import-cycles 等） | `go vet/test` |
| Python | 全部 | 需自建（check-import-layers 等） | `ruff/pytest` |

## 框架 5 大组件

| # | 组件 | 职责 | 核心文件 |
|---|------|------|---------|
| 1 | 知识库 | Agent 获取上下文 | CLAUDE.md (×N) + docs/ + schemas/ |
| 2 | 护栏系统 | 机械化强制执行规则 | scripts/linters/ + lint-all.sh |
| 3 | 可观测栈 | Agent 看到运行效果 | docker-compose.yml + infra/ |
| 4 | Agent 工作流 | 标准化开发流程 | .claude/commands/ (×8) |
| 5 | 熵管理 | 定期清理代码腐化 | entropy-report.py + entropy.yml |
