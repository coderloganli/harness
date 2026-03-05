# 知识库

> Updated: 2026-03-05

Agent 的全部认知来自仓库内的文件。**不在仓库里的知识 = 不存在。**

---

## 三层结构

```
指令层 (CLAUDE.md / AGENTS.md)  ← Agent 做什么、不做什么
文档层 (docs/)                  ← Agent 怎么做、做哪些
Schema 层 (schemas/)            ← 数据长什么样
```

### 指令层：项目指令文件

Claude Code 读 `CLAUDE.md`，OpenAI Codex 读 `AGENTS.md`，内容相同。
按目录层级分布。Agent 进入某个目录时，自动加载该目录及所有祖先目录的指令文件。

**设计原则**：
- 每个文件控制在 100 行内
- 只写可机械执行的规则，不写"建议"
- 用 `MUST` / `MUST NOT` 明确表达约束

### 文档层：ExecPlan + 设计文档

```
docs/
├── plans/               ← ExecPlan（执行计划）
│   ├── TEMPLATE.md      ← 模板
│   └── *.md             ← 各功能的 ExecPlan
├── blueprint.md         ← 产品蓝图
├── architecture.md      ← 技术架构
└── quality-grades.md    ← 模块品质等级
```

#### ExecPlan 状态机

```
draft ──人类审批──→ approved ──开发完成──→ completed
```

### Schema 层：唯一事实来源

```
schemas/
├── db/                  ← 数据库表定义（YAML）
├── api/                 ← API 接口定义（YAML）
└── validation/          ← 一致性验证脚本
```

Schema 定义在先，代码在后。代码中的类型定义必须与 Schema 一致。

---

## 使用方法

### 维护项目指令文件（CLAUDE.md / AGENTS.md）

**何时修改**：发现新的不变量、Agent 反复犯同一错误、项目结构变化

**修改原则**：每文件 ≤100 行、只写可执行规则、规则放最相关层级

**注意**：修改时同步更新两个文件（CLAUDE.md 和 AGENTS.md），保持内容一致。

### 使用 ExecPlan

1. 描述需求 → Agent 提问 → 生成 ExecPlan (draft)
2. 人类审批 → approved
3. `/implement docs/plans/<name>.md` → Agent 自主执行

### 维护 Schema

先改 Schema → 再改代码 → `lint-all.sh` 验证一致性
