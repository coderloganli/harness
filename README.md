# Harness Engineering

一套围绕 AI Agent 协作开发设计的工程体系模板。复制到新项目，Agent 自动完成初始化，即可开始开发。

基于 [OpenAI Harness Engineering](https://openai.com/index/harness-engineering/) 原则。

## 使用方式

```bash
# 1. 复制模板到新项目
cp -r harness/* /path/to/your-project/
cp -r harness/.claude harness/.github harness/.gitignore /path/to/your-project/

# 2. 在新项目中打开 Claude Code
cd /path/to/your-project
claude

# 3. 告诉 Agent 初始化（或直接 /init-project）
```

Agent 会读取 `INIT.md`，向你询问项目名称、技术栈等信息，然后自主完成全部初始化：
- 生成定制的 `CLAUDE.md`（项目指令文件）
- 生成 CI 配置
- 复制技术栈专用 linter
- 创建脚手架目录和文档
- 清理引导文件
- 运行护栏检查验证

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
| 知识库 | Agent 获取上下文 | `CLAUDE.md` + `docs/` + `schemas/` |
| 护栏系统 | 机械化强制执行规则 | `scripts/linters/` + `lint-all.sh` |
| 可观测栈 | Agent 看到运行效果 | 日志 + 指标（按项目配置） |
| Agent 工作流 | 标准化开发流程 | `.claude/commands/` (8 个 Skill) |
| 熵管理 | 定期清理代码腐化 | `entropy-report.py` + `entropy.yml` |

## Agent Skills

| 命令 | 用途 |
|------|------|
| `/init-project` | 初始化新项目（读 INIT.md 执行） |
| `/blueprint` | 生成或更新产品蓝图 |
| `/design` | 需求深挖，生成 ExecPlan |
| `/implement` | 全自动开发流水线（编码-lint-自审-测试-收尾） |
| `/test` | 为指定模块生成并运行测试 |
| `/code-review` | 按 Harness 规则审查代码变更 |
| `/acceptance` | 对照功能契约逐条验收 |
| `/entropy-sweep` | 扫描代码库不一致和腐化 |

## 项目结构

```
harness/
├── INIT.md                        # Agent 初始化指南（9 阶段）
├── CLAUDE.md.template             # CLAUDE.md 骨架模板
├── scripts/
│   ├── lint-all.sh                # 统一 linter 入口（自动发现）
│   ├── entropy-report.py          # 熵报告生成器（自动检测技术栈）
│   └── linters/                   # 通用 linter
├── .claude/commands/              # 8 个 Agent Skill
├── .github/workflows/
│   ├── ci.yml.template            # CI 模板（init 时按技术栈生成）
│   └── entropy.yml                # 每周熵扫描
├── docs/
│   ├── plans/TEMPLATE.md          # ExecPlan 模板
│   ├── manual/                    # 6 本使用手册
│   └── *.template                 # 初始化时处理的模板
├── schemas/validation/            # Schema 一致性验证（自动检测技术栈）
└── stacks/                        # 技术栈专用文件（init 时按选择复制）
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
