# 官方依據與版本限制
核對日期：2026-09-19。綜合之前研究同今次逐項核對；並非聲稱讀盡所有官方文章。

- [OpenAI — Rethinking skills and prompts for GPT-6 Astra](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra)：2026-09-11。新版減少全局長篇程序、精確寫 skill 用途、按需讀細節；複雜工作仍保留必要約束與實測。
- [OpenAI — AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md)：全局／項目指令有載入範圍及 session 時機；改檔後需新 session 驗證。
- [OpenAI — Subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents)：使用原生分工；每個子任務消耗額度，寫入並行要更謹慎。自訂 agent TOML 同 sandbox 設定只是配置，實際 runtime 另核對。
- [OpenAI — Memories](https://learn.chatgpt.com/docs/customization/memories)：必須遵守嘅規則應放 AGENTS／文件；memory 係輔助回想。用原生控制管理，唔直接修改內部 DB。
- [Claude — Fable 5.1 prompting](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-1)：用清楚目標、足夠上下文同恰當輸出要求；API 專用參數不可冒充 Claude Code 設定。
- [Claude Code — Memory](https://code.claude.com/docs/en/memory)：native AGENTS 支援要求 2.1.277+；本機 2.1.260，保留 CLAUDE.md 的明確 @AGENTS.md import。
- [Claude Code — Subagents](https://code.claude.com/docs/en/sub-agents)：使用原生角色檔、明確 tools／permissions；reviewer 檔案讀取與 writer 分開。
- [Cursor — Rules](https://cursor.com/docs/rules) 與 [global rules 說明](https://prod.cursor.com/help/customization/rules)：User Rules 同 repo rules 分層；Settings 內嘅舊 User Rules 不會因為旁邊出現新文字檔就自動更新。
- [Cursor — Skills](https://cursor.com/docs/skills)：global 搜尋包含 ~/.agents/skills；本機 skills 不代表自動同步到 cloud。
- [Antigravity — Rules](https://antigravity.google/docs/rules-workflows)：GEMINI.md 全局規則；repo 使用 .agents/rules。
- [Antigravity — Skills](https://antigravity.google/docs/skills?tab=ide)：repo skills 同不同 surface 嘅 global skill 路徑有區別；今次先接共享規則，不複製全部技能去每個 surface。

## 今次本機觀察
Codex CLI 0.153.4；Claude Code 2.1.260；Cursor 3.21.13；Antigravity CLI 1.1.11。
Claude auth status：claude.ai／firstParty／Max；Codex login status：ChatGPT。沒有印出或寫入憑證。
Antigravity models 命令成功列出 gemini-3.1-pro-high、gemini-3.6-flash-high 等。這是模型列表觀察，不是 Google AI Pro 方案或 agent 行為測試證明。
實際部署及 probe 結果另見 RESET-STATUS.md。

## 2026-09-20 再核對

[對齊審查](ALIGNMENT-AUDIT-2026-09-20.md) 區分官方建議、個人政策及未驗證配搭。Philip 已批准 effort 按任務分級；普通 Terra／Sonnet medium 小試通過。兩個 global 方法仍有舊式程序張力，沒有聲稱已完全清除。
