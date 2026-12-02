# Philip 嘅 AI 設定

直接用 Claude 同 Codex 做嘢。呢個 repo 保存工作協議、分工角色、Codex 唯讀 profile、自訂 `grilling` 同自家 catalog skills。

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
| [profiles/pw.config.toml](profiles/pw.config.toml) | 用 `codex -p pw` 開唯讀 review | `~/.codex/pw.config.toml` |
| [skills/grilling/](skills/grilling/SKILL.md) | 唯一常駐嘅 skill | `~/.claude/skills/`、`~/.agents/skills/` |
| [catalog-local/](catalog-local) | 自己寫嘅 skills | `~/.ai-dev-workflow/catalog/` |
| [catalog-sources.json](catalog-sources.json) | 放喺其他資料夾嘅自家 skills（而家係 `design skill` 入面三個）。同步時直接由嗰度抄，唔入呢個 repo | `~/.ai-dev-workflow/catalog/` |
| [catalog-upstream.json](catalog-upstream.json) | 每個上游 skill 嚟自邊個 GitHub repo、路徑同 commit，用嚟查有冇更新 | 唔安裝，只係紀錄 |
| [catalog-notes.json](catalog-notes.json) | Catalog 每項嘅用途同來源 | 用嚟生成 `~/.ai-dev-workflow/CATALOG-INDEX.md` |
| [archive/](archive) | 舊 kit 同舊 ai-setup 嘅歷史資料 | 唔安裝 |

Catalog 入面冇任何 skill 係一定要用或者唔准用。上游 skills 嘅檔案喺 `~/.ai-dev-workflow/catalog/`，唔喺呢個 repo。

## Catalog 收錄同封存準則

Catalog 分兩層：`~/.ai-dev-workflow/catalog/` 放精選，`~/.ai-dev-workflow/catalog-archive/<日期>/<原因>/` 放封存項目，封存唔會刪除，要用就搬返出嚟。精選即係去咗重複同過時之後剩低嘅全部，冇數量上限。

**收新 skill**

- 做嘢真係遇到缺口先收。每月檢查嘅網上搜尋只係出建議，唔會自動加。
- 每次收都要 Philip 同意。收之前做來源審核（授權、script、網絡、付費 API、prompt injection、同現有 skill 撞名）。
- 中文 skill：設計類繁簡都收，用嘅時候字體換 TC 或者 HK 版，標點跟港式。文案類（用語、語氣、廣告法）唔收新嘅；出中文文案一律經 `zh-hk-copy`。

**封存**

只睇兩樣，唔睇用量：

- 重複：用途相同就只留一個。留邊個嘅次序：自己寫嘅，然後有上游維護嘅，然後內容最完整嘅；冇上游嘅打和就輸。用途只係部分重疊唔算重複。
- 過時：上游已經刪除、退役或者被取代；或者內文依賴已經退役嘅工具、指令、model 或者 API。上游耐冇更新唔算過時。
- 判斷重複或者替代之前，要讀晒兩邊嘅 SKILL.md 同 references，寫低各自實際交出乜嘢（輸出結構、步驟、範本）。唔可以淨係睇描述、名、檔案大小，或者上游一句「舊版」之類嘅講法。
- 上游退役或者冇咗上游嘅 skill，要搵一個有人維護、做到同一件事嘅替代品，因為 catalog 要可以持續更新。搵到就換，舊嘅封存；暫時搵唔到就喺每月報告講明，下個月再搵。

而家每個 skill 都有 git 上游或者係自家寫。`style-presets` 嘅上游係 `bergside/awesome-design-skills`；typeui.sh 網站上更新嘅 preset 要付費解鎖，唔收。冇 skill 檔案、只記用途同來源嘅項目放喺 `catalog-notes.json`，索引會列做參考項目。

客戶資料唔入呢個 repo。自家 skill 如果附咗客戶檔案（例如 `zh-hk-ad-poster` 嘅品牌檔同示例），repo 只放 skill 本身，客戶檔案只留喺本機 catalog；換機時要另外帶。

每月檢查列出封存建議，Philip 批咗先搬。搬嘅時候喺封存資料夾寫 `README.md` 講原因，同時刪走 `catalog-notes.json` 同 `catalog-upstream.json` 嘅對應項目，再跑同步更新 index。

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

