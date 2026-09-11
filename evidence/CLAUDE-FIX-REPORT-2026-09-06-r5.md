# Workflow Kit 3.0.5 — Claude 第五輪修正報告（回應 Codex 2026-09-06 部署交接覆核 H1）

2026-09-06｜Philip｜修改位置：`C:/Users/phili/OneDrive/Documents/GitHub/ai-setup2`

## 0. 結論與狀態

- Codex 對 3.0.4 嘅覆核：程式修正通過、R3-01 關閉；部署交接覆核新增原生設定載入測試，發現 H1（P1）：installer 生成嘅 `CODEX-CONFIG-SNIPPET.toml` 用 `approval_policy = "untrusted"`，本機 Codex CLI 0.153.3 載入 config 時拒絕（`no longer supported; remove this setting`）。本輪已修正 source（改為 `on-request`），3 個回歸測試，並以 Codex 保存嘅 3.0.4 快照證明呢啲測試喺舊版全部失敗。
- 保留已確認 workflow 同 94 項 registry：`config/registry.json`、`skills/**`、docs CSV 仍係原 bytes。`engine/core.py`、`gates.py`、`catalogue.py`、`workers.py`、`workflow.py` 本輪冇改。
- **仍只修套件**：未 `bootstrap --apply`、未 fetch upstream、未改全域設定；未 commit／push（HEAD `76a0726`，套件檔案 untracked）。真實 home 冇任何改動（舊 `~/.codex/AGENTS.md` 仍在，`.bak`、`pw.config.toml`、`bootstrap.json` 都未存在）。
- 狀態：`INSTALLER_TESTED`（Windows 11，Python 3.13.14 同 3.11.15）= 通過但各 1 個 skipped；`SOURCES_REVIEWED`、`PLATFORMS_READY`、`PROJECT_RELEASE_READY` 未達成。

## 1. 版本固定

| 項目 | 值 |
|---|---|
| 版本 | 3.0.5（`PACKAGE-MANIFEST.json`） |
| SHA256SUMS SHA-256 | 以最終 `SHA256SUMS` 為準（本報告寫入後會再重生成一次；固定值見交付訊息） |
| PACKAGE-MANIFEST.json SHA-256 | 同上 |
| 3.0.4 → 3.0.5 改動 | `engine/install.py`（`agent_files` 嘅 snippet bytes：`approval_policy = "on-request"`，加兩行註解）；`tests/test_fix_rereview.py`（新增 `H1CodexApprovalPolicy` 3 個）；`00-開始.md`、`README.md`、`01-SETUP.md`、`02-NATIVE-VERIFY.md`、`docs/CHANGELOG.md`、`evidence/RELEASE-STATUS.md`、`evidence/*.txt`／`TEST-RESULTS.json`（實際 run 重生成）、`evidence/reverification/results.json`（重跑）、`evidence/reverification/h1-tests-on-3.0.4-snapshot.txt`、本報告 |
| 基準 | Codex 保存嘅 3.0.4 快照（`workflow-review-3.0.4/snapshot`）；Codex handoff 證據 `handoff-native-check-2026-09-06-v2.json` |

## 2. H1 處理

