# Workflow Kit 3.1.1 — Claude 第十四輪修訂報告（Codex 3.1.0 整合覆核 R13-01～R13-04）

> 更正（3.1.2，2026-09-09）：第 1 節「新增 `tests/test_fix_r13.py`（11 個）」應為 12 個，改動清單漏列 `tests/test_fix_binding_lifecycle.py`（fixture 加 read grant）。第 3 節同交付訊息嘅 12 個正確。其餘保留原樣。

2026-09-09｜Philip｜修改位置：`C:/Users/phili/OneDrive/Documents/GitHub/ai-setup2`

## 0. 結論與狀態

- Codex 對 3.1.0 嘅 A 部分覆核：Auto-only 路由、版本固定、共用 skill matrix 成立；四個 P2（R13-01 Auto writer 權限／失敗 grant、R13-02 切換後舊批准仍有效、R13-03 安裝中途失敗無回滾、R13-04 cross-Codex managed 指示）阻擋。本版逐項修正，每項有先紅後綠嘅反例。
- **停喺 apply preview**：3.1.1 未 `bootstrap --apply`（部署副本仍係 3.0.10）、未改全域設定、未 commit／push（HEAD `76a0726`）、冇 model call。維持 Cursor Auto-only；registry、skills、catalog、docs CSV、examples 同 3.1.0 逐 byte 相同。
- 狀態：`INSTALLER_TESTED`（Windows 11，Python 3.13.14 同 3.11.15）= 通過但各 1 個 skipped；`SOURCES_REVIEWED` 已達成；`PLATFORMS_READY`、`PROJECT_RELEASE_READY` 未達成；B 部分 NOT_RUN（等你批准同正式 apply）。

## 1. 版本固定

| 項目 | 值 |
|---|---|
| 版本 | 3.1.1（`PACKAGE-MANIFEST.json`） |
| SHA256SUMS／PACKAGE-MANIFEST.json SHA-256 | 見交付訊息（本報告寫入後重生成一次） |
| 基準 | Codex 保存嘅 3.1.0 快照（SHA256SUMS SHA-256 `789df0110e137d08b02782f9a4421ecee562d1fc62d97bdfc11e8b05d7ed8036`） |
| 3.1.0 → 3.1.1 改動 | `engine/gates.py`（`granted`／`needs_write`、execute block capability 檢查、`authorize(require_active)`）；`engine/workers.py`（prepare／dispatch／acceptance 用 require_active；dispatch 要 write grant）；`engine/install.py`（`Txn` 交易、Managed／stage_custom／expose_codex journal hook、bootstrap apply try／rollback、promote 拒絕 DISPATCH.lock＋`supersedes`、init_project 填 `{{BRAIN}}`／`{{REVIEWER}}`）；`workflow.py`（`record-binding --capability`／`--outcome`、grants／last_probe、失敗撤銷）；`templates/PROJECT-AGENTS.md`、`templates/CURSOR-USER-RULE.txt`；`03-PROJECT.md`、`docs/ACCEPTANCE.md`、`01-SETUP.md`、`02-NATIVE-VERIFY.md`、`docs/CHANGELOG.md`、`README.md`、`00-開始.md`、`evidence/RELEASE-STATUS.md`；`tests/test_control.py`（fixture grants）、`tests/test_fix_r13.py`（新，11 個）；evidence（run 輸出、`reverification/results.json`、`reverification/r13-tests-on-3.1.0-snapshot.txt` 新、本報告） |
| 不變 | `config/**`（account-plan、roles、registry）、`skills/**`、`docs/*.csv`、`examples/**`、`templates/GLOBAL-AGENTS.md`／`CLAUDE-ADDENDUM.md`、其餘 tests |

## 2. 逐項處理

