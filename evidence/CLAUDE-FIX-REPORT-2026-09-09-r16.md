# Workflow Kit 3.1.3 — Claude 第十六輪：Review ＋ 重整 ＋ 本機 apply 報告

2026-09-09｜Philip 授權來源：`PHILIP-AI-WORKFLOW-REQUIREMENTS.md` 第 0 及 16 節（review → 必要重整 → 本機 apply → 驗收）｜修改位置：`C:/Users/phili/OneDrive/Documents/GitHub/ai-setup2`

## 0. 本輪結論

- **本輪唔係停喺 preview。** 第 0.1A 節明確取代咗舊 kit「只准 A 覆核／一律不准本機 apply」嘅階段限制，所以本輪完成咗 3.1.3 嘅 release run 並且真正執行 `bootstrap --apply`，將部署副本由 **3.0.10 升到 3.1.3**。舊限制入面「唔 push／唔 remote merge／唔 deploy 客戶 production」嗰半仍然有效，本輪一律冇做。
- **最重要嘅發現唔係新 bug，而係部署副本落後。** 3.0.10 部署副本仲行緊被 Philip 2026-09-08 決定取代咗嘅 Cursor 兩條 line 固定 model 政策；3.1.3 原稿本身已經啱。所以本輪選擇「完成 release run 然後 apply」，唔重寫 engine、唔推倒重來（第 0.3、第 12 節）。
- **原本上唔到 3.1.3 嘅真正原因**：3.1.3 嘅 release run 做到一半停咗，`evidence/reverification/results.json` 喺 SHA256SUMS 寫完之後先再生成，令 `verify-package` = `BLOCKED`。呢個正正係 memory 入面記低嗰條教訓（唔好喺 manifest 之後再改被引用嘅證據檔）再一次發生。

## 1. 版本固定

| 項目 | 值 |
|---|---|
| 版本 | 3.1.3（`PACKAGE-MANIFEST.json`） |
| 本輪之前部署副本 | 3.0.10（`~/.ai-dev-workflow/bootstrap.json`），`kit_verification` = `PACKAGE_BYTES_VERIFIED`，`managed_drift` 空 |
| 本輪之後部署副本 | 3.1.3 |
| 3.1.2 → 3.1.3 engine 改動 | 見 `docs/CHANGELOG.md`（R15-01～R15-03），本輪冇再改 engine |
| 本輪改嘅檔案 | `docs/SOURCE-COVERAGE.md`（Fable PDF 定位更正）、`evidence/`（run 輸出、`TEST-RESULTS.json`、`RELEASE-STATUS.md`、`reverification/results.json`、本報告） |
| 不變 | `engine/**`、`config/**`、`templates/**`、`skills/**`、`workflow.py`、`docs/*.csv`、`examples/**`、`tests/**` |

## 2. 盤點：需求 → 實際現況 → 差距

（見正文表格）

## 3. 備份與可恢復性

備份根目錄：`C:/Users/phili/.ai-workflow-backups/2026-09-09-claude-review-reset/`（230 MB）

| 內容 | 來源 | 核實 |
|---|---|---|
| `ai-dev-workflow/` | `~/.ai-dev-workflow`（除 venv、venv311） | catalog 560 檔、sources 7371 檔，數目相符 |
| `claude/` | `settings.json`、`CLAUDE.md`、`.claude.json`、`agents/`、`skills/`、兩個舊 .bak | skills 70 檔、agents 8 檔相符 |
| `codex/` | `AGENTS.md`、`agents/`、`config.toml` | agents 8 檔相符 |
| `cursor/` | `agents/`、`cli-config.json` | — |
| `ai-setup2-source/` | 成個未 commit 嘅原稿樹 | `workflow.py`、`SHA256SUMS` byte-identical |

**唔係只聲稱備份**：10/10 抽樣檔案 SHA-256 完全相同；另做咗還原演練 —— 將備份嘅 `kit/` 複製到臨時目錄再跑 `verify-package`，得到 `PACKAGE_BYTES_VERIFIED`（49 檔，3.0.10）。即係話真係還原得返。

