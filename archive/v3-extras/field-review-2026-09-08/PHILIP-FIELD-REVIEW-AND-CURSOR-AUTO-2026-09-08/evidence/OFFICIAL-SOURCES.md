# 外部官方補充（與上載紀錄分開）

查閱日期2026-09-08。平台頁面可更新；實際主機版本仍需測試。只用下列目前主題，沒有為新增skills另開搜尋。

## Cursor Auto / native subagents

`https://cursor.com/help/models-and-usage/available-models`

本次讀到：Auto逐request選模型、可能每turn不同；底層身份預設可能隱藏。內置subagents自己選模型，custom agents預設inherit。此頁的模型清單/價格不作本次靜態routing規格。

`https://cursor.com/docs/subagents`

本次讀到：custom Markdown frontmatter的model預設inherit，readonly獨立控制write權限；`.cursor/agents`在同名時優先，亦有其他platform相容位置。不要假設同名放三處就只會載一份相同schema；host discovery核對實際winner。此包不要求每role固定model或effort。

## Codex approval與project trust不能混淆

`https://help.openai.com/zh-hant/articles/11369540-using-codex-with-chatgpt`

本次官方Help確認`approval_policy=untrusted`已移除，嚴格需求可用on-request與read-only；repository trust_level=untrusted是不同欄位。上載host紀錄亦有0.153.3的真實正負載入probe。這不代表本工具已經進你的CLI驗過新版本。

## 非來源結論

每run evidence快照、delta-based review、交易式安裝、移植至host分支、policy分型，是本次設計建議與既有缺陷推導，不冒稱廠商官方要求。
