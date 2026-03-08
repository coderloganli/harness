# Harness Engineering

一套围绕 AI Agent 协作开发设计的工程体系模板。

将本仓库内容复制到项目的 `harness/` 文件夹，启动 Claude Code，它自动完成初始化。

基于 [OpenAI Harness Engineering](https://openai.com/index/harness-engineering/) 原则。

## 使用方式

```bash
# 1. 在目标项目根目录创建 harness 文件夹
mkdir harness

# 2. 将本仓库内容复制到 harness/
git clone https://github.com/coderloganli/harness-claude.git /tmp/harness-src
cp -r /tmp/harness-src/* harness/
rm -rf /tmp/harness-src

# 3. 启动 Claude Code
claude
# 告诉它："读 harness/INIT.md 并初始化项目"
```

Init 完成后：
- 项目根目录生成 `CLAUDE.md`
- 项目根目录生成 `.claude/commands/`（implement + sweep）
- `harness/` 内生成架构文档、模块文档等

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
| 知识库 | Agent 获取上下文 | `CLAUDE.md` + `harness/architecture.md` + `harness/modules/` + `harness/schemas/` |
| 契约系统 | 功能需求契约 | `harness/contracts/` |
| 护栏系统 | 机械化强制执行规则 | `harness/scripts/linters/` + `lint-all.sh` |
| 可观测栈 | 运行时日志/指标/链路 | `harness/observability/` |
| 熵管理 | 定期清理代码腐化 | `entropy-report.py` |

## Agent Skills

只有两件事：

| 技能 | 用途 |
|------|------|
| `/implement` | 访谈 → 契约 → 审批 → 编码+测试+观测 → 验收 |
| `/sweep` | 手动触发，全自动清理技术债 |

契约中的用户流程是唯一契约。测试验证用户流程，验收按用户流程走。

## 项目结构

```
harness/
├── commands/                      # 技能定义（init 时复制到 .claude/commands/）
│   ├── implement.md
│   └── sweep.md
├── contracts/                     # 功能契约存放处
│   └── TEMPLATE.md
├── modules/                       # 模块级技术文档
│   └── TEMPLATE.md
├── observability/                 # 可观测栈
│   ├── docker-compose.yml
│   ├── vector/vector.toml
│   ├── victoriametrics/promscrape.yml
│   ├── otel-collector/config.yaml
│   └── README.md
├── scripts/
│   ├── lint-all.sh
│   ├── observability.sh
│   ├── entropy-report.py
│   └── linters/
├── schemas/
│   ├── api/
│   ├── db/
│   └── validation/check-consistency.py
├── stacks/                        # 技术栈专用文件（init 后删除）
│   ├── rust/
│   └── nextjs/
├── architecture.md.template
├── how-to-develop.md.template
├── quality-grades.md.template
├── agent-instructions.md.template
├── harness-log.md
├── entropy-report.md
├── INIT.md
└── README.md
```

## 开发哲学

- **Agent 犯错不手动修代码** —— 改进 Harness（补规则/补文档/补测试），让错误不再发生
- **用户流程是唯一契约** —— 契约以用户流程为核心，测试验证用户流程
- **没有测试不算完成** —— 编码和测试是不可分割的
- **Schema 是唯一事实来源** —— 代码中的类型定义必须与 Schema 一致
- **Linter 自动拦截** —— 能被机器检查的规则不靠人记
- **少即是多** —— 框架越简单，Agent 执行越可靠

## License

MIT