還原方法：將 `.ai-workflow-backups/2026-09-09-claude-review-reset/ai-dev-workflow/` 覆蓋返 `~/.ai-dev-workflow/`（venv 由 `requirements.txt` 重建）；Claude／Codex／Cursor 設定同理逐個子目錄覆蓋。

**冇刪過**：登入憑證、chat history、client project、catalog、sources、live-evidence、local-evidence、舊 findings、失敗證據，全部原樣保留。唯一刪除係我自己今個 session 喺原稿樹建立嘅 `.ai/` 暫存目錄（只得我自己一份 checkpoint，已搬去 `~/.ai-dev-workflow/SETUP-CHECKPOINT.json`）。

## 2. 盤點：需求 → 實際現況 → 差距 → 處置

| # | 需求 | 盤點到嘅實際情況（證據） | 處置 |
|---|---|---|---|
| G1 | 第 4 節、U06、U10：Cursor Auto-only，舊規則唔可以喺背後阻止 Auto | **部署副本仲係舊政策。** `~/.ai-dev-workflow/CURSOR-USER-RULE.txt` 寫住「Cursor日常用Grok（現時grok-4.6）…**唔用Auto mode做可重現工作**」；`~/.ai-dev-workflow/kit/config/roles.json` 八個 pw-* role 全部釘死（grok-4.6／gpt-5.6-sol／claude-opus-5）；`~/.cursor/agents/pw-researcher.md` 寫 `model: grok-4.6[effort=high]`。原稿 3.1.3 全部已經係 `cursor-auto`／`default`／`model: inherit` | **已修**：apply 3.1.3。呢個係本輪最主要嘅修正 |
| G2 | 第 16 節：要真正 apply，唔可以停喺 preview | `verify-package` = `BLOCKED: package file modified/missing: evidence/reverification/results.json`（listed `fd6ef4e1…`，實際 `9c20a4c4…`）。另外 `RELEASE-STATUS.md` 仲有 `RELEASE_RUN_SUMMARY`／`RELEASE_RUN_DETAIL` 兩個未填 placeholder，`TEST-RESULTS.json` 仲寫住 3.1.2，`r15-tests-on-3.1.2-snapshot.txt` 未入 SHA256SUMS | **已修**：重跑 release run，重生成 `results.json`，填返 placeholder，更新 TEST-RESULTS，再 `package-manifest --version 3.1.3` |
| G3 | 第 6.1 節、U02：Claude／Codex 共用同一份能力來源 | 唔係缺陷。`~/.codex/skills` 唔存在係正常 —— 共用鏡像喺 `~/.agents/skills`，同 `~/.claude/skills` **逐 byte 相同**（70 檔、21 skills、0 drift，全樹 SHA-256 對過）。Codex 另外經 `~/.codex/AGENTS.md`（同 global AGENTS.md 完全一樣）指向 `CATALOG-INDEX.md` | 保留現狀 |
| G4 | 第 4 節、U06 | Cursor 本機記錄 `globalStorage/state.vscdb` 嘅 `cursor/initialModelAppliedConfig` = `{"selectedModels":[{"modelId":"grok-4.6","parameters":[{"id":"effort","value":"high"}]}]}`。**限制**：呢個 key 記嘅係「曾經 apply 過嘅 initial config」，唔一定等於而家 picker 嘅即時值；Cursor 嘅 user rules 同 picker 可能 account-side sync，本機讀唔到 | **要 Philip 做**：喺 Cursor picker 揀 Auto，並重貼新版 User Rule。屬平台真人操作，我做唔到 |
| G5 | 第 4 節 binding | `availability.json` 只有 `cursor:grok-4.6`／`gpt-5.6-sol`／`claude-opus-5`（2026-09-08 固定 route），**冇 `cursor:cursor-auto`**。3.1.3 之後，bundle 入面嘅 Cursor agent 會被 gate 拒絕（case A05），直到記錄一次真實 Auto selector probe | 呢個係 gate 正常運作，唔係 regression。要 Philip 做一次 Auto probe |
| G6 | 第 3.2 節、U05：Codex 可以做 CLI dispatch | `C:/Users/phili/AppData/Local/Programs/OpenAI/Codex/bin` 係指向 `~/.codex/packages/standalone/current/bin` 嘅 symlink，而該路徑**唔存在**，所以 `codex` 唔喺 PATH（`doctor` 亦報 `"codex": null`）。真正可用嘅係 `~/.codex/.sandbox-bin/codex.exe`（codex-cli **0.153.4**，auth mode `chatgpt`，websocket connected） | 報告，未修。修 shim 屬 Codex installer 範圍，唔喺 workflow kit 之內；本輪一律用絕對路徑呼叫 |
| G7 | 第 2、5 節：日常 Codex = Terra medium；唔需要每個機械工作都用最重模型 | `~/.codex/config.toml`：`model = "gpt-6-astra"`、`model_reasoning_effort = "xhigh"`、`service_tier = "priority"`，即係**每個** Codex session 預設都用最重模型最高 effort。Kit 嘅 snippet 係 `gpt-5.6-terra`／medium，但只喺 `--profile pw` 之下生效 | **交返 Philip 決定**，我冇改。調低會縮減佢自己設定嘅能力，第 0.1A 節要求先問 |
| G8 | 第 15 節：優先定位本機已保存 PDF，唔好要 Philip 重複下載 | `docs/SOURCE-COVERAGE.md` 同 `RELEASE-STATUS.md` 都寫住「PDF 取得失敗」。**但份 PDF 一直喺本機**：`C:/Users/phili/Downloads/Claude Fable 5.pdf`，16,397,488 bytes，SHA-256 `b0d59edc7a60eef32a879c13d713cce60c3fefd7e6b5183afdc8b835af3c8c39`，2026-09-05 已存在。我直接讀封面核實係《System Card: Claude Fable 5.1 & Claude Mythos 5.1》（Anthropic，2026-09-01） | **已修**：ledger 記低位置同 hash。只核實咗封面身分，**未讀全文**，所以任何 benchmark／ranking 結論仍然冇依據；Mythos 維持 disabled |
| G9 | 第 0.2 節：hooks 會唔會拖慢或干擾、有冇不必要資料分享 | 十二個 hook event（包括 PreToolUse／PostToolUse）全部行同一段 base64 PowerShell，call `~/.orca/agent-hooks/claude-hook.cmd`。份 script 存在、Orca.exe 亦真係安裝咗，所以係活嘅整合唔係死 hook。喺 Orca 以外佢只係 `echo {}` 就 exit，但每次 tool call 仍然開兩個 process。資料只送去 `127.0.0.1` 加 Orca 自己嘅 port／token，**唔係外部分享** | 報告，唔郁。屬 Philip 用緊嘅工具，刪咗就係縮減能力 |
| G10 | 第 6.3 節：同名／同功能重複啟用要處理 | App／plugin 內建 skill 同 curated catalog 有重疊：`marketing:seo-audit` 同 catalog `seo-audit` **同名**；`design:accessibility-review` ↔ `accessibility`；`marketing:content-creation` 同 `marketing:draft-content` 互相重複又同 `copywriting` 重疊；`anthropic-skills:skill-creator` 同 `skill-creator:skill-creator` 係同一個 skill 兩個來源 | 報告，唔郁。呢啲係 app／plugin 內建，唔屬 kit 管理範圍；要收窄就係另一個決定 |
| G11 | 第 0.2 節：MCP 是否失效 | `plugin:github:github` MCP `AUTH_HEADER_REJECTED`（HTTP 401）。**但唔等於冇 GitHub 能力**：`gh` CLI 2.94.0 已登入 `philipc1201`，scopes `gist, read:org, repo, workflow`，可以做 PR／issue／API。另外 chrome-devtools／pdf／playwright 三個 MCP 今個 session CONNECT_TIMEOUT | 報告。GitHub 用 `gh` 頂住；MCP token 要 Philip 喺互動 session 重新授權 |

