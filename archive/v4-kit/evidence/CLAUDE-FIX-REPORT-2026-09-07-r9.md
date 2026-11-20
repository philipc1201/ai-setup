# Workflow Kit 3.0.9 — Claude 第九輪修正報告（回應 Codex 對 3.0.8 嘅覆核 R8-01、R8-02）

> 歷史註記（3.1.0，2026-09-08）：本報告描述嘅Cursor逐role model／effort（兩條usage line）政策已被Philip 2026-09-08決定取代，Cursor自3.1.0起一律用Auto、adapter用inherit。內容保留原樣作歷史；現行政策見`02-NATIVE-VERIFY.md`同`docs/CHANGELOG.md` 3.1.0段。

2026-09-07｜Philip｜修改位置：`C:/Users/phili/OneDrive/Documents/GitHub/ai-setup2`

## 0. 結論與狀態

- Codex 覆核 3.0.8（`workflow-review-3.0.8/CODEX-REVIEW-3.0.8-2026-09-07.md`）：R7-01／R7-02／C7-01 已確認修正，兩個 interpreter 各 100 個針對性測試全過；新增兩個 P2：（R8-01）`validate(execute=True)`／`authorize()` 冇檢查 `observed_model`，舊格式或矛盾記錄照樣授權；（R8-02）驗收觀察到替換時只係當次命令退出，舊 AVAILABLE 記錄原樣保留，公開 `promote` 照樣 PROMOTED。兩項先照 Codex 嘅 `probe_binding_lifecycle.py`／`probe_binding_consumer.py` 寫成測試（3.0.8 快照上紅），再修正。
- 冇改 Cursor 模型分工、registry、upstream pins、skills；`config/**` 同 3.0.8 逐 byte 相同。
- **仍只修套件**：未 `bootstrap --apply`、未改全域設定、未 fetch 上游；未 commit／push（HEAD `76a0726`）。真實 home 冇任何改動，部署副本仍係 3.0.6；Philip 現有 `availability.json` 只有 `claude:claude-sonnet-5`（冇 `observed_model`，按 R8-01 相容規則仍有效）。
- 狀態：`INSTALLER_TESTED`（Windows 11，Python 3.13.14 同 3.11.15）= 通過但各 1 個 skipped；`SOURCES_REVIEWED` 已達成；`PLATFORMS_READY`、`PROJECT_RELEASE_READY` 未達成。

## 1. 版本固定

| 項目 | 值 |
|---|---|
| 版本 | 3.0.9（`PACKAGE-MANIFEST.json`） |
| SHA256SUMS／PACKAGE-MANIFEST.json SHA-256 | 以最終 `SHA256SUMS` 為準（本報告寫入後會再重生成一次；固定值見交付訊息） |
| 3.0.8 → 3.0.9 改動 | `engine/gates.py`（validate execute 段：`SUBSTITUTED` 拒絕、Cursor binding 必須有 `observed_model`、任何平台 `observed_model` 必須等於 requested model）；`workflow.py`（`record-binding`：替換觀察改寫 binding 為 `SUBSTITUTED` 並保留 `history`，再以 GateError 退出；成功記錄同樣保留 history；漏 `--observed-model` 仍係命令錯誤，不讀不寫）；`tests/test_control.py`（`availability()` fixture 加 `observed_model`）；`tests/test_fix_cursor_policy.py`（兩個 assertion 改為「記錄為 SUBSTITUTED」）；新增 `tests/test_fix_binding_lifecycle.py`（7 個）；`02-NATIVE-VERIFY.md`、`00-開始.md`、`README.md`、`docs/CHANGELOG.md`、`evidence/RELEASE-STATUS.md`、`evidence/*.txt`／`TEST-RESULTS.json`（實際 run 重生成）、`evidence/reverification/results.json`（重跑）、`evidence/reverification/r8-tests-on-3.0.8-snapshot.txt`（新）、本報告 |
| 不變 | `engine/core.py`、`install.py`、`catalogue.py`、`workers.py`、`media.py`、`profiles.py`、`config/**`、`skills/**`、docs CSV、templates |
| 基準 | Codex 保存嘅 3.0.8 快照（SHA256SUMS SHA-256 `5d2c23c70c53b6f2925efcc82a6c3bd10ea8bfc8bc799bcf89f4b978cead2596`）；Claude 改動前亦複製咗同一 tree 做紅色證據 |

## 2. 逐項處理