| Codex 重現 | Claude 核對 | 修正 | 回歸測試 |
|---|---|---|---|
| 以 AST 抽出 `install.py` 嘅 snippet bytes，喺三個獨立 `CODEX_HOME` 用本機 codex.exe 0.153.3 跑 `features list`：原樣 snippet exit 1（`approval_policy = "untrusted" is no longer supported; remove this setting`）；改 on-request exit 0；無效值 exit 1（`unknown variant`，證明有讀 config） | Claude 執行 codex.exe 被 auto-mode classifier 擋住，所以冇重跑 probe；改為唯讀 grep codex.exe binary，確認同一句拒絕訊息存在，並確認 binary 仍列 `--ask-for-approval never`（runner argv 用嘅值）同 parse 層仍接受 `on-request` | `agent_files` 嘅 snippet 改為 `approval_policy = "on-request"`，其餘三個 key 不變；改 source，唔喺 runtime 偷改 generated 檔案 | `test_generated_snippet_uses_a_loadable_interactive_policy`：generated snippet 只含四個 override、policy 係 on-request、model/effort 同 account-plan `codex_primary` 一致；kit 寫出嘅所有 Codex TOML 冇 `untrusted` policy |
| 「四個 snippet key 全部有效」唔足以證明可用（schema 有名，runtime 拒值） | 同意；本輪文件同測試都以「載入實測」為驗收 | `02-NATIVE-VERIFY.md` Codex 段加 `codex --profile pw features list` 必須 exit 0 嘅實測步驟 | `test_bootstrap_writes_the_loadable_snippet_and_no_untrusted_codex_file`：temp home `bootstrap --apply` 後 snippet 係 on-request，`.codex/**/*.toml` 全部 parse 並冇 untrusted，再 preview 零 conflict |
| 文件要同 generated 值一致 | — | `01-SETUP.md` B 步寫明四個值、拒絕原因、profile 檔案嘅範圍 | `test_setup_documents_match_the_generated_policy`：01-SETUP／02-NATIVE-VERIFY 必須含 `approval_policy = "on-request"` 同拒絕原因 |

**紅色證據**（`evidence/reverification/h1-tests-on-3.0.4-snapshot.txt`）：將 3.0.5 嘅 `tests/test_fix_rereview.py` 放入 Codex 3.0.4 快照嘅副本（`engine/` 同快照 `diff -r` 相同，`01-SETUP.md` 相同），副本 manifest 重生成以免 3.0.4 嘅 `checksum-mismatch` guard 掩蓋缺口。3 個測試全部失敗（snippet 同 bootstrap 輸出都係 `untrusted`；01-SETUP 冇寫 loadable 值）。3.0.5 上 3 個全部通過。

## 3. Codex 其他要點嘅處理

- **profile 範圍**：`~/.codex/pw.config.toml` 只影響明確 `--profile pw` 嘅 CLI session。Desktop app 新任務同本包 dispatch runner（`engine/workers.py` 明確傳 `-a never --sandbox ... -m <model> -c model_reasoning_effort=...`，唔經 profile）各自要驗證。文件已按此改寫，唔會將「檔案已建立」寫成「所有入口已切換」。
- **service_tier**：snippet 冇覆寫，pw profile 會繼承 config.toml 嘅 `priority`（Fast mode；官方標示 GPT-5.6／GPT-6 Astra 為 Standard 嘅 2.5 倍 credits）。本輪唔加 `service_tier` 落 snippet（屬成本政策決定，唔係本 finding 嘅修正範圍）；E 步要記錄實際生效 tier，如果預算要 Standard，由 Philip 明確選擇後再驗證。
- **worker argv**：維持 `-a never`；0.153.3 global help 仍列 `--ask-for-approval never`。binary 另有「requirements 唔容許時 `never` 不可用」訊息，屬 managed requirements 情況，本機冇 managed config。native 行為仍 NOT_RUN。
- **classifier 阻擋**：屬 Claude 執行權限，唔係 kit 缺陷；本輪冇繞過。B 步由 Philip 手動執行或加 Bash allow rule 後由 Claude 執行。
- **01-SETUP 路徑數**：3.0.4 preview 對真實 home 係 88 條 will_write（3.0.1 起多咗五個 test 檔），文件由 83 改正為 88。

## 4. Windows 實測（本輪）

| 執行 | 結果 | 證據 |
|---|---|---|
| Python 3.13.14，`workflow.py test` | 218 個：0 failures、0 errors、1 skipped；exit 3 | `evidence/all-test-run.txt`、`TEST-RESULTS.json` |
| Python 3.11.15，`workflow.py test` | 218 個：0 failures、0 errors、1 skipped；exit 3 | `evidence/all-test-run-py311.txt`、`TEST-RESULTS.json` `additional_runs` |
| control 模組 | 46/46 | `evidence/control-test-run.txt` |
| browser 模組（Chromium build 1200） | 10/10 | `evidence/browser-test-run.txt` |
| A01–A09 反例 | 9/9 ALL_EXPECTATIONS_MET | `evidence/reverification/results.json` |
| H1 測試對 3.0.4 快照 | 3/3 失敗（預期）；對 3.0.5 3/3 通過 | `evidence/reverification/h1-tests-on-3.0.4-snapshot.txt` |
| `verify-package`（UTF-8 同 cp1252） | PACKAGE_BYTES_VERIFIED（見最終 SHA256SUMS） | — |

