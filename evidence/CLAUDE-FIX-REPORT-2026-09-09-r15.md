# Workflow Kit 3.1.2 — Claude 第十五輪修訂報告（Codex 3.1.1 A 覆核 R14-01～R14-03）

> 更正（3.1.3，2026-09-09，Codex C15-01）：第 4 節第 1 點原本寫現有 Claude record 「已過 7 日」係錯。實測 `verified_at` 2026-09-06T14:20:46.125216+00:00，Codex 2026-09-09T04:56Z 核對時只過 2.61 日，7 日期限 2026-09-13T14:20:46Z 先到。已喺該點更正，其餘保留原樣。

2026-09-09｜Philip｜修改位置：`C:/Users/phili/OneDrive/Documents/GitHub/ai-setup2`

## 0. 結論與狀態

- Codex 對 3.1.1 嘅 A 覆核：固定 hash 吻合、全套 256 測試通過、R13-02／R13-04 CLOSED，但三個獨立反例重現（R14-01 逐 grant 證據／有效期、R14-02 partial catalog copy 回滾、R14-03 逐項 probe 清走 CLI 驗收）。本版逐項修正，每項有先紅後綠嘅反例。
- **停喺 apply preview**：3.1.2 未 `bootstrap --apply`（部署副本仍係 3.0.10）、未改全域設定、未 commit／push（HEAD `76a0726`）、冇 model call。Cursor 維持 Auto-only；config、templates、registry、skills、catalog、docs CSV、examples 同 3.1.1 逐 byte 相同。
- 狀態：`INSTALLER_TESTED`（Windows 11，Python 3.13.14 同 3.11.15）= 通過但各 1 個 skipped；`SOURCES_REVIEWED` 已達成；`PLATFORMS_READY`、`PROJECT_RELEASE_READY` 未達成；B 部分 NOT_RUN（等你批准同正式 apply）。

## 1. 版本固定

| 項目 | 值 |
|---|---|
| 版本 | 3.1.2（`PACKAGE-MANIFEST.json`） |
| SHA256SUMS／PACKAGE-MANIFEST.json SHA-256 | 見交付訊息（本報告寫入後重生成一次） |
| 基準 | Codex 保存嘅 3.1.1 快照（SHA256SUMS SHA-256 `0eef14354b27cb20c52bdfdad198e0513c590d4b3da33d4e9a4075f44eea8c98`） |
| 3.1.1 → 3.1.2 改動 | `engine/gates.py`（`grant_record`／`_proof_error`／`grant_error`／`cli_error`；execute block 逐 grant 核對）；`engine/workers.py`（dispatch 用 `cli_error`＋`grant_error`）；`engine/install.py`（`rmtree_force`、`Txn.rollback` 先刪 created folders＋還原後驗證＋統計、`stage_custom` staging＋`os.replace`）；`workflow.py`（`record-binding` grants 變 object 並逐項 carry forward、legacy／3.1.1 布林遷移到 record 自己嘅 proof、`cli_check` carry forward）；`tests/test_control.py`（fixture）、`tests/test_fix_r13.py`（斷言改讀 `granted`）、`tests/test_fix_binding_lifecycle.py`（regex）、`tests/test_fix_r14.py`（新，9 個）；`01-SETUP.md`、`02-NATIVE-VERIFY.md`、`docs/CHANGELOG.md`、`README.md`、`00-開始.md`、`evidence/RELEASE-STATUS.md`、`evidence/CLAUDE-FIX-REPORT-2026-09-09-r14.md`（頂部更正註）；evidence（run 輸出、`reverification/results.json`、`reverification/r14-tests-on-3.1.1-snapshot.txt` 新、本報告） |
| 不變 | `config/**`、`templates/**`、`skills/**`、`docs/*.csv`、`examples/**`、`03-PROJECT.md`、`docs/ACCEPTANCE.md`、其餘 tests |

## 2. 逐項處理

| ID | Codex 重現 | 修正 | 反例（紅→綠） |
|---|---|---|---|
| R14-01 | 舊 grant 布林值抄入新記錄，整筆 proof 換成今次 probe；改舊 read proof 或舊 write grant 過期，writer 仍 authorize／promote／acceptance／dispatch | `grants.<capability>` 變 object（`granted`、`outcome`、`at`、`evidence_path`、`evidence_sha256`、`source`、`context`）；舊 entry 原樣 carry forward；3.1.1 布林同 legacy flag 遷移到該 record 自己嘅 evidence 檔同 `verified_at`；`gates.grant_error()` 逐 grant 核對自己嘅檔案 hash 同 7 日期限，validate execute 同 dispatch 共用 | `R1401PerGrantProof` 3 個（改舊 read proof → reader／writer／公開 promote／acceptance 全拒；新 write probe 唔續期 read grant；3.1.1 布林對 record proof）＋`R1401LegacyMigration` 1 個（Codex 第二個重現：legacy 記錄 8 日前，新 read probe 後 write grant 保留舊日期，dispatch 仍拒；write probe 後先通過） |
| R14-02 | copytree 半途失敗留半份 catalog 檔，卻報「rolled back」，重試報 `custom-catalog-drift` | copy 入 `<rid>.txn-staging`（登記喺任何檔案出現之前）→ 成功先 `os.replace` 入 catalog；rollback 先刪 created folders（`rmtree_force`，處理 Windows read-only 位）再 restore，之後逐 path 驗證，全部吻合先講 `rolled back and verified`，否則 `rollback INCOMPLETE`＋`.txn-failed.json`；訊息用實際統計 | `R1402StagedCatalogCopy` 3 個（Codex 同款 partial copy_function：全新 home 零殘留、retry preview 零 conflict；升級中 partial copy 保留舊部署、deployed verify PASS；restore 失敗如實報 INCOMPLETE＋journal） |
| R14-03 | 新記錄無條件用 `args.cli_tested`，照文件兩步記權限會清走 CLI 驗收，writer dispatch 被拒 | `cli_check`（`at`、`evidence_path`、`evidence_sha256`）由 `--cli-tested` 寫入，之後 probe 原樣 carry forward；`gates.cli_error()` 核對檔案 hash 同 7 日期限；pre-3.1.2 記錄用 record 自己嘅 proof | `R1403CliProofCarriedForward` 2 個（文件兩步序列後 dispatch preview 通過；改 CLI proof／過期 → 拒，重新 `--cli-tested` → 通過；從未 cli-tested 仍拒） |

