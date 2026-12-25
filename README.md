# 研医科学 · Agent 接入包

公开接入文件，不含研医科学的网站源代码、部署配置、账号信息、API 密钥或会员数据。

- MCP 标准客户端：使用 Streamable HTTP，地址 `https://yanyikexue.com/mcp`。首版为匿名、只读，提供 `search`、`fetch`、`get_research_channels`。
- ChatGPT：在插件页添加自定义 MCP，选择无需认证。文件夹 `plugin/` 另含可移植插件包。自定义接入与 ChatGPT 目录上架是两回事。
- DeepSeek：通过官方 [Tool Calls API](https://api-docs.deepseek.com/guides/tool_calls/) 把工具请求交给 MCP 客户端；此示例不假设 DeepSeek 网页端原生支持 MCP。

## MCP 客户端兼容性验证（2026-12-23）

Python MCP SDK 2.4.1 的默认自动协商已连接正式站，并实际通过三项只读工具验收。连接协商结果是 `2025-11-25`；这并不表示服务器已经支持 2026-07-28 协议或仅支持该新协议的客户端。

建议在独立 Python 3.12+ 环境中测试以下命令（不需要 API 密钥）：

```sh
python -m pip install 'mcp==2.4.1'
python eval_sdk_v2.py
```

## 第一次使用：复制给 Agent 的示例

> 请用研医科学查找老年人运动的随机对照试验。先用英文检索词 exercise older adults randomized controlled trial，再用第一条结果的同一个 PMID 取回摘要摘录；用中文列出题名、PMID、PubMed 原文链接和证据范围。没有结果就说明，不要编造引文。

MCP 的检索词会直接传给 PubMed；客户端可以自行用英文构造检索词，此服务器不提供中文改写工具。

## DeepSeek 示例

使用 Python 3.12+。通过本地安全方式设置 `DEEPSEEK_API_KEY`，不要把密钥写到仓库、命令历史或消息中。调用可能消耗 DeepSeek API 额度。

```sh
python -m pip install -r requirements.txt
python deepseek_mcp.py --smoke
```

此示例仍固定 MCP SDK 1.29.0，与上面的 v2 测试使用不同环境。预期：DeepSeek 调用三项只读工具并返回 JSON，脚本核对首条 PMID、原始 PubMed 链接、文献标题与基金入口，并拒绝空白、截断或来源不一致的答案。9 项离线模拟测试通过；没有实际 API 调用，不能声称已通过真实 DeepSeek 测试。

无需密钥的离线回归：`python -m unittest -v test_deepseek_mcp.py`。

不要发送病历、患者身份、密码或其他私密数据。工具只返回公开研究资料，不提供临床决策，不读取网站帐号或会员信息。