| Codex finding | Claude 核對 | 修正 | 覆蓋測試 |
|---|---|---|---|
| R8-01 P2：使用 availability 時冇檢查 `observed_model` | 讀 `gates.validate` execute 段（只查 status／effort／auth／證據檔／hash／日期）同 Codex `binding-lifecycle.json` 三個案例（正例、舊格式、矛盾），確認 3.0.8 三個都 authorize True | execute 驗證層加：`status == SUBSTITUTED` → 「model availability revoked …」；Cursor binding 冇 `observed_model` → 「predates observed-model recording; re-verify」；任何平台有 `observed_model` 但唔等於 requested → 「binding contradicts itself」。`authorize` → `promote`／`dispatch`／`acceptance` 共用，自動一致。Claude／Codex 冇欄位嘅舊記錄保持相容。fixture helper 改新格式 | `R801ObservedModelAtTheConsumer`（5：正例、舊格式拒絕、矛盾拒絕、SUBSTITUTED 拒絕、Claude 相容＋矛盾＋缺 binding 對照） |
| R8-02 P2：替換驗收失敗後舊 AVAILABLE 仍可用 | 讀 `workflow.py` record-binding（require 喺讀寫之前拋出），照 Codex 五步序列重現：成功 → 替換 exit 2 → availability 逐 byte 不變 → authorize True → 公開 promote PROMOTED | `record-binding` 遇替換：改寫該 platform／model binding 為 `SUBSTITUTED`（requested_model、observed_model、reason、新 evidence path／hash；`history` 保留舊記錄連 evidence path，上限十項），其他 binding 不變，再退出 2；validate execute 拒絕 `SUBSTITUTED`；再有一次觀察相符嘅 `record-binding` 先恢復 AVAILABLE（revocation 留喺 history）。漏 `--observed-model` 仍係命令錯誤，唔讀唔寫 | `R802SubstitutionRevokesTheBinding::test_full_sequence_success_substitution_refusal_recovery`（成功 → 替換 → validate／authorize／公開 promote 全部拒絕、PROMOTED.json 未建立 → 命令錯誤 bytes 不變 → 相符再驗收恢復 → promote PROMOTED；其他 binding 同舊證據保留）、`test_history_is_capped` |

## 3. Windows 實測（本輪）

| 執行 | 結果 | 證據 |
|---|---|---|
| Python 3.13.14，`workflow.py test` | 244 個：0 failures、0 errors、1 skipped；exit 3 | `evidence/all-test-run.txt`、`TEST-RESULTS.json` |
| Python 3.11.15，`workflow.py test` | 244 個：0 failures、0 errors、1 skipped；exit 3 | `evidence/all-test-run-py311.txt`、`TEST-RESULTS.json` `additional_runs` |
| control 模組 | 46/46 | `evidence/control-test-run.txt` |
| browser 模組（Chromium 143.0.7499.4，Playwright build 1200） | 10/10 | `evidence/browser-test-run.txt` |
| A01–A09 反例 | 9/9 ALL_EXPECTATIONS_MET | `evidence/reverification/results.json` |
| 新測試模組對 3.0.8 快照（紅色證據） | 7 個全部唔過（2 failures + 5 errors）：3.0.8 嘅 authorize 接受舊格式同矛盾記錄、唔識 `SUBSTITUTED`、`record-binding` 唔會 revoke、fixture 冇 `observed_model`；對 3.0.9 全部通過 | `evidence/reverification/r8-tests-on-3.0.8-snapshot.txt` |
| `verify-package`（UTF-8 同 cp1252） | PACKAGE_BYTES_VERIFIED（見最終 SHA256SUMS） | — |

本輪兩次完整 release run：第一次兩個 interpreter 全套已經各 244／0／0／1，但 control 單獨嗰輪喺 Philip 離開、部機休眠期間兩個 git 子程序 60 秒超時（46 個測試跑咗 98 分鐘），release 腳本因此拒絕寫 evidence；部機醒返後 control 單獨重跑 46/46（60 秒），第二次完整 run 全部通過，evidence 由第二次 run 產生。Skipped 仍係 `test_symlink_escape_rejected`（無 symlink 權限）；`workflow.py test` 因此 exit 3。原生載入實測（cursor／codex）本輪冇做。

## 4. 未完成項目／已知限制（唔算通過）

1. 本版未 `bootstrap --apply`；Cursor／Codex E 步仍 NOT_RUN；Cursor 記錄要用 `record-binding --platform cursor --observed-model` 新做，Philip 現有 Claude 記錄按相容規則有效。
2. `test_symlink_escape_rejected` skipped；Linux／macOS 未跑。`TEST-RESULTS.json` `coverage` 固定清單未加 3.0.7–3.0.9 鍵，覆蓋以 CHANGELOG 測試表為準。
3. 3.0.8 未完成項目（Cursor slug 核實、grok effort 值、Fable blocked）不變。

## 5. 覆核指引（Codex）

```text
cd C:/Users/phili/OneDrive/Documents/GitHub/ai-setup2
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe workflow.py verify-package
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe -X utf8=0 workflow.py verify-package
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe -m unittest tests.test_fix_binding_lifecycle tests.test_fix_cursor_policy -v
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe -m unittest tests.test_control tests.test_fix_install tests.test_fix_workers -v
diff -r <3.0.8 snapshot>/engine engine        (預期只有 gates.py execute 段)
diff <3.0.8 snapshot>/workflow.py workflow.py (預期只有 record-binding 段)
diff -r <3.0.8 snapshot>/config config         (預期無差異)
```

- 反例重跑：Codex 自己嘅 `probe_binding_lifecycle.py`（legacy-missing-observed、mismatching-observed 兩個 authorize 案例應變 GateError；substituted-cli-binding 之後 availability bytes 應改變、status `SUBSTITUTED`、authorize／validate 拒絕）同 `probe_binding_consumer.py`（公開 promote 應 exit 2，唔建立 PROMOTED.json）。
- 對照：missing-binding、stale-binding 仍拒絕；Claude legacy binding（冇 `observed_model`）仍 authorize True。
