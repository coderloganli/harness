# Lint 系统

> Updated: 2026-03-05

自动拦截不符合项目规范的代码。只放最硬性的规则——架构不变量、安全规则、Schema SSOT。

---

## lint-all.sh 自动发现机制

```
scripts/lint-all.sh                    ← 统一入口
    │
    ├── scripts/linters/*.sh           ← Shell linter
    ├── scripts/linters/*.py           ← Python linter
    └── schemas/validation/*.py        ← Schema 验证
```

**新增 linter 无需注册**：只要在 `scripts/linters/` 下放入 `.sh` 或 `.py` 文件，自动发现并运行。

## Linter 选择原则

| 类别 | 为什么必须 lint | 示例 |
|------|----------------|------|
| 架构不变量 | 依赖方向一旦破坏，后续极难修复 | 依赖方向、数据访问位置 |
| 安全规则 | 违反 = 密钥泄露，不可逆 | .env 文件不提交 |
| Schema SSOT | 数据模型分裂 | Schema↔代码一致性 |

**不放在 lint 中**：编码风格（code review 覆盖）、文档时效（entropy-sweep 覆盖）、标准工具链检查（CI 覆盖）。

## 通用 Linter（已内置）

| Linter | 检查逻辑 |
|--------|---------|
| check-env-files.sh | 无 .env 文件被提交 |
| check-doc-freshness.py | 文档 Updated 日期 ≤ 30 天 |

## 技术栈专用 Linter

从 `stacks/` 目录复制到 `scripts/linters/`。

## REMEDIATION = Agent 的修复指导

每个 linter 的错误输出必须包含 REMEDIATION 段落——给 Agent 的具体修复指令。

```
❌ Direct SQL found in api service: src/routes/projects.rs:42

   REMEDIATION: All SQL queries MUST be in shared/src/db/.
   Create a function in shared/src/db/<entity>.rs, then call it.
```

## 使用方法

```bash
# 运行全部
bash scripts/lint-all.sh

# 新增 linter
# 1. 创建 scripts/linters/check-<what>.sh 或 .py
# 2. 成功返回 0，失败返回非零
# 3. 错误输出包含 REMEDIATION
# 4. 无需修改 lint-all.sh
```