## 4. 本輪 release run（實際輸出，唔係手填）

| 執行 | 結果 | 證據 |
|---|---|---|
| `workflow.py test`，Python 3.13.14 | **276 個：0 failures、0 errors、1 skipped**，exit 3，792.183s | `evidence/all-test-run.txt` |
| `workflow.py test`，Python 3.11.15 | **276 個：0 failures、0 errors、1 skipped**，exit 3，549.678s | `evidence/all-test-run-py311.txt` |
| 唯一 skip | `test_symlink_escape_rejected`（本機冇 symlink 權限）。照報 skipped，唔當 pass；exit 3 就係因為佢 | 兩份 log |
| 新增反例 `tests/test_fix_r15.py` | 11 個全綠（R15-01 5 個、R15-02 3 個、R15-03 3 個）。276 = 3.1.2 嘅 265 加呢 11 個 | `evidence/all-test-run.txt` |
| `tests.test_control` | 46/46，exit 0 | `evidence/control-test-run.txt` |
| `tests.test_browser` | 10/10，真 Playwright Chromium build 1200，exit 0 | `evidence/browser-test-run.txt` |
| A01–A09 反例重跑 | `ALL_EXPECTATIONS_MET`，exit 0 | `evidence/reverification/results.json` |

**兩個重要修正（相對上一次 run）**：
1. 第一次跑冇 set `PW_BROWSER`，十個 browser test 全部 skip，變成 11 個 skip。已 set 返 chromium-1200 重跑，browser 真係行過。
2. 中途我改咗 `docs/SOURCE-COVERAGE.md`，令 run 唔再對應最終樹，所以**全部重跑一次**。上面嘅數字係對住最終凍結源樹嘅 run。