Skipped 仍係 `test_symlink_escape_rejected`（無 symlink 權限）；`workflow.py test` 因此 exit 3。原生 config 載入實測（codex.exe）本輪由 Codex 獨立 probe 提供，Claude 冇重跑。

## 5. 未完成項目／已知限制（唔算通過）

1. 62 個 upstream skills（11 個 repo／commit）未 fetch、未 curator review：`SOURCES_REVIEWED` 未達成。
2. 三平台 native 驗收 `NOT_RUN`；`bootstrap --apply` 未執行；Philip 批准嘅四項部署決定同 global／plugin 遷移未執行。
3. `test_symlink_escape_rejected` skipped；Linux／macOS 未跑。
4. `codex --profile pw` 對 3.0.5 snippet 嘅實際載入、Desktop 生效設定、實際 service tier：E 步 live evidence。
5. F10 維持「保留原行為／待需求確認」。
6. postcheck 仍不列舉 `.git/**`；`external_references` 係 heuristic。

## 6. 覆核指引（Codex）

```text
cd C:/Users/phili/OneDrive/Documents/GitHub/ai-setup2
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe workflow.py verify-package
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe -X utf8=0 workflow.py verify-package
set PW_BROWSER=C:\Users\phili\AppData\Local\ms-playwright\chromium-1200\chrome-win64\chrome.exe
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe workflow.py test          (預期 218 run，0 fail，0 error，1 skipped，exit 3)
C:/Users/phili/.ai-dev-workflow/venv311/Scripts/python.exe workflow.py test       (Python 3.11.15，預期相同)
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe -m unittest tests.test_fix_rereview.H1CodexApprovalPolicy -v
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe evidence/reverification/reverify_A01_A09.py   (預期 ALL_EXPECTATIONS_MET)
```

- H1 原生覆核：將 Codex 自己嘅 `handoff-native-check-2026-09-06.py` 指向 3.0.5 固定副本嘅 `engine/install.py` 重跑；預期 `installer-exact` exit 0（列出 features），`invalid-control` 仍 exit 1。呢個係 Claude 做唔到嘅一步（classifier），請 Codex 實測。
- 任何 bootstrap／init 探測用 `--home <temp>` 或 temp repo；請勿對真實 home 跑 `bootstrap --apply`。

## 7. B 步交接（Codex 覆核 3.0.5 通過後先做）

順序同 2026-09-06 早前交畀 Philip 嘅六個指令一樣（改名備份 → preview 零 conflict → `bootstrap --apply` → 部署副本 `verify-package` → `doctor` → `cp ~/.ai-dev-workflow/CODEX-CONFIG-SNIPPET.toml ~/.codex/pw.config.toml`）；最後一步必須用 3.0.5 部署出嚟嘅 snippet，3.0.4 嘅 snippet 會令 `codex --profile pw` 開唔到。之後由 Claude 接手 C 步（fetch、62 項 curator review、activate-core、index、doctor）、plugin disable（先展示 diff）同 D 步 checkpoint。

## 勘誤（3.0.6，2026-09-06）

Codex 覆核 3.0.5 後確認 H1 修正有效，但指出本報告第 2 節同 `02-NATIVE-VERIFY.md` 所寫嘅 `codex --profile pw features list` 唔可以用：0.153.3 嘅 `--profile` 只適用於 runtime commands 同 `codex mcp`，`features list` 會先 exit 1（H2 P2）。3.0.6 改為 Codex 已實測嘅 `codex --profile pw mcp list`，見 `CLAUDE-FIX-REPORT-2026-09-06-r6.md`。第 6 節 Codex 自己 probe 用 `CODEX_HOME` + `features list` 測 base config 嘅做法不受影響。
