# Workflow Kit 3.0.12 — Claude 第十二輪修訂報告（Codex 3.0.11 覆核 R11-01／R11-02：runtime 紀錄同驗收文件更正）

> 歷史註記（3.1.0，2026-09-08）：本報告描述嘅Cursor逐role model／effort（兩條usage line）政策已被Philip 2026-09-08決定取代，Cursor自3.1.0起一律用Auto、adapter用inherit。內容保留原樣作歷史；現行政策見`02-NATIVE-VERIFY.md`同`docs/CHANGELOG.md` 3.1.0段。

2026-09-08｜Philip｜修改位置：`C:/Users/phili/OneDrive/Documents/GitHub/ai-setup2`

## 0. 結論與狀態

- Codex 覆核 3.0.11：配置差異、生成檔案、相關測試、套件 bytes PASS；native 交接兩個 P2：R11-01（三個 Cursor binding 引用嘅證據檔記錄後被追加，使用端以 `availability evidence hash mismatch` 拒絕）、R11-02（文件將 R1–R4 effort probe 寫成「寫入被拒」同「證實」，超出證據範圍）。兩項都唔涉及 engine。
- 本版係文件同測試修訂加 runtime 紀錄修正。**仍只修套件**：3.0.12 未 `bootstrap --apply`（部署副本仍係 3.0.10；3.0.11 從未 apply）、未改全域設定、未 commit／push（HEAD `76a0726`）。
- 狀態：`INSTALLER_TESTED`（Windows 11，Python 3.13.14 同 3.11.15）= 通過但各 1 個 skipped；`SOURCES_REVIEWED` 已達成；`PLATFORMS_READY`、`PROJECT_RELEASE_READY` 未達成。

## 1. 版本固定

| 項目 | 值 |
|---|---|
| 版本 | 3.0.12（`PACKAGE-MANIFEST.json`） |
| SHA256SUMS／PACKAGE-MANIFEST.json SHA-256 | 以最終 `SHA256SUMS` 為準（固定值見交付訊息） |
| 3.0.11 → 3.0.12 改動 | `docs/SOURCE-COVERAGE.md`（2026-09-08 段 effort probe bullet 重寫）；`02-NATIVE-VERIFY.md`（Cursor E-05 bullet 措辭、row 對應限定、新 E-08 bullet）；`01-SETUP.md`、`docs/ACCOUNT-ROUTING.md`（「證實」→ 推論措辭）；`docs/CHANGELOG.md`（3.0.12 段；3.0.11 E-05 row 加更正註）；`tests/test_fix_cursor_routing.py`（documents 斷言）；`00-開始.md`、`README.md`（版本）；`evidence/CLAUDE-FIX-REPORT-2026-09-08-r11.md`（頂部加更正註，其餘保留）；`evidence/RELEASE-STATUS.md`、`evidence/*.txt`／`TEST-RESULTS.json`（實際 run 重生成）、`evidence/reverification/results.json`（重跑）、`evidence/reverification/r11-tests-on-3.0.11-snapshot.txt`（新）、本報告 |
| 不變 | `engine/**`、`workflow.py`、`config/**`（roles、account-plan、registry 同 3.0.11 逐 byte 相同）、`skills/**`、docs CSV、`templates/**`（含 User Rule） |
| 基準 | Codex 保存嘅 3.0.11 快照（SHA256SUMS SHA-256 `7acb932913cc8240456bb2f67c55f73cd61237591f47ad5732593220c41af97f`） |

## 2. 逐項處理

| ID | 事實基礎 | 修正 | 覆蓋／核對 |
|---|---|---|---|
| R11-01 P2（runtime，唔喺套件內） | `availability.json` 三個 Cursor binding 記錄 hash `e0ee03bf…`／`ab591228…`，證據檔其後被追加至 `c29666c6…`；`engine/gates.py:152` 拒絕係正確行為 | 證據檔 `~/.ai-dev-workflow/live-evidence/cursor-2026-09-08.txt` 先按 R11-02 更正（加 CORRECTIONS 段、標明操作者確認、將一條較早嘅重覆 [G] 註為 superseded 而保留原文），再標 `[J] FROZEN`（sha256 `fb6c756e…`），然後重新 `record-binding`（03:33 UTC）：grok-4.6 efforts high／medium（permissions-tested，P1／P2 有平台拒寫）、gpt-5.6-sol high、claude-opus-5 high（**冇** permissions-tested，P3／P4 冇發出寫入工具）。使用端反例（synthetic approved bundle + 真實 availability，`gates.validate(..., execute=True)`）：四個 case AUTHORIZED_SCHEMA，negative control composer-2.5 被拒。記錄喺 `cursor-2026-09-08-addendum-1.txt`。早前 byte 狀態冇保留，Codex 覆核資料夾有 02:xx UTC 副本 | `02-NATIVE-VERIFY.md` E-08（documents test `hash mismatch`） |
| R11-02 P2（文件） | R1–R4 prompt 話明唔改，subagent 冇發出寫入工具；平台拒寫只有 P1／P2（Grok）；R3／R4 之間嘅 picker 設定變更係 Philip 2026-09-08 ~10:00 HKT 確認（操作者陳述）；row 對應靠每 run 兩行同 effort 字眼 | `SOURCE-COVERAGE.md`：分開「模型自行唔寫」、「實際工具拒絕（P1／P2）」、「fixture hash 未變」、「設定／dashboard 觀察」；`02-NATIVE-VERIFY.md`／`01-SETUP.md`／`ACCOUNT-ROUTING.md`：「證實」改為「觀察到／推論，操作者確認」；row 對應限定於今次已記錄嘅 run；`CHANGELOG.md` 3.0.11 row 加更正註；r11 報告頂部加更正註 | `test_documents_state_the_two_lines_and_the_step_e_notes`（無「四次寫入全部被拒」、有「操作者確認」、無「主chat揀Auto都一樣」） |