## 4A. Release run 為何之前壞咗（G2 根因）

`write_package_manifest()` 掃成個樹寫 `PACKAGE-MANIFEST.json` 同 `SHA256SUMS`。上一輪喺 manifest 寫完（13:56）之後先再生成 `evidence/reverification/results.json`（14:01），於是 listed hash `fd6ef4e1…` 對唔到實際 `9c20a4c4…`，`verify-package` 直接 BLOCKED，`bootstrap` 亦拒絕。同一個樹仲有 `r15-tests-on-3.1.2-snapshot.txt` 未入 SHA256SUMS。

**規則**：`package-manifest` 一定要係最後一步 —— 所有 evidence、報告、文件寫晒之後先跑。今輪順序：測試 → 反例 → TEST-RESULTS → RELEASE-STATUS → 本報告 → `package-manifest` → `verify-package` → `bootstrap --apply`。

（我今個 session 亦一度喺原稿樹建立咗 `.ai/CURRENT-STATE.json`，發現佢會被 `rglob` 掃入 package 之後即刻移走，改放 `~/.ai-dev-workflow/SETUP-CHECKPOINT.json`。同一個陷阱，差啲再中一次。）

## 5. 分層驗收（唔合併成一個假 PASS）

| 層 | 做咗乜 | 結果 |
|---|---|---|
| 靜態檔案 | `verify-package`（UTF-8 同 `-X utf8=0` 兩次），源樹同部署副本 | 見第 4 節 |
| 程式測試 | `workflow.py test`，Python 3.13.14 同 3.11.15，`PW_BROWSER` 指向 ms-playwright chromium-1200 | 見第 4 節 |
| 反例重現 | `reverify_A01_A09.py` 重跑 A01–A09 | 見第 4 節 |
| Native 載入（Claude） | 呢個 session 本身就係證據：21 個 global skills 有 20 個出現喺 model-facing skill list（`grill-me` 因為 `disable-model-invocation: true` 屬 user-only wrapper，唔會出現，係設計如此），8 個 `pw-*` agent 全部可調用 | PASS（載入層） |
| Native 載入（Codex） | `codex doctor`（`~/.codex/.sandbox-bin/codex.exe`，0.153.4）：config loaded、auth `chatgpt`（**冇** stored API key）、5 個 MCP server、sandbox restricted、websocket connected | PASS（載入層） |
| Native 載入（Cursor） | 讀唔到。Cursor 嘅 user rules／picker 現值本機讀唔到（account-side），只讀到舊嘅 applied config | **NOT_RUN**，要 Philip 喺 UI 做 |
| 訂閱／收費 | `~/.claude.json`：`organizationType = claude_max`、`organizationRateLimitTier = default_claude_max_20x`、`hasExtraUsageEnabled = false`、`billingType = stripe_subscription`。Codex：auth mode `chatgpt`、`stored API key = false` | PASS —— 冇 API key、冇 overage、冇加購（U13） |
| 模型實際行為 | 冇跑。本輪冇 model call | **NOT_RUN** |
| 完整 project pilot | 冇跑 | **NOT_RUN** |