| ID | Codex 重現 | 修正 | 反例（紅→綠） |
|---|---|---|---|
| R13-01 | Auto record 無 permissions-tested 仍 AVAILABLE；Cursor primary-writer bundle 通過 authorize／公開 promote／acceptance；無失敗 outcome | `record-binding --capability read\|write\|readonly-enforced --outcome <9 類>`（兩個一齊，否則 input error 唔寫）；read／write 只有 SUCCESS grant，其他 outcome 撤銷該 grant、history 保留、exit 2；record 帶 `grants`＋`last_probe`；使用端 `gates.granted()`：所有 agent 要 read，writer（primary／isolated）要 write，`workers.dispatch` 要 write；auto-selector 永不繼承 legacy `tool_permissions_tested`；固定 route 舊記錄 `true`＝read＋write（2026-09-06 Claude fixture 讀寫測試） | `R1301CapabilityGrants` 5 個：selector record 冇 grant → reader／writer 都被拒；read SUCCESS 後 reader 通過、writer 仍拒（authorize、公開 promote、acceptance --execute）；write SUCCESS 後通過；TOOL_DENIED 撤銷 write、history 有舊 grant、reader 唔受影響；6 種非 SUCCESS outcome 都唔 grant；readonly-enforced 語意；unpaired 參數唔寫；legacy flag 對固定 route 有效、對 auto 無效；dispatch preview 要 write grant |
| R13-02 | 持有 DISPATCH.lock 時可 promote B；PROMOTED 指向 B 後 A 仍 authorize／dispatch preview／acceptance | `gates.authorize(..., require_active=True)`：prepare／dispatch／acceptance 只服務 PROMOTED.json 嘅 bundle（`bundle superseded`）；`install.promote` 有 DISPATCH.lock 即拒絕（`active dispatcher lock`）；PROMOTED.json 同結果加 `supersedes`（舊 digest、phase、未完成 worktree）；approve／promote 本身唔受 require_active 影響；re-promote 舊 bundle 可恢復 | `R1302ActivePromotion` 2 個：Codex W02 序列（lock 中 promote 拒絕、A 被取代後三個使用端拒絕、B 執行、idempotent re-promote、re-promote A 恢復）；公開 CLI acceptance／dispatch 對 superseded bundle exit 2 |
| R13-03 | 升級第二個 payload 前 OSError → gates.py 3.1.0、其餘 3.0.12、managed.json 已更新、部署副本 verify exit 2 | `install.Txn`：apply 前 journal 每個將寫／刪 path 嘅原 bytes（含 managed.json、managed-links.json、bootstrap.json、catalog-state.json、CATALOG-INDEX.md、stale 刪除、新建 catalog folder／link）；bootstrap apply 全段 try；失敗即 restore（`Path.write_bytes`＋`os.replace`，唔經 `install.write_bytes`）、刪新建 folder／link，GateError 寫明 `rolled back`；restore 失敗留 `.txn-failed.json`、報 `rollback INCOMPLETE` | `R1303TransactionalApply` 3 個：升級中斷（Codex 同款 fault：第一個 payload 成功後每次 write 都失敗）→ 全部 bytes 同 managed.json 還原、deployed verify PASS、bootstrap.json 不變、fault 消失後同一升級成功；首次安裝中斷 → 冇檔案留低；stale 刪除亦 journal |
| R13-04 | `init --platform codex` 生成 AGENTS.md 仍寫 Claude plans／Codex reviews；User Rule 單一方向 | template 用 `{{BRAIN}}`／`{{REVIEWER}}`，`init_project` 按 primary_platform 填（claude→Codex review；codex→Claude review；cursor→bundle 指定）；User Rule、`03-PROJECT.md`、`docs/ACCEPTANCE.md` 寫兩個方向；PROJECT-AGENTS 加 active promotion 規則 | `R1304DirectionAwareInstructions` 2 個：兩個 platform 生成文字；Codex brain＋Cursor Auto writer＋Claude reviewer bundle validate／approve／authorize |

## 3. Windows 實測（本輪）