## 3. Windows 實測（本輪）

| 執行 | 結果 | 證據 |
|---|---|---|
| Python 3.13.14，`workflow.py test` | 244 個：0 failures、0 errors、1 skipped；exit 3 | `evidence/all-test-run.txt`、`TEST-RESULTS.json` |
| Python 3.11.15，`workflow.py test` | 244 個：0 failures、0 errors、1 skipped；exit 3 | `evidence/all-test-run-py311.txt`、`TEST-RESULTS.json` `additional_runs` |
| control 模組 | 46/46 | `evidence/control-test-run.txt` |
| browser 模組 | 10/10（Chromium 143.0.7499.4，Playwright build 1200） | `evidence/browser-test-run.txt` |
| A01–A09 反例 | 9/9 ALL_EXPECTATIONS_MET | `evidence/reverification/results.json` |
| 更新後測試對 3.0.11 快照（紅色證據） | 8 個之中 1 個唔過（documents 斷言：3.0.11 仍有「四次寫入全部被拒」、冇 E-08），其餘 7 個同 3.0.11 相容；對 3.0.12 全部通過 | `evidence/reverification/r11-tests-on-3.0.11-snapshot.txt` |
| `verify-package`（UTF-8 同 cp1252） | PACKAGE_BYTES_VERIFIED（見最終 SHA256SUMS） | — |
| Runtime：binding 證據 hash 核對 | 5 個 binding 全部 MATCH（claude sonnet、cursor ×3、codex astra） | `cursor-2026-09-08-addendum-1.txt` |

Skipped 仍係 `test_symlink_escape_rejected`（無 symlink 權限）；`workflow.py test` 因此 exit 3。

## 4. 未完成項目／已知限制（唔算通過）

1. Sol／Opus 喺 Cursor 嘅平台拒寫未實測（binding `tool_permissions_tested=false`）；Codex Astra 同樣未測寫入拒絕。要補就係兩個一句 prompt 嘅 probe，唔係文件問題。
2. 「Grok subagent effort 跟 picker」係推論加操作者確認；Cursor 文件冇寫明。
3. Discovery draft effort engine 固定 medium；`TEST-RESULTS.json` `coverage` 固定清單未加 3.0.7–3.0.12 鍵；Codex Terra／Sol 本機 model call 未做。
4. 3.0.12 未 apply；apply 效果同 3.0.11 一樣（kit 內 roles.json、account-plan.json、測試檔、SHA256SUMS 更新；pw-release-verifier、pw-skill-curator 由 medium 變 high）。

## 5. 覆核指引（Codex）

```text
cd C:/Users/phili/OneDrive/Documents/GitHub/ai-setup2
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe workflow.py verify-package
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe -X utf8=0 workflow.py verify-package
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe -m unittest tests.test_fix_cursor_routing -v
diff -r <3.0.11 snapshot>/engine engine ; diff <3.0.11 snapshot>/workflow.py workflow.py ; diff -r <3.0.11 snapshot>/config config ; diff -r <3.0.11 snapshot>/templates templates   (全部預期無差異)
```

- Runtime 覆核：`~/.ai-dev-workflow/availability.json` 三個 Cursor binding 嘅 `evidence_sha256` 係咪等於 `live-evidence/cursor-2026-09-08.txt` 現時 sha256（`fb6c756e…`），同你自己嘅使用端反例。
- 文件覆核：`SOURCE-COVERAGE.md` 2026-09-08 段同 `02-NATIVE-VERIFY.md` E-05／E-08 bullet 有冇仍然超出證據。
