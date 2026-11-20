# Workflow Kit 3.0.10 — Claude 第十輪修訂報告（Cursor line 1 effort 政策 + Codex 3.0.9 文件備註）

> 歷史註記（3.1.0，2026-09-08）：本報告描述嘅Cursor逐role model／effort（兩條usage line）政策已被Philip 2026-09-08決定取代，Cursor自3.1.0起一律用Auto、adapter用inherit。內容保留原樣作歷史；現行政策見`02-NATIVE-VERIFY.md`同`docs/CHANGELOG.md` 3.1.0段。

2026-09-07｜Philip｜修改位置：`C:/Users/phili/OneDrive/Documents/GitHub/ai-setup2`

## 0. 結論與狀態

- 3.0.9 已由 Codex 覆核 PASS 並經 Philip 批准部署（2026-09-07；部署副本 doctor 3.0.9、PACKAGE_BYTES_VERIFIED、managed_drift []）。部署後 Philip 見到五個 Grok adapter 全部 `effort=medium`，決定工作型 role 跟 Cursor 官方 Grok 4.6 預設（high），機械性 role 留 medium。本版係 config／文件修訂，冇 engine 改動；順便處理 Codex 3.0.9 覆核嘅輕微文件備註（`validate --execute` 唔係 CLI 旗）。
- **仍只修套件**：3.0.10 未 `bootstrap --apply`（部署副本仍係 3.0.9）、未改全域設定、未 commit／push（HEAD `76a0726`）。
- 狀態：`INSTALLER_TESTED`（Windows 11，Python 3.13.14 同 3.11.15）= 通過但各 1 個 skipped；`SOURCES_REVIEWED` 已達成；`PLATFORMS_READY`、`PROJECT_RELEASE_READY` 未達成。

## 1. 版本固定

| 項目 | 值 |
|---|---|
| 版本 | 3.0.10（`PACKAGE-MANIFEST.json`） |
| SHA256SUMS／PACKAGE-MANIFEST.json SHA-256 | 以最終 `SHA256SUMS` 為準（本報告寫入後會再重生成一次；固定值見交付訊息） |
| 3.0.9 → 3.0.10 改動 | `config/roles.json`（isolated-code-worker、researcher、marketing-content-specialist 嘅 `effort.cursor` medium → high；其餘不變）；`tests/test_fix_install.py`（cursor effort 政策 assertion）；`tests/test_fix_cursor_routing.py`（line 1 effort 分兩級、worker／verifier adapter 斷言、alias 測試預期）；`02-NATIVE-VERIFY.md`（Cursor 段 effort 描述；R8 段改用內部函式寫法）；`01-SETUP.md`、`docs/ACCOUNT-ROUTING.md`（line 1 effort）；`00-開始.md`、`README.md`、`docs/CHANGELOG.md`（3.0.10 段）、`evidence/RELEASE-STATUS.md`、`evidence/*.txt`／`TEST-RESULTS.json`（實際 run 重生成）、`evidence/reverification/results.json`（重跑）、`evidence/reverification/ce-tests-on-3.0.9-snapshot.txt`（新）、本報告 |
| 不變 | `engine/**`、`workflow.py`、`config/account-plan.json`、`config/registry.json`、`skills/**`、docs CSV、templates（8 個 Cursor adapter 嘅 model id 不變，只有三個 effort 值改） |
| 基準 | Codex 保存嘅 3.0.9 快照（SHA256SUMS SHA-256 `da50c23ed749ee1a4458ffc19b7459e88422554f21b75ed416ab3602a9681461`，即已部署版本；紅色證據直接用該快照嘅副本） |

## 2. 逐項處理

