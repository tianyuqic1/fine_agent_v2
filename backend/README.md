# Backend Skeleton

后端采用 Go + Gin + Eino，分层遵循：

- `controller`：HTTP 入参与响应
- `logic`：业务编排
- `dao`：数据访问
- `model`：领域模型
- `agent`：智能体流程
- `toolrunner`：CLI 调用封装

启动入口：`cmd/server/main.go`
