# 按需使用專業 plugins

2026-09-19：Codex 原生 app-server skills/list（不呼叫模型）在 ai-setup2 回報 **33 個啟用 skills、0 discovery errors**，其中 10 個個人通用方法，23 個系統／plugin skills。

已停用的專業套件與重複入口沒有出現在這份新程序清單。保留一般文件、瀏覽、圖片及 app 能力。沒有卸載 plugin、刪 cache、刪帳戶或新增安裝。

停用清單見 config/native-policy.json 的 dormant_plugins；另停用 Superpowers 重複套件及 frontend-design 全局入口。模型 canary 仍回報 descriptions 截短；這不等於漏載十個方法，也不能宣稱警告已消除。本次舊 task 的初始清單可能仍保留原本版本，新 task 才重新核對。

## 有需要點開

先由項目需要選一個能力，核對 plugin 身份、版本與來源，再透過平台 Plugins 功能啟用並確認新 session 真正可見。

對 Codex 支援的本機 marketplace plugin，可在受信任 repo 的 .codex/config.toml 設定：

```toml
[plugins."stripe@claude-plugins-official"]
enabled = true
```

這只是已安裝 plugin 的項目範圍設定，不會自行新增 marketplace。Desktop 匯入的遠端 app 可能另受原生 Plugins 狀態管理，不能假設本機設定覆寫所有服務端政策。啟用、登入及工具可執行要分開驗證。

Claude 可用原生 plugin enable 的 project scope，或項目 .claude/settings.json 的 enabledPlugins。只改所需項目並保留其他設定。Repo 結束後，按需入口可關回。

完整安裝庫與真正已載入清單分開記錄在 [WORKFLOW-REFERENCE.md](WORKFLOW-REFERENCE.md)。不必為一項工作把整個 catalog 打開。

官方：[Codex plugin scope](https://developers.openai.com/plugins/build/plugins)、[Claude plugins](https://code.claude.com/docs/en/plugins)。
