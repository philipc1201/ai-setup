# Philip 嘅 AI 設定

直接用 Claude 同 Codex 做嘢。呢個 repo 只放四樣：一頁工作協議、分工角色、`grilling`、自己寫嘅 catalog skills。

## 分工

| 角色 | Claude | Codex |
|---|---|---|
| Lead（計劃、決定、整合、review） | Fable | Astra |
| 主力 worker（真正實作） | Opus | Sol |
| 簡單嘢 worker（機械式工作、搜尋） | Sonnet | Luna |

## 入面有乜

| 位置 | 內容 | 安裝去邊 |
|---|---|---|
| [agreement/AGENTS.md](agreement/AGENTS.md) | 一頁工作協議 | `~/.ai-dev-workflow/global/`、`~/.codex/`，Claude 經 `~/.claude/CLAUDE.md` 引入 |
| [agents/](agents) | Claude 同 Codex 各三個角色 | `~/.claude/agents/`、`~/.codex/agents/` |
| [skills/grilling/](skills/grilling/SKILL.md) | 唯一常駐嘅 skill | `~/.claude/skills/`、`~/.agents/skills/` |
| [catalog-local/](catalog-local) | 自己寫嘅 skills | `~/.ai-dev-workflow/catalog/` |
| [catalog-sources.json](catalog-sources.json) | 放喺其他資料夾嘅自家 skills（而家係 `design skill` 入面三個）。同步時直接由嗰度抄，唔入呢個 repo | `~/.ai-dev-workflow/catalog/` |
| [catalog-upstream.json](catalog-upstream.json) | 每個上游 skill 嚟自邊個 GitHub repo、路徑同 commit，用嚟查有冇更新 | 唔安裝，只係紀錄 |
| [catalog-notes.json](catalog-notes.json) | Catalog 每項嘅用途同來源 | 用嚟生成 `~/.ai-dev-workflow/CATALOG-INDEX.md` |
| [archive/](archive) | 舊 kit 同舊 ai-setup 嘅歷史資料 | 唔安裝 |

Catalog 入面冇任何 skill 係一定要用或者唔准用。上游 skills 嘅檔案喺 `~/.ai-dev-workflow/catalog/`，唔喺呢個 repo。

## 改完點安裝

先睇會改乜（唔會寫任何嘢）：

```powershell
python -X utf8 sync.py
```

確認之後安裝（被取代嘅檔案會先備份去 `~/.ai-dev-workflow/backups/`）：

```powershell
python -X utf8 sync.py --apply
```

測試：

```powershell
python -X utf8 -m unittest discover -s tests
```

改完角色或者協議要開新 session 先生效。

## Codex 角色嘅兩個限制

- **Effort**：Codex 角色檔唔寫 effort，由 lead 開 agent 時指定；冇指定就用 `config.toml` 嘅 `default_subagent_reasoning_effort`。角色檔一寫咗 effort 就會蓋過 lead 嘅指定。
- **唯讀**：Codex 嘅 subagent 繼承主 session 嘅權限，`pw-reviewer` 嘅唯讀只靠指示。要系統強制唯讀嘅 review，用唯讀 profile 開 Codex：`codex -p pw`（`~/.codex/pw.config.toml`，Astra／high／read-only）。

