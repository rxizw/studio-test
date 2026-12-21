# 知识库问答助手

通过 `POST /v1/search` 检索远端知识库，依据返回正文回答并保留文件来源。Agent 入口为 `agent.py`，检索实现位于 `knowledge_base.py`。

## 本地调试

在项目独立沙箱中配置 `/home/gem/.studio-debug/<项目名>/.env`，目录权限设为 `700`、文件权限设为 `600`，填入以下两个变量的实际值，然后在 Studio 中点击“重新加载已保存代码”：

- `KNOWLEDGE_BASE_URL`
- `KNOWLEDGE_BEARER_TOKEN`

不要把真实令牌写入项目目录、`.env.example` 或 `agentkit.yaml`。`.env.example` 只列出变量名。

## 云端运行

`agentkit.yaml` 保存非敏感的知识库地址。部署时仍需在 Runtime 的受保护环境变量中配置 `KNOWLEDGE_BEARER_TOKEN`；若通过 Studio 知识库资产绑定注入连接信息，则该平台配置优先。

使用前需确认知识库已添加文档、完成切片，并在 AgentKit 控制台发布目标版本。检索采用 Bearer 鉴权和 `{"question": "..."}` 请求体，支持返回文档列表或 `{"documents": [...]}` 包装。