| ID | 事實基礎 | 修正 | 覆蓋測試 |
|---|---|---|---|
| CE-01（Philip 決定） | Cursor 官方 Grok 4.6 頁：effort xhigh／high（預設）／medium／low；3.0.7 加 Grok 時照搬 kit「daily = medium」政策，五個 line 1 role 全部 medium，低過 Cursor 預設 | isolated-code-worker、researcher、marketing-content-specialist → `grok-4.6[effort=high]`；release-verifier、skill-curator 維持 medium（機械性讀檔對證據，慳 Cursor pool）；xhigh 唔做預設，由 bundle 逐次指定（`account-plan.json` 已列，gates 接受）。Line 2 三個 role 維持 high；`route_strategy.cursor_line1`（discovery draft 起始）維持 medium | `test_fix_install.py::test_role_efforts_policy_and_validation`、`test_fix_cursor_routing.py::test_roles_split_between_the_two_cursor_lines`、`test_cursor_adapters_carry_the_cursor_column_and_slug`（worker high、verifier medium）、`test_picker_slug_alias_is_used_only_when_recorded` |
| C9-01 doc（Codex 3.0.9 備註） | CLI `validate` 只有 bundle 參數；`execute=True` 係內部 `gates.validate` 參數 | `02-NATIVE-VERIFY.md` R8 段改為 `gates.validate(..., execute=True)`（即 authorize／promote／dispatch／acceptance 所經嘅同一檢查），註明 CLI `validate` 只做 draft schema 檢查 | 文件測試不變 |

## 3. Windows 實測（本輪）

| 執行 | 結果 | 證據 |
|---|---|---|
| Python 3.13.14，`workflow.py test` | 244 個：0 failures、0 errors、1 skipped；exit 3 | `evidence/all-test-run.txt`、`TEST-RESULTS.json` |
| Python 3.11.15，`workflow.py test` | 244 個：0 failures、0 errors、1 skipped；exit 3 | `evidence/all-test-run-py311.txt`、`TEST-RESULTS.json` `additional_runs` |
| control 模組 | 46/46 | `evidence/control-test-run.txt` |
| browser 模組（Chromium 143.0.7499.4，Playwright build 1200） | 10/10 | `evidence/browser-test-run.txt` |
| A01–A09 反例 | 9/9 ALL_EXPECTATIONS_MET | `evidence/reverification/results.json` |
| 更新後測試對 3.0.9 快照（紅色證據） | 10 個之中 4 個唔過（三個 effort 政策／adapter 斷言同 alias 測試預期），其餘 6 個同 3.0.9 相容；對 3.0.10 全部通過 | `evidence/reverification/ce-tests-on-3.0.9-snapshot.txt` |
| `verify-package`（UTF-8 同 cp1252） | PACKAGE_BYTES_VERIFIED（見最終 SHA256SUMS） | — |

Skipped 仍係 `test_symlink_escape_rejected`（無 symlink 權限）；`workflow.py test` 因此 exit 3。原生載入實測（cursor／codex）本輪冇做。

## 4. 未完成項目／已知限制（唔算通過）

1. Effort 值係候選：Pro+ picker 實際可選嘅 Grok effort 要 E 步核實，`record-binding --efforts` 只寫實測過嘅值。
2. 3.0.10 未 apply；apply 後三個 Cursor adapter（worker、researcher、content）由 medium 變 high，其餘五個逐 byte 不變；User Rule 文字冇改，唔使重新貼。
3. 同 3.0.9：Cursor／Codex E 步 NOT_RUN；`TEST-RESULTS.json` `coverage` 固定清單未加 3.0.7–3.0.10 鍵。

## 5. 覆核指引（Codex）

```text
cd C:/Users/phili/OneDrive/Documents/GitHub/ai-setup2
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe workflow.py verify-package
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe -X utf8=0 workflow.py verify-package
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe -m unittest tests.test_fix_cursor_routing tests.test_fix_install.BootstrapCases -v
diff -r <3.0.9 snapshot>/engine engine         (預期無差異)
diff <3.0.9 snapshot>/workflow.py workflow.py  (預期無差異)
diff <3.0.9 snapshot>/config/roles.json config/roles.json   (預期只有三個 effort.cursor 值)
diff -r <3.0.9 snapshot>/config config | grep -v roles.json (預期無差異)
```

- 政策覆核：`roles.json` 三個 high 係咪同 Philip 決定一致（worker／researcher／content high；verifier／curator medium；line 2 high）。
- 文件覆核：`02-NATIVE-VERIFY.md` Cursor 段第三點（effort 兩級）同 R8 段（內部函式寫法）。
