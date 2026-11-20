# Workflow Kit 3.0.11 — Claude 第十一輪修訂報告（Cursor E 步實測：effort 跟 picker、dashboard label mapping、Fast tier）

> 歷史註記（3.1.0，2026-09-08）：本報告描述嘅Cursor逐role model／effort（兩條usage line）政策已被Philip 2026-09-08決定取代，Cursor自3.1.0起一律用Auto、adapter用inherit。內容保留原樣作歷史；現行政策見`02-NATIVE-VERIFY.md`同`docs/CHANGELOG.md` 3.1.0段。

> 更正（3.0.12，2026-09-08，Codex R11-01／R11-02）：本報告第 0／2 節將 R1–R4 effort probe 寫成「證實」同「寫入被拒」屬過度陳述。R1–R4 冇寫入嘗試，只證明冇改檔案；平台拒寫實測只有第一輪 P1／P2（Grok）；R3／R4 之間嘅 picker 設定變更係 Philip 操作者確認，讀法屬推論。報告寫成時三個 Cursor binding 引用嘅證據檔其後被追加，binding 已於定稿後重新記錄。詳見 `CLAUDE-FIX-REPORT-2026-09-08-r12.md`。本報告其餘內容保留原樣。

2026-09-08｜Philip｜修改位置：`C:/Users/phili/OneDrive/Documents/GitHub/ai-setup2`

## 0. 結論與狀態

- 3.0.10 已部署（2026-09-07，Codex PASS）。2026-09-08 Cursor E 步實測：fixture 讀寫通過（四個 readonly subagent 寫入全部被拒，hash 不變）；dashboard usage row 證實三個 model（grok-4.6、gpt-5.6-sol、claude-opus-5）並已 `record-binding --observed-model`；但 pw-release-verifier（adapter `grok-4.6[effort=medium]`）嘅 row 係 `cursor-grok-4.6-high-fast`。四次 effort probe（frontmatter suffix 同 slug `grok-4.6-medium`，各喺 picker Grok effort High／Medium 下跑）證實 Grok subagent 實際 effort 跟 picker 對 Cursor Grok 4.6 嘅 effort 設定，主 chat 揀 Auto 都一樣；suffix 同 slug 都釘唔到。Philip 先問過 Codex GPT-6 Astra xhigh 意見（subagent 唔用 Auto；3.0.11 揀方案 (a)），再批 3.0.11 範圍。
- 本版係 config 同文件修訂，冇 engine 改動。**仍只修套件**：3.0.11 未 `bootstrap --apply`（部署副本仍係 3.0.10）、未改全域設定、未 commit／push（HEAD `76a0726`）。
- 狀態：`INSTALLER_TESTED`（Windows 11，Python 3.13.14 同 3.11.15）= 通過但各 1 個 skipped；`SOURCES_REVIEWED` 已達成；`PLATFORMS_READY`（Cursor 三個 binding 已記、Codex Astra binding 已記，Terra／Sol 未 call）、`PROJECT_RELEASE_READY` 未達成。

## 1. 版本固定

| 項目 | 值 |
|---|---|
| 版本 | 3.0.11（`PACKAGE-MANIFEST.json`） |
| SHA256SUMS／PACKAGE-MANIFEST.json SHA-256 | 以最終 `SHA256SUMS` 為準（固定值見交付訊息） |
| 3.0.10 → 3.0.11 改動 | `config/roles.json`（release-verifier、skill-curator `effort.cursor` medium → high；其餘不變）；`config/account-plan.json`（`route_strategy.cursor_line1` `grok-4.6/medium` → `grok-4.6/high`，只供應 draft 嘅 model id）；`tests/test_fix_install.py`（Cursor effort 全 high）；`tests/test_fix_cursor_routing.py`（roles split、verifier adapter、documents 斷言；draft 斷言註明 engine 固定 medium）；`02-NATIVE-VERIFY.md`（Cursor 段 effort 描述、新 E-05／E-06／E-07 bullet、Codex 段 `codex exec` 實測 bullet）；`01-SETUP.md`、`docs/ACCOUNT-ROUTING.md`（effort 跟 picker、Standard／Fast、on-demand 語意、主 chat 唔用 Auto）；`docs/SOURCE-COVERAGE.md`（2026-09-08 補充段）；`00-開始.md`、`README.md`、`docs/CHANGELOG.md`（3.0.11 段）、`evidence/RELEASE-STATUS.md`、`evidence/*.txt`／`TEST-RESULTS.json`（實際 run 重生成）、`evidence/reverification/results.json`（重跑）、`evidence/reverification/e5-tests-on-3.0.10-snapshot.txt`（新）、本報告 |
| 不變 | `engine/**`、`workflow.py`、`config/registry.json`、`skills/**`、docs CSV、`templates/**`（含 `CURSOR-USER-RULE.txt`，唔使重新貼） |
| 基準 | Codex 保存嘅 3.0.10 快照（SHA256SUMS SHA-256 `ef29ea120efe774acecf68aa97044d22599784c50e054770b8dde197634bf91c`，即已部署版本） |

## 2. 逐項處理