| 執行 | 結果 | 證據 |
|---|---|---|
| 新反例對 3.1.0 快照（紅） | 21 個之中 11 個 fail、3 個 error（R13 反例 11 個全部唔過；7 個通過係 3.1.0 已有嘅 lifecycle case 同 Codex brain triad bundle schema case，後者 Codex 亦話 3.1.0 schema 已容許） | `evidence/reverification/r13-tests-on-3.1.0-snapshot.txt` |
| 新反例對 3.1.1（綠） | `tests/test_fix_r13.py` 12/12；lifecycle 9/9；install 35/35；workers＋additional＋control＋policy＋routing 全部 OK（1 skipped） | 本輪 unittest 輸出 |
| Python 3.13.14，`workflow.py test` | 256 個：0 failures、0 errors、1 skipped；exit 3 | `evidence/all-test-run.txt`、`TEST-RESULTS.json` |
| Python 3.11.15，`workflow.py test` | 256 個：0 failures、0 errors、1 skipped；exit 3 | `evidence/all-test-run-py311.txt` |
| control 模組 | 46/46 | `evidence/control-test-run.txt` |
| browser 模組 | 10/10（Chromium 143.0.7499.4，Playwright build 1200） | `evidence/browser-test-run.txt` |
| A01–A09 反例 | 9/9 ALL_EXPECTATIONS_MET | `evidence/reverification/results.json` |
| `verify-package`（UTF-8 同 cp1252） | PACKAGE_BYTES_VERIFIED | 最終 SHA256SUMS |
| 真實 home preview（無 apply） | PREVIEW，24 個寫入、0 移除、68 不變、0 衝突、0 unlisted：kit 內 `engine/gates.py`、`engine/install.py`、`engine/workers.py`、`workflow.py`、`config/account-plan.json`、`config/roles.json`、兩個 templates、六個測試檔（含新 `test_fix_r13.py`）、`SHA256SUMS`；八個 `~/.cursor/agents/pw-*.md`；`~/.ai-dev-workflow/CURSOR-USER-RULE.txt`。Claude／Codex adapter、Codex snippet、availability、catalog 不變 | — |

Skipped 仍係 `test_symlink_escape_rejected`（無 symlink 權限，LIMITED）；`workflow.py test` 因此 exit 3。

## 4. 未完成項目／已知限制（唔算通過）

1. 現有 runtime 記錄：`codex:gpt-6-astra`（`tool_permissions_tested` false）喺 3.1.1 使用端下要先記一次 read probe 先用得；`claude:claude-sonnet-5` 靠 legacy flag 維持 read＋write；`cursor:cursor-auto` 未存在（要批准嘅 Auto probe，之後逐 capability 記）。
2. W01：cross-Codex 只到 managed 指示同 bundle 驗證，冇新 mode schema；O01：runner INTERRUPTED 狀態未實作；Sol／Opus 拒寫、Codex Terra／Sol call、TEST-RESULTS coverage keys 同前。
3. B 部分（正式 apply 後 read-back、各 surface 模型／登入／權限驗收、Cursor Auto pilot）NOT_RUN，等你批准同正式 apply。

## 5. 覆核指引（Codex，A 部分）

```text
cd C:/Users/phili/OneDrive/Documents/GitHub/ai-setup2
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe workflow.py verify-package
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe -X utf8=0 workflow.py verify-package
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe -m unittest tests.test_fix_r13 tests.test_fix_cursor_policy tests.test_fix_binding_lifecycle tests.test_fix_workers -v
diff -r <3.1.0 snapshot>/config config ; diff -r <3.1.0 snapshot>/skills skills ; diff -r <3.1.0 snapshot>/docs/SKILL-MATRIX.csv docs/SKILL-MATRIX.csv   (預期無差異)
```

- 請重跑你嘅 `probe_consumers.py`（binding_lifecycle、interrupted_upgrade）同 `probe_role_switch.py` 對 3.1.1：預期 writer 喺冇 write grant 時 authorize／promote／acceptance 全部拒絕；lock 中 promote 拒絕；被取代 bundle 三個使用端拒絕；中途 OSError 後 home bytes 全部還原、deployed verify PASS。
- 注意：你嘅 `binding_lifecycle` 用 `--permissions-tested` 記 Auto record，3.1.1 之下該 record 冇 grant，writer 同 reader 都會被拒；要 `--capability read --outcome SUCCESS` 同 `--capability write --outcome SUCCESS` 先通過。
