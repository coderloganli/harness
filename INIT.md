# 项目初始化指南

> 本文件供 AI Agent（Claude / Codex / 其他）阅读并执行。
> 用户复制 harness 模板到新项目后，Agent 读此文件完成全部初始化。

---

## 阶段 1：向用户收集信息

依次询问，每次等用户回答后再问下一个：

1. **项目名称**（英文，用于项目指令文件标题和各处引用）
2. **一句话描述**（这个项目做什么）
3. **技术栈**——给出选项让用户选：
   - Rust (Axum)
   - Next.js / TypeScript
   - Go
   - Python
   - 其他 / 暂不确定
4. **项目结构**——单服务还是 monorepo？
5. **有没有额外的核心不变量？**（如"必须支持多租户"、"不用 ORM"等，没有就跳过）

收集完毕后，向用户复述确认，确认后进入阶段 2。

---

## 阶段 2：生成项目指令文件

读取 `agent-instructions.md.template` 作为骨架，根据收集的信息填充内容，**同时生成两个文件**：

- `CLAUDE.md` — Claude Code 读取
- `AGENTS.md` — OpenAI Codex 读取

两个文件内容完全相同。

### 2.1 替换项目名

把模板第一行 `# <项目名>` 替换为实际项目名。

### 2.2 填入分层架构

根据技术栈，替换模板中 `<!-- TODO: 定义项目的分层架构 -->` 和示例架构块：

**Rust (Axum)：**
```
Layer 0: Types       <- shared/src/models/  (struct, enum, newtype ID)
Layer 1: Config      <- shared/src/config/  (env vars, feature flags)
Layer 2: Repo        <- shared/src/db/      (all SQL lives here)
Layer 3: Service     <- api/src/services/, worker/src/jobs/
Layer 4: Runtime     <- api/src/main.rs, worker/src/main.rs
```

**Next.js / TypeScript：**
```
Layer 0: Types       <- shared types / interfaces (src/types/)
Layer 1: Config      <- configuration (src/config/)
Layer 2: Data        <- API client / data access (src/lib/)
Layer 3: Logic       <- hooks, utilities (src/hooks/, src/lib/)
Layer 4: UI          <- pages and components (src/app/, src/components/)
```

**Go：**
```
Layer 0: Types       <- domain models (internal/domain/)
Layer 1: Config      <- configuration (internal/config/)
Layer 2: Repo        <- database / storage (internal/repo/)
Layer 3: Service     <- business logic (internal/service/)
Layer 4: Runtime     <- entry points (cmd/)
```

**Python：**
```
Layer 0: Types       <- domain models (src/models/)
Layer 1: Config      <- configuration (src/config/)
Layer 2: Repo        <- database / storage (src/db/)
Layer 3: Service     <- business logic (src/services/)
Layer 4: Runtime     <- entry points (src/main.py)
```

**其他 / 暂不确定：** 保留模板中的通用架构，后续再定制。

### 2.3 填入编码约定指针

替换 `<!-- TODO: 指向子目录 CLAUDE.md -->` 部分。子目录指令文件在 Claude 项目中叫 `CLAUDE.md`，在 Codex 项目中叫 `AGENTS.md`，两者都写上：

| 技术栈 | 内容 |
|--------|------|
| Rust | `- Backend services -> services/CLAUDE.md (or AGENTS.md)` |
| Next.js | `- Frontend app -> src/CLAUDE.md (or AGENTS.md)` |
| Go | `- Go services -> internal/CLAUDE.md (or AGENTS.md)` |
| Python | `- Python services -> src/CLAUDE.md (or AGENTS.md)` |
| 其他 | `- Sub-directories -> <dir>/CLAUDE.md (or AGENTS.md)` |

### 2.4 填入核心不变量

保留模板中的默认不变量，把用户提供的额外不变量追加到 `Core Invariants` 列表中。

### 2.5 移除所有 TODO 注释

删掉生成的文件中所有 `<!-- TODO: ... -->` 行。

---

## 阶段 3：生成 CI 配置

将 `.github/workflows/ci.yml.template` 复制为 `.github/workflows/ci.yml`，然后：

- 保留 `harness-checks` job（所有技术栈通用）
- 根据技术栈，**取消注释**对应的 build job 段落：
  - Rust -> 取消 `# === Rust Checks ===` 段的注释
  - Next.js -> 取消 `# === Node.js / Next.js Checks ===` 段的注释
  - Go -> 取消 `# === Go Checks ===` 段的注释
  - Python -> 取消 `# === Python Checks ===` 段的注释
  - 其他 -> 只保留 harness-checks
- 删除其余被注释的技术栈段落（保持文件干净）

---

## 阶段 4：复制技术栈专用文件

根据技术栈，从 `stacks/` 目录复制文件：

**Rust：**
- `stacks/rust/linters/*` -> `scripts/linters/`
- `stacks/rust/clippy.toml` -> 项目根目录

**Next.js：**
- `stacks/nextjs/linters/*` -> `scripts/linters/`

**Go / Python / 其他：** 无专用文件需要复制，跳过。

`stacks/` 下的 `CLAUDE.md.example` 文件是子目录项目指令文件的参考模板，不复制——后续创建子目录指令文件时参考即可。

---

## 阶段 5：处理模板文件

| 模板文件 | 操作 |
|---------|------|
| `docs/how-to-develop.md.template` | 重命名为 `docs/how-to-develop.md`，将 `<date>` 替换为今天日期 |
| `docs/quality-grades.md.template` | 重命名为 `docs/quality-grades.md`，将 `<date>` 替换为今天日期 |
| `docs/harness-log.md` | 将 `<date>` 替换为今天日期 |
| `docs/plans/TEMPLATE.md` | 保留不动（它是 ExecPlan 模板，持续使用） |

---

## 阶段 6：创建脚手架目录和文件

创建以下空目录（如不存在）：

```
docs/feature-contract/
docs/reviews/
schemas/api/
schemas/db/
ssot/
```

创建以下脚手架文件（如不存在）：

**`docs/feature-index.yaml`：**
```yaml
# Feature Index — tracks all feature contracts and their status.
# Updated: <今天日期>

features: []
```

**`ssot/registry-ref.yaml`：**
```yaml
# SSOT Registry Reference — maps external data sources to local schema files.
# Updated: <今天日期>

references: []
```

---

## 阶段 7：清理引导文件

删除以下文件和目录（初始化完成后不再需要）：

- `INIT.md`（本文件）
- `agent-instructions.md.template`（已生成 CLAUDE.md 和 AGENTS.md）
- `.github/workflows/ci.yml.template`（已生成 ci.yml）
- `stacks/` 目录（专用文件已复制到位）

---

## 阶段 8：验证

运行 `bash scripts/lint-all.sh`，确认全部通过。

如有失败，根据错误信息修复后重新运行，直到全部通过。

---

## 阶段 9：向用户报告

输出初始化摘要：

```
## 初始化完成

- 项目：<项目名>
- 技术栈：<技术栈>
- 生成的文件：CLAUDE.md, AGENTS.md, ci.yml, how-to-develop.md, quality-grades.md, feature-index.yaml, registry-ref.yaml
- 护栏检查：全部通过

## 下一步

1. 审阅并微调 CLAUDE.md / AGENTS.md（如需补充项目特有规则）
2. 描述产品需求，我来生成产品蓝图（参考 docs/skills/blueprint.md）
3. 描述第一个功能，我来设计 ExecPlan（参考 docs/skills/design.md）
```
