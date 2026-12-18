# 研医科学 · Agent 接入包

公开接入文件，不含研医科学的网站源代码、部署配置、账号信息、API 密钥或会员数据。

- MCP 标准客户端：使用 Streamable HTTP，地址 `https://yanyikexue.com/mcp`。首版为匿名、只读，提供 `search`、`fetch`、`get_research_channels`。
- ChatGPT：在插件页添加自定义 MCP，选择无需认证。文件夹 `plugin/` 另含可移植插件包。自定义接入与 ChatGPT 目录上架是两回事。
- DeepSeek：通过官方 [Tool Calls API](https://api-docs.deepseek.com/guides/tool_calls/) 把工具请求交给 MCP 客户端；此示例不假设 DeepSeek 网页端原生支持 MCP。

## DeepSeek 示例

使用 Python 3.12+。通过本地安全方式设置 `DEEPSEEK_API_KEY`，不要把密钥写到仓库、命令历史或消息中。调用可能消耗 DeepSeek API 额度。

```sh
python -m pip install -r requirements.txt
python deepseek_mcp.py --smoke
```

预期：DeepSeek 请求三个已发现工具，显示 PubMed 标题、PMID、链接和研医科学基金入口。脚本验证三个工具均成功调用；没有实际 DeepSeek API 密钥时，不能声称已通过真实 DeepSeek 测试。

不要发送病历、患者身份、密码或其他私密数据。工具只返回公开研究资料，不提供临床决策，不读取网站帐号或会员信息。