## 換機還原

Catalog 嘅檔案唔喺呢個 repo。還原靠一份 catalog 快照 ZIP；冇 ZIP 都可以按紀錄由上游重新攞，但客戶檔案只喺 ZIP。

1. 喺新機裝 Git、Python 3.11 或以上、Claude 同 Codex，用原有帳戶登入。Clone 呢個 repo，喺 repo 根目錄開 PowerShell。
2. 用私人儲存裝置將舊機 `~/.ai-dev-workflow/.local-backups/` 入面最新嘅 `catalog-<日期>.zip` 帶去新機嘅 `Downloads`，解壓到工作目錄。ZIP 入面係 `catalog/<名>/`，包括上游 skills、自家 skills 嘅已安裝副本，同 `zh-hk-ad-poster` 嘅客戶品牌檔同示例（呢啲唔入 repo）。

   ```powershell
   $stateDir = Join-Path $HOME '.ai-dev-workflow'
   $archivePath = Join-Path $HOME 'Downloads/catalog-2026-12-01.zip'
   Expand-Archive -LiteralPath $archivePath -DestinationPath $stateDir
   ```

   解壓前先確認新機嘅 `catalog/` 係空嘅：`Expand-Archive` 唔加 `-Force` 唔會覆蓋已有檔案，但會逐個報錯，新舊檔案會混埋一齊。

3. [catalog-sources.json](catalog-sources.json) 指去 OneDrive 入面嘅 `design skill` 資料夾。新機 OneDrive 路徑唔同就改返；暫時冇嗰個資料夾，同步會顯示 `skipped`，ZIP 入面嘅已安裝副本照用得。
4. 跑同步，再檢查 index 嘅 skill 數目同唯讀 profile。

   ```powershell
   python -X utf8 sync.py
   python -X utf8 sync.py --apply
   Select-String -LiteralPath (Join-Path $stateDir 'CATALOG-INDEX.md') -Pattern 'skills with files'
   Get-Content -LiteralPath (Join-Path $HOME '.codex/pw.config.toml')
   ```

   2026-12-01 嘅快照應該有 **251 個 catalog skills** 同 89 個參考項目。自訂 `grilling` 另計。開 `codex -p pw` 就用 Astra、`high` 同 `read-only`。

**冇 ZIP 點算**

- 自家 skills：`catalog-local/` 由同步直接裝；`design skill` 嘅三個由 OneDrive 抄。
- 上游 skills：按 [catalog-upstream.json](catalog-upstream.json) 記錄嘅 repo、路徑同 commit 取回，放入 `~/.ai-dev-workflow/catalog/<名>/`，再跑同步。有 `local patches` 嘅 skill（睇佢哋嘅 `SOURCE.txt`）要重做嗰啲改動。
- `zh-hk-ad-poster` 嘅客戶檔案冇其他備份。

**要另外處理嘅項目**

- MotionSites 會員文字同官方元件按設計工作坊規定留喺舊機。新機要用到索引指向嘅會員原件，就要經原有授權渠道重新取得。
- HyperFrames CLI 嘅使用統計喺新機要再關一次：`node <catalog>/hyperframes/scripts/plugin-cli.mjs telemetry disable`。
- 日常模型同 effort、Claude 嘅 `skillOverrides.grilling`、外掛、MCP 連線同 hooks 要按需要重設。Claude 嘅 ORCA hooks 亦需要裝返 `orca-agent-hook.exe`。登入資料留畀各平台重新授權。
- 每月檢查任務嘅 prompt 唔喺呢個 repo。快照 ZIP 入面有一份（`scheduled-tasks/monthly-skills-catalog-review/SKILL.md`），新機用佢重建排程任務。

## Codex 角色嘅兩個限制

- **Effort**：Codex 角色檔唔寫 effort，由 lead 開 agent 時指定；冇指定就用 `config.toml` 嘅 `default_subagent_reasoning_effort`。角色檔一寫咗 effort 就會蓋過 lead 嘅指定。
- **唯讀**：Codex 嘅 subagent 繼承主 session 嘅權限，`pw-reviewer` 嘅唯讀只靠指示。要系統強制唯讀嘅 review，用唯讀 profile 開 Codex：`codex -p pw`（`~/.codex/pw.config.toml`，Astra／high／read-only）。

