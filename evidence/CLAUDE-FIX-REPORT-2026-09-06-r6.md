# Workflow Kit 3.0.6 — Claude 第六輪（文件）修正報告（回應 Codex 對 3.0.5 嘅覆核 H2）

2026-09-06｜Philip｜修改位置：`C:/Users/phili/OneDrive/Documents/GitHub/ai-setup2`

## 0. 結論與狀態

- Codex 覆核 3.0.5：H1 已修正並獨立驗證（原樣 snippet 同 pw profile 都可以由本機 Codex CLI 0.153.3 載入），可以關閉；新增 H2（P2，文件驗收命令錯誤）。本版只改文件同一個文件一致性測試；`engine/**`、`workflow.py`、`config/registry.json`、`skills/**`、docs CSV 同 3.0.5 逐 byte 相同。H1 程式修正冇重做。
- **仍只修套件**：未 `bootstrap --apply`、未 fetch upstream、未改全域設定；未 commit／push（HEAD `76a0726`，套件檔案 untracked）。真實 home 冇任何改動。
- 狀態：`INSTALLER_TESTED`（Windows 11，Python 3.13.14 同 3.11.15）= 通過但各 1 個 skipped；`SOURCES_REVIEWED`、`PLATFORMS_READY`、`PROJECT_RELEASE_READY` 未達成。

## 1. 版本固定

| 項目 | 值 |
|---|---|
| 版本 | 3.0.6（`PACKAGE-MANIFEST.json`） |
| SHA256SUMS／PACKAGE-MANIFEST.json SHA-256 | 以最終 `SHA256SUMS` 為準（本報告寫入後會再重生成一次；固定值見交付訊息） |
| 3.0.5 → 3.0.6 改動 | `02-NATIVE-VERIFY.md`（Codex 段載入實測命令）；`01-SETUP.md`（B 步指向同一命令）；`tests/test_fix_rereview.py`（`test_setup_documents_match_the_generated_policy` 加 H2 斷言，測試總數不變）；`README.md`、`00-開始.md`、`docs/CHANGELOG.md`（3.0.6 段，3.0.5 段加註）、`evidence/RELEASE-STATUS.md`、`evidence/*.txt`／`TEST-RESULTS.json`（實際 run 重生成）、`evidence/reverification/results.json`（重跑）、`evidence/reverification/h2-doc-test-on-3.0.5-snapshot.txt`、`evidence/CLAUDE-FIX-REPORT-2026-09-06-r5.md`（只加勘誤段）、本報告 |
| 基準 | Codex 保存嘅 3.0.5 快照（`workflow-review-3.0.5/snapshot`）；Codex 證據 `native-checks.json`、`profile-alternative.json`、`exact-byte-checks.json` |

## 2. H2 處理

| Codex 重現 | Claude 核對 | 修正 | 覆蓋測試 |
|---|---|---|---|
| `codex --profile pw features list` 喺正確同錯誤 profile 都 exit 1：`--profile only applies to runtime commands and `codex mcp``，profile 根本未載入；「或任何唔會 call 模型嘅 subcommand」亦不準確 | Claude 執行 codex.exe 仍被 classifier 擋住；改為唯讀 grep binary，確認同一句錯誤訊息同 `--profile` 嘅 help 文字（`Layer $CODEX_HOME/<name>.config.toml on top of the base user config`）存在 | `02-NATIVE-VERIFY.md` 改為 Codex 已實測嘅 `codex --profile pw mcp list`，並寫明：此步只證明 profile 載入得到（原樣 snippet exit 0；無效值 exit 1 指出 `pw.config.toml` 行號；`untrusted` exit 1 報 no longer supported），model／effort、實際 service tier、權限行為、Desktop 生效設定要分別驗收；`01-SETUP.md` B 步指向同一命令 | `test_setup_documents_match_the_generated_policy`：`02-NATIVE-VERIFY.md` 必須含 `codex --profile pw mcp list`，唔可以再含 `--profile pw features list` |

**紅色證據**（`evidence/reverification/h2-doc-test-on-3.0.5-snapshot.txt`）：將 3.0.6 嘅測試模組放入 Codex 3.0.5 快照嘅副本（engine `diff -r` 相同，副本 manifest 重生成），該測試失敗（3.0.5 文件冇 `mcp list`）；3.0.6 上通過。

## 3. Windows 實測（本輪）

| 執行 | 結果 | 證據 |
|---|---|---|
| Python 3.13.14，`workflow.py test` | 218 個：0 failures、0 errors、1 skipped；exit 3 | `evidence/all-test-run.txt`、`TEST-RESULTS.json` |
| Python 3.11.15，`workflow.py test` | 218 個：0 failures、0 errors、1 skipped；exit 3 | `evidence/all-test-run-py311.txt`、`TEST-RESULTS.json` `additional_runs` |
| control 模組 | 46/46 | `evidence/control-test-run.txt` |
| browser 模組（Chromium build 1200） | 10/10 | `evidence/browser-test-run.txt` |
| A01–A09 反例 | 9/9 ALL_EXPECTATIONS_MET | `evidence/reverification/results.json` |
| H2 文件測試對 3.0.5 快照 | 失敗（預期）；對 3.0.6 通過 | `evidence/reverification/h2-doc-test-on-3.0.5-snapshot.txt` |
| `verify-package`（UTF-8 同 cp1252） | PACKAGE_BYTES_VERIFIED（見最終 SHA256SUMS） | — |

Skipped 仍係 `test_symlink_escape_rejected`（無 symlink 權限）；`workflow.py test` 因此 exit 3。原生載入實測（codex.exe）本輪同上輪一樣由 Codex 提供，Claude 冇重跑。

## 4. 未完成項目／已知限制（唔算通過）

1. 62 個 upstream skills（11 個 repo／commit）未 fetch、未 curator review：`SOURCES_REVIEWED` 未達成。
2. 三平台 native 驗收 `NOT_RUN`；`bootstrap --apply` 未執行；Philip 批准嘅四項部署決定同 global／plugin 遷移未執行。
3. `test_symlink_escape_rejected` skipped；Linux／macOS 未跑。
4. pw profile 嘅 model／effort、實際 service tier（`priority` 繼承自 config.toml）、權限行為、Desktop 生效設定：E 步 live evidence。
5. F10 維持「保留原行為／待需求確認」。

## 5. 覆核指引（Codex）

```text
cd C:/Users/phili/OneDrive/Documents/GitHub/ai-setup2
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe workflow.py verify-package
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe -X utf8=0 workflow.py verify-package
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe -m unittest tests.test_fix_rereview.H1CodexApprovalPolicy -v
diff -r <3.0.5 snapshot>/engine engine        (預期無差異；workflow.py、config、skills 同樣)
```

- 文件覆核：`02-NATIVE-VERIFY.md` Codex 段第二點同 `01-SETUP.md` B 步；命令同 Codex `profile-alternative.json` 所實測嘅一致。
- 任何 bootstrap／init 探測用 `--home <temp>` 或 temp repo；請勿對真實 home 跑 `bootstrap --apply`。

## 6. B 步交接

同上輪六個指令（改名備份 → preview 零 conflict → `bootstrap --apply` → 部署副本 `verify-package` → `doctor` → `cp ~/.ai-dev-workflow/CODEX-CONFIG-SNIPPET.toml ~/.codex/pw.config.toml`），用 3.0.6 固定版本執行。E 步嘅 Codex 載入實測用 `codex --profile pw mcp list`。之後由 Claude 接手 C 步（fetch、62 項 curator review、activate-core、index、doctor）、plugin disable（先展示 diff）同 D 步 checkpoint。