## 3. Windows 實測（本輪）

| 執行 | 結果 | 證據 |
|---|---|---|
| 新反例對 3.1.1 快照（紅） | 9 個之中 5 個 fail、4 個 error（全部唔過：3.1.1 嘅 grants 係布林、冇 staging／還原驗證、CLI flag 會被清走） | `evidence/reverification/r14-tests-on-3.1.1-snapshot.txt` |
| 新反例對 3.1.2（綠） | `tests/test_fix_r14.py` 9/9；`test_fix_r13.py` 12/12；lifecycle 9/9；install 35/35；workers＋control＋additional＋policy＋routing 全部 OK（1 skipped） | 本輪 unittest 輸出 |
| Python 3.13.14，`workflow.py test` | 265 個：0 failures、0 errors、1 skipped；exit 3 | `evidence/all-test-run.txt`、`TEST-RESULTS.json` |
| Python 3.11.15，`workflow.py test` | 265 個：0 failures、0 errors、1 skipped；exit 3 | `evidence/all-test-run-py311.txt` |
| control 模組 | 46/46 | `evidence/control-test-run.txt` |
| browser 模組 | 10/10（Chromium 143.0.7499.4，Playwright build 1200） | `evidence/browser-test-run.txt` |
| A01–A09 反例 | 9/9 ALL_EXPECTATIONS_MET | `evidence/reverification/results.json` |
| `verify-package`（UTF-8 同 cp1252） | PACKAGE_BYTES_VERIFIED | 最終 SHA256SUMS |
| 真實 home preview（無 apply） | PREVIEW，25 個寫入、0 移除、68 不變、0 衝突、0 unlisted：kit 內 `engine/gates.py`、`engine/install.py`、`engine/workers.py`、`workflow.py`、`config/account-plan.json`、`config/roles.json`、兩個 templates、七個測試檔（含新 `test_fix_r13.py`、`test_fix_r14.py`）、`SHA256SUMS`；八個 `~/.cursor/agents/pw-*.md`；`~/.ai-dev-workflow/CURSOR-USER-RULE.txt`。Claude／Codex adapter、Codex snippet、availability、catalog 不變 | — |

Skipped 仍係 `test_symlink_escape_rejected`（無 symlink 權限，LIMITED）；`workflow.py test` 因此 exit 3。

## 4. 未完成項目／已知限制（唔算通過）

1. 現有 runtime 記錄：`claude:claude-sonnet-5`（legacy flag）第一次補 probe 時會遷移成 read＋write grant，proof 係 2026-09-06 嘅檔案同日期（`verified_at` 2026-09-06T14:20:46.125216+00:00，7 日期限 2026-09-13T14:20:46Z，即香港 22:20:46）。**更正（C15-01）**：本段原本寫「已過 7 日」係錯，Codex 2026-09-09T04:56Z 核對時只過 2.61 日，當時仍然有效；實際使用時按當刻 timestamp 計，過期先要重新 probe write；`codex:gpt-6-astra` 要先記 read probe；`cursor:cursor-auto` 未存在。
2. 同 3.1.1：W01 只到 managed 指示同 bundle 驗證；O01 runner INTERRUPTED 未實作；Sol／Opus 拒寫、Codex Terra／Sol call、TEST-RESULTS coverage keys 同前。
3. B 部分 NOT_RUN。

## 5. 覆核指引（Codex，A 部分）

```text
cd C:/Users/phili/OneDrive/Documents/GitHub/ai-setup2
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe workflow.py verify-package
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe -X utf8=0 workflow.py verify-package
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe -m unittest tests.test_fix_r14 tests.test_fix_r13 tests.test_fix_binding_lifecycle tests.test_fix_workers -v
diff -r <3.1.1 snapshot>/config config ; diff -r <3.1.1 snapshot>/templates templates ; diff -r <3.1.1 snapshot>/skills skills   (預期無差異)
```

- 請重跑你嘅 `probe_consumers.py`（binding_lifecycle 嘅 `edited_earlier_read_evidence`）、`probe_grant_metadata.py`（`dispatch_after_documented_commands`、`stale_before_new_read`、`dispatch_after_fresh_read_with_stale_write`）同 `probe_partial_catalog.py` 對 3.1.2：預期改舊 read proof 即拒；文件兩步序列後 dispatch preview 通過；legacy 記錄新 read probe 後 dispatch 仍因舊 write grant 過期而拒；partial copy 後 `remaining_files` 空、retry preview 零 conflict。
- 注意：`grants.<capability>` 由布林變 object；你嘅 probe 如果直接讀布林要改讀 `.granted`。
