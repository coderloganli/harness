# 项目初始化指南

> 本文件供 AI Agent 阅读并执行。
> 用户将本仓库内容复制到项目的 `harness/` 文件夹后，Agent 读此文件完成全部初始化。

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

## 阶段 2：在项目根目录生成 CLAUDE.md

读取 `harness/agent-instructions.md.template` 作为骨架，根据收集的信息填充内容，生成到**项目根目录** `CLAUDE.md`。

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

替换 `<!-- TODO: 指向子目录 CLAUDE.md -->` 部分：

| 技术栈 | 内容 |
|--------|------|
| Rust | `- Backend services -> services/CLAUDE.md` |
| Next.js | `- Frontend app -> src/CLAUDE.md` |
| Go | `- Go services -> internal/CLAUDE.md` |
| Python | `- Python services -> src/CLAUDE.md` |
| 其他 | `- Sub-directories -> <dir>/CLAUDE.md` |

### 2.4 填入核心不变量

保留模板中的默认不变量，把用户提供的额外不变量追加到 `Core Invariants` 列表中。

### 2.5 移除所有 TODO 注释

删掉生成的文件中所有 `<!-- TODO: ... -->` 行。

---

## 阶段 3：复制技能到项目根目录

将 `harness/commands/` 下的所有 `.md` 文件复制到**项目根目录** `.claude/commands/`：

```
harness/commands/implement.md  →  .claude/commands/implement.md
harness/commands/sweep.md      →  .claude/commands/sweep.md
```

创建 `.claude/commands/` 目录（如不存在）。

---

## 阶段 4：创建技术架构文档骨架

从 `harness/architecture.md.template` 生成 `harness/architecture.md`：

1. 将 `<项目名>` 替换为实际项目名
2. 将 `<date>` 替换为今天日期
3. 根据技术栈预填系统概览和基础设施段落
4. 移除所有 `<!-- TODO: ... -->` 注释

---

## 阶段 5：配置可观测栈

1. 检查 Docker 是否可用（`docker info`）
   - 可用 → 告知用户可观测栈已就绪，可通过 `bash harness/scripts/observability.sh up` 启动
   - 不可用 → 告知用户需安装 Docker 后才能使用可观测栈，不阻塞初始化
2. 根据技术栈定制 `harness/observability/vector/vector.toml` 的 sources：
   - Rust → 添加 Prometheus metrics source 指向默认端口
   - Next.js → 添加 Node.js 日志路径
   - 其他 → 保留默认配置

---

## 阶段 6：复制技术栈专用文件

根据技术栈，从 `harness/stacks/` 目录复制文件：

**Rust：**
- `harness/stacks/rust/linters/*` → `harness/scripts/linters/`
- `harness/stacks/rust/clippy.toml` → 项目根目录

**Next.js：**
- `harness/stacks/nextjs/linters/*` → `harness/scripts/linters/`

**Go / Python / 其他：** 无专用文件需要复制，跳过。

`stacks/` 下的 `CLAUDE.md.example` 文件是参考模板，不复制。

---

## 阶段 7：处理模板文件

| 模板文件 | 操作 |
|---------|------|
| `harness/how-to-develop.md.template` | 重命名为 `harness/how-to-develop.md`，将 `<date>` 替换为今天日期 |
| `harness/quality-grades.md.template` | 重命名为 `harness/quality-grades.md`，将 `<date>` 替换为今天日期 |
| `harness/harness-log.md` | 将 `<date>` 替换为今天日期 |
| `harness/contracts/TEMPLATE.md` | 保留不动（持续使用） |
| `harness/modules/TEMPLATE.md` | 保留不动（持续使用） |

---

## 阶段 8：确保脚手架目录存在

创建以下空目录（如不存在）：

```
harness/contracts/
harness/modules/
harness/schemas/api/
harness/schemas/db/
```

---

## 阶段 9：清理引导文件

删除以下文件和目录（初始化完成后不再需要）：

- `harness/agent-instructions.md.template`（已生成 CLAUDE.md）
- `harness/architecture.md.template`（已生成 architecture.md）
- `harness/how-to-develop.md.template`（已重命名）
- `harness/quality-grades.md.template`（已重命名）
- `harness/stacks/` 目录（专用文件已复制到位）

注意：**不要删除** `harness/INIT.md`——保留供参考。

---

## 阶段 10：验证

运行 `bash harness/scripts/lint-all.sh`，确认全部通过。

如有失败，根据错误信息修复后重新运行，直到全部通过。

---

## 阶段 11：向用户报告

输出初始化摘要：

```
## 初始化完成

- 项目：<项目名>
- 技术栈：<技术栈>
- 生成的文件：
  - CLAUDE.md（项目根目录）
  - .claude/commands/implement.md, sweep.md
  - harness/architecture.md
  - harness/how-to-develop.md
  - harness/quality-grades.md
- 可观测栈：已就绪 / 需安装 Docker
- 护栏检查：全部通过

## 下一步

1. 审阅并微调 CLAUDE.md（如需补充项目特有规则）
2. 描述第一个功能需求，运行 /implement 开始开发
```