**唔可以當成通過嘅嘢**：Cursor Auto 未有真實 probe；模型行為未測；U03／U04／U08／U09 嘅完整 pilot 未做。呢啲照原樣列出，唔會因為程式測試綠色就當佢哋過咗。

## 6. 未完成／受阻項目同最少下一步

| 項目 | 現況 | 最少下一步 |
|---|---|---|
| Cursor Auto 未生效 | picker 本機記錄仍係 grok-4.6 high；`cursor:cursor-auto` binding 未存在 | Philip：Cursor picker 揀 Auto → 重貼 `~/.ai-dev-workflow/CURSOR-USER-RULE.txt`（apply 之後嘅新版）→ 做一次 Auto probe → 記 `record-binding --platform cursor --model cursor-auto --efforts default --selector auto` |
| Codex CLI 唔喺 PATH | shim symlink 指向唔存在嘅路徑 | 重裝／修 Codex CLI shim，或者將 `~/.codex/.sandbox-bin` 加入 PATH |
| GitHub MCP 401 | token 被拒 | 喺互動 session 重新授權；期間用 `gh` CLI |
| Codex 預設 Astra xhigh | 同 Philip 自己嘅「日常 Terra medium」契約唔一致 | Philip 決定要唔要調返；我冇擅自改 |
| 模型行為／完整 pilot | 未做 | 揀一個真實細 project 行一次 U03 或 U04 |

## 7. 對「測試儀式」嘅建議（第 12 節）

Philip 明確講過「每次改文件都重跑兩個 Python 全套、browser、control 再全部 release」唔係佢嘅目標。本輪之所以照做，係因為呢一次係真正 deploy 前嘅 gate，而且 `verify-package` 本身壞咗要修好。建議之後：**只改文件／evidence 就跑 documents 相關 module 加 `verify-package`；改 engine 先跑全套雙 interpreter。** 呢個唔會減弱保護，因為 `verify-package` 同 bootstrap preflight 先係真正阻止壞 bytes 落地嘅嘢。

## 8. Philip 之後嘅最少操作

| 情境 | 做乜 |
|---|---|
| 一次性 global setup | **已經做完**（本輪 apply 3.1.3）。除非換機，唔使再做 |
| 每個新 repo 一次 | 喺 kit 目錄：`python workflow.py init --repo <repo> --mode cross-platform-triad --platform claude`（或 `--platform codex`），再 `python workflow.py profile --repo <repo> --kind website`（social 用 `--kind social`，一般開發用 `general`，單平台用 `single-primary-dispatch`） |
| 日常開工 | 直接講你要做乜。AI 會讀 `~/.ai-dev-workflow/CATALOG-INDEX.md` 提一個有推薦答案嘅 bundle，唔會 preload 成個 catalog，亦唔使你記 skill 名 |
| 新 session／新 branch | 唔使重裝。讀 `.ai/SETUP-STATE.json` → `.ai/local/PROMOTED.json` → `.ai/CURRENT-STATE.json` 就接得返 |
| 換主控（Claude ↔ Codex） | 用 `cross-platform-handoff` skill；brief、已批准方向、matrix、SHA、writer／reviewer 一齊帶過去，唔重問已答過嘅 Grilling |
| 想被追問清楚 | `/grill-me`（手動入口，`grilling` 係引擎） |

## 9. 唔屬於本輪、亦冇做過嘅嘢

`git push`、remote merge、客戶 production deploy、公開發佈、開 API 收費／BYOK／overage／加購、刪除登入憑證／chat history／client project／舊 findings／失敗證據、遞迴派 worker、改 Philip 自己嘅 Codex 預設模型。呢啲要另外提出同批准。

本輪亦**冇做過任何 model call**（Codex CLI 只用咗 `--version`、`--help`、`doctor` 呢啲本機診斷指令）。