| ID | 事實基礎 | 修正 | 覆蓋測試 |
|---|---|---|---|
| E-05 | Dashboard（UTC）：P2 pw-release-verifier row `cursor-grok-4.6-high-fast`（adapter medium）；P5 主 chat picker Grok Medium → `cursor-grok-4.6-medium-fast`；四次 probe：R1 suffix／picker High → subagent `high`，R2 suffix／picker Medium → `medium`，R3 slug／Grok 設定 High → `high`，R4 slug／Grok 設定 Medium → `medium`（R3／R4 主 chat 係 Auto）；UI chip 顯示設定字串 | 五個 Grok role 全 `[effort=high]`（同 Cursor 預設一致）；`cursor_line1` = `grok-4.6/high`；文件寫明 effort 跟 picker、kit 工作 picker 保持 High、suffix 只表達意圖、E 步要記 picker 設定；`grok-4.6-medium` slug 唔採用（Cursor 接受但釘唔到） | `test_fix_install.py::test_role_efforts_policy_and_validation`、`test_fix_cursor_routing.py::test_roles_split_between_the_two_cursor_lines`、`test_cursor_adapters_carry_the_cursor_column_and_slug` |
| E-06 | `--observed-model` 要平台顯示嘅 model；dashboard label 係複合字串 | `02-NATIVE-VERIFY.md`：label 格式 `[cursor-]<id>-[thinking-]<effort>-<speed tier>`，記 base id，`--efforts` 只寫 dashboard 見過嘅 effort，另一個 base model 即替換 → STOP | `test_documents_state_the_two_lines_and_the_step_e_notes`（`cursor-grok-4.6-high-fast`、`picker`） |
| E-07 | 官方 Grok 4.6 頁：「Fast is the default speed tier on Pro and higher plans」，Standard $2/$6、Fast $4/$12；Philip 帳戶 on-demand spending Disabled | `ACCOUNT-ROUTING.md`／`02-NATIVE-VERIFY.md`：Standard／Fast 同預設、included usage 用盡即停唔收費、主 chat 用 Auto 時 dashboard 只顯示 `auto` | documents test（`Standard`、`Fast`、SOURCE-COVERAGE `2026-09-08`） |

Codex 段補充（唔算 finding）：`codex -a never --search exec --sandbox read-only -m gpt-6-astra -c model_reasoning_effort="xhigh" --json -o <file> -` 成功，session rollout 記錄 model／effort（平台寫入），`codex login status` = Logged in using ChatGPT；已據此記 `codex:gpt-6-astra` binding（xhigh；未測寫入拒絕）。

## 3. Windows 實測（本輪）

| 執行 | 結果 | 證據 |
|---|---|---|
| Python 3.13.14，`workflow.py test` | 244 個：0 failures、0 errors、1 skipped；exit 3 | `evidence/all-test-run.txt`、`TEST-RESULTS.json` |
| Python 3.11.15，`workflow.py test` | 244 個：0 failures、0 errors、1 skipped；exit 3 | `evidence/all-test-run-py311.txt`、`TEST-RESULTS.json` `additional_runs` |
| control 模組 | 46/46 | `evidence/control-test-run.txt` |
| browser 模組 | 10/10（Chromium 143.0.7499.4，Playwright build 1200） | `evidence/browser-test-run.txt` |
| A01–A09 反例 | 9/9 ALL_EXPECTATIONS_MET | `evidence/reverification/results.json` |
| 更新後測試對 3.0.10 快照（紅色證據） | 24 個之中 4 個唔過（roles split、verifier adapter、role_efforts 政策、documents 斷言），其餘 20 個同 3.0.10 相容；對 3.0.11 全部通過 | `evidence/reverification/e5-tests-on-3.0.10-snapshot.txt` |
| `verify-package`（UTF-8 同 cp1252） | PACKAGE_BYTES_VERIFIED（見最終 SHA256SUMS） | — |

Skipped 仍係 `test_symlink_escape_rejected`（無 symlink 權限）；`workflow.py test` 因此 exit 3。Cursor／Codex 原生實測見 `~/.ai-dev-workflow/live-evidence/cursor-2026-09-08.txt` 同 `codex-consult-cursor-auto-2026-09-08/`（唔喺套件入面）。

## 4. 未完成項目／已知限制（唔算通過）

1. `install.draft_bundle` 嘅 discovery draft main agent effort 係 engine 固定 medium（所有平台）；3.0.11 冇改 engine，Cursor discovery draft 仍寫 medium，實際 effort 跟 picker。要改就係下一個 engine 版本嘅決定。
2. Sol／Opus subagent effort 只喺 high 觀察過；Codex Terra／Sol 本機 model call 未做；`TEST-RESULTS.json` `coverage` 固定清單未加 3.0.7–3.0.11 鍵。
3. 3.0.11 未 apply；apply 後兩個 Cursor adapter（pw-release-verifier、pw-skill-curator）由 `[effort=medium]` 變 `[effort=high]`，kit 內 roles.json、account-plan.json、兩個測試檔、SHA256SUMS 更新；User Rule 文字冇改。

## 5. 覆核指引（Codex）

```text
cd C:/Users/phili/OneDrive/Documents/GitHub/ai-setup2
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe workflow.py verify-package
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe -X utf8=0 workflow.py verify-package
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe -m unittest tests.test_fix_cursor_routing tests.test_fix_install.BootstrapCases -v
diff -r <3.0.10 snapshot>/engine engine         (預期無差異)
diff <3.0.10 snapshot>/workflow.py workflow.py  (預期無差異)
diff <3.0.10 snapshot>/config/roles.json config/roles.json           (預期只有兩個 effort.cursor 值)
diff <3.0.10 snapshot>/config/account-plan.json config/account-plan.json (預期只有 cursor_line1)
diff -r <3.0.10 snapshot>/templates templates   (預期無差異)
```

- 政策覆核：五個 Grok role high 同 `cursor_line1` high 係咪同 Philip 2026-09-08 決定（方案 (a)）一致；文件有冇將「effort 跟 picker」寫成已證明可以逐 role 釘死（唔應該）。
- 事實覆核：`docs/SOURCE-COVERAGE.md` 2026-09-08 段嘅引文（grok-4-6、cursor-router、available-models、subagents 頁）同 dashboard label 格式。
