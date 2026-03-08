# 可观测栈

基于 VictoriaMetrics 全家桶 + Vector + OpenTelemetry Collector 的轻量可观测栈。

## 架构

```
应用
 ├── OTLP (gRPC/HTTP) ──→ OTel Collector ──→ VictoriaTraces  (traces)
 │                                       └──→ VictoriaMetrics (metrics)
 ├── stdout/file logs ──→ Vector ──→ VictoriaLogs    (logs)
 └── /metrics endpoint ──→ Vector ──→ VictoriaMetrics (metrics)
```

## 启动/停止

```bash
bash harness/scripts/observability.sh up      # 启动
bash harness/scripts/observability.sh down    # 停止
bash harness/scripts/observability.sh status  # 查看状态
bash harness/scripts/observability.sh clean   # 清理数据卷
```

## 组件地址

| 组件 | 地址 | 用途 |
|------|------|------|
| VictoriaMetrics | http://localhost:8428 | PromQL 查询 |
| VictoriaLogs | http://localhost:9428 | LogQL 查询 |
| VictoriaTraces | http://localhost:10428 | TraceQL 查询 |
| OTel Collector (gRPC) | localhost:4317 | OTLP 接收 |
| OTel Collector (HTTP) | localhost:4318 | OTLP 接收 |
| Vector | http://localhost:8686 | Vector API |

## Agent 查询示例

### 日志查询 (LogQL)

```bash
# 查最近 5 分钟的错误日志
bash harness/scripts/observability.sh query-logs '{_stream=~".*"} | error' --limit 50

# 查特定容器日志
bash harness/scripts/observability.sh query-logs '{container_name="api"}'
```

### 指标查询 (PromQL)

```bash
# 查 HTTP 请求速率
bash harness/scripts/observability.sh query-metrics 'rate(http_requests_total[5m])'

# 查内存使用
bash harness/scripts/observability.sh query-metrics 'process_resident_memory_bytes'
```

### 链路查询 (TraceQL)

```bash
# 查慢请求
bash harness/scripts/observability.sh query-traces '{duration > 1s}'

# 查错误链路
bash harness/scripts/observability.sh query-traces '{status = error}'
```
