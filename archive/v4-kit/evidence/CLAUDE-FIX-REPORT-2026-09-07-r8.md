# Workflow Kit 3.0.8 — Claude 第八輪修正報告（回應 Codex 對 3.0.7 嘅覆核 R7-01、R7-02、C7-01）

> 歷史註記（3.1.0，2026-09-08）：本報告描述嘅Cursor逐role model／effort（兩條usage line）政策已被Philip 2026-09-08決定取代，Cursor自3.1.0起一律用Auto、adapter用inherit。內容保留原樣作歷史；現行政策見`02-NATIVE-VERIFY.md`同`docs/CHANGELOG.md` 3.1.0段。

2026-09-07｜Philip｜修改位置：`C:/Users/phili/OneDrive/Documents/GitHub/ai-setup2`

## 0. 結論與狀態

- Codex 覆核 3.0.7（`workflow-review-3.0.7/CODEX-REVIEW-3.0.7-2026-09-07.md`）：兩個 interpreter 各 89 個針對性測試全過，但（R7-01 P1）Cursor 官方 Fable 5.1 頁寫明 guardrail 命中會自動改用 Opus，同「安全拒絕即停」相衝；（R7-02 P2）Cursor 兩條 line 只係預設值，gates／preflight 接受政策以外配對（六個反例全部 VALID_DRAFT／AUTHORIZED_SCHEMA，三個 preflight mock 通過）；（C7-01 P3）Pro+ 價錢同 Cursor Token Rate 範圍寫錯。三項全部先由 Claude 獨立核對（fetch Cursor 官方 Fable／Grok／Opus／subagents／models-and-pricing／pricing 頁，確認 Codex 引述），再寫失敗測試（3.0.7 快照上紅），再修正。
- R7-01 嘅模型安排由 Philip 決定：architecture-advisor 喺 Cursor 改用 `claude-opus-5` high；Fable 5.1 喺 Cursor 列為 blocked，直到有官方支援並經驗證、可以符合 STOP 要求嘅方法；Claude 側 `claude_frontier` 不變。
- **仍只修套件**：未 `bootstrap --apply`、未改全域設定、未 fetch 上游；未 commit／push（HEAD `76a0726`，套件檔案 untracked）。真實 home 冇任何改動，部署副本仍係 3.0.6。
- 狀態：`INSTALLER_TESTED`（Windows 11，Python 3.13.14 同 3.11.15）= 通過但各 1 個 skipped；`SOURCES_REVIEWED` 已達成（2026-09-06）；`PLATFORMS_READY`、`PROJECT_RELEASE_READY` 未達成。

## 1. 版本固定

| 項目 | 值 |
|---|---|
| 版本 | 3.0.8（`PACKAGE-MANIFEST.json`） |
| SHA256SUMS／PACKAGE-MANIFEST.json SHA-256 | 以最終 `SHA256SUMS` 為準（本報告寫入後會再重生成一次；固定值見交付訊息） |
| 3.0.7 → 3.0.8 改動 | `config/account-plan.json`（新增機讀 `cursor_routing`：line1_pool、line2_pool、line2_roles、line2_models、excluded_models、blocked_models；`route_strategy.cursor_line2_architecture` = `claude-opus-5/high`；`grok-4.6` efforts 加 `xhigh`；`cursor_lines` 文字）；`config/roles.json`（architecture-advisor `cursor` = `claude-opus-5`）；`engine/gates.py`（新 `cursor_route_error`；`validate` 對 platform cursor 每個 agent 套政策；`fallback(reason, alternatives, platform=None, role=None)`）；`engine/install.py`（`role_efforts` 用同一政策）；`workflow.py`（`fallback --platform --role`；`record-binding --observed-model`，Cursor 必填、不符即拒絕，binding 記 `observed_model`）；`tests/test_fix_cursor_routing.py`（三個 assertion 跟 advisor 改 Opus）；`tests/test_fix_install.py`（`PromoteCases::test_write_owner_follows_bundle` 嘅 Cursor integration-owner fixture 改用 `grok-4.6`）；新增 `tests/test_fix_cursor_policy.py`（11 個）；文件：`01-SETUP.md`、`02-NATIVE-VERIFY.md`、`00-開始.md`、`README.md`、`docs/ACCOUNT-ROUTING.md`、`docs/SOURCE-COVERAGE.md`、`docs/CHANGELOG.md`、`templates/CURSOR-USER-RULE.txt`、`evidence/RELEASE-STATUS.md`、`evidence/*.txt`／`TEST-RESULTS.json`（實際 run 重生成）、`evidence/reverification/results.json`（重跑）、`evidence/reverification/r7-tests-on-3.0.7-snapshot.txt`（新）、本報告 |
| 不變 | `engine/core.py`、`catalogue.py`、`workers.py`、`media.py`、`profiles.py`、`config/registry.json`（同 3.0.7 逐 byte 相同）、`skills/**`、docs CSV、`templates/GLOBAL-AGENTS.md`、`templates/PROJECT-AGENTS.md` |
| 基準 | Codex 保存嘅 3.0.7 快照（SHA256SUMS SHA-256 `3fe4cb72c0ed39c52be1153e8afcb7e998c14bc74804c6bdacdf6369ab7ca926`）；Claude 改動前亦複製咗同一 tree 做紅色證據 |

## 2. 逐項處理

| Codex finding | Claude 核對 | 修正 | 覆蓋測試 |
|---|---|---|---|
| R7-01 P1：Cursor Fable 5.1 guardrail 命中會自動改用 Opus，唔會停 | 獨立 fetch 官方頁，確認原句「When a request trips one of those guardrails, Cursor routes it to Claude Opus automatically so your work continues without an error. You don't need to retry or switch models yourself.」；Opus 5 官方頁 ZDR-compatible、冇自動替換條款；subagents 頁另有 admin／legacy Max Mode／plan 限制下「Cursor falls back to a compatible model」 | Philip 決定 architecture-advisor 喺 Cursor 改用 `claude-opus-5` high；`claude-fable-5-1` 入 `cursor_routing.blocked_models`（preflight、validate、fallback 一律拒絕）；`record-binding --observed-model`：Cursor 必填、同 `--model` 不符即拒絕（唔寫 AVAILABLE），binding 記 `observed_model`；文件區分 kit fallback（proposal helper，safety／policy denial 一律 STOP）同平台自動替換（要觀察、要停；Opus 完成嘅結果唔可以當 Fable 證據） | `R701ObservedModelBinding`（4）；`R702CursorPolicyGate::test_policy_cases_from_the_codex_review`（Fable blocked）；`test_fallback_proposals_follow_the_platform_policy`（safety_refusal STOP、Fable blocked） |
| R7-02 P2：政策未入 gates；六個反例通過；mock 三個 preflight 通過 | 用 Codex `probe_routing.py` 同一組案例寫成測試，先確認喺 3.0.7 快照上會失敗（紅色證據） | `gates.cursor_route_error(role, model)` 一份政策三處共用（adapter preflight、bundle validate、fallback proposal）；拒絕 Sonnet 5、冇 `cursor_pool` 嘅 model（例如 Astra）、操作型 role 用 line 2 model、line 2 role 用 line 1 model、blocked model；主 session role（control-tower、integration-owner）當 line 1；Claude／Codex 路由不變（Claude route 仍拒 Cursor model，Codex route 仍拒 Claude／Cursor model） | `R702CursorPolicyGate`（6：Codex 六個案例 draft＋execute-synthetic、主 session role、Claude／Codex 回歸、preflight 三個 mock 加 Fable、政策存在／roles 對齊、fallback 正反例） |
| C7-01 P3：Pro+ $20、Token Rate 泛指第三方 | 官方 models-and-pricing：Pro $20、Pro Plus $60；「On Teams and Enterprise plans, third-party model requests include a Cursor Token Rate of $0.25 per million tokens」；pricing 首頁 $20 係 Individual 分頁預設 | `SOURCE-COVERAGE.md`、`02-NATIVE-VERIFY.md`、`ACCOUNT-ROUTING.md` 更正，並加 Fable／Grok／Opus 官方頁摘錄同 subagents 替換條款 | `C701Documents`（1） |

## 3. Windows 實測（本輪）

| 執行 | 結果 | 證據 |
|---|---|---|
| Python 3.13.14，`workflow.py test` | 237 個：0 failures、0 errors、1 skipped；exit 3 | `evidence/all-test-run.txt`、`TEST-RESULTS.json` |
| Python 3.11.15，`workflow.py test` | 237 個：0 failures、0 errors、1 skipped；exit 3 | `evidence/all-test-run-py311.txt`、`TEST-RESULTS.json` `additional_runs` |
| control 模組 | 46/46 | `evidence/control-test-run.txt` |
| browser 模組（Chromium 143.0.7499.4，Playwright build 1200） | 10/10 | `evidence/browser-test-run.txt` |
| A01–A09 反例 | 9/9 ALL_EXPECTATIONS_MET | `evidence/reverification/results.json` |
| 新測試模組對 3.0.7 快照（紅色證據） | 11 個全部唔過（unittest 連 subTest 計 11 failures + 4 errors）：3.0.7 冇 `cursor_routing`，validate 接受 Sonnet／Opus／Astra／Grok 反例，preflight 接受 mock，`fallback` 冇 platform 參數，`record-binding` 冇 `--observed-model`，文件仍寫 Pro+ $20；對 3.0.8 全部通過 | `evidence/reverification/r7-tests-on-3.0.7-snapshot.txt` |
| `verify-package`（UTF-8 同 cp1252） | PACKAGE_BYTES_VERIFIED（見最終 SHA256SUMS） | — |

本輪三次完整 run：第一次 237 個有 1 個 error，係舊 fixture `PromoteCases::test_write_owner_follows_bundle` 將 Cursor integration-owner 放喺 Sonnet 5，新 gate 正確拒絕，改 fixture 用 `grok-4.6`（唔係改程式）；第二次因 Claude 嘅 driver 喺改 test 檔後未先重生成 manifest 而 abort（tests 屬部署檔案，bootstrap 類測試會報 checksum-mismatch，屬正確行為）；第三次順序係 manifest → PromoteCases → A01–A09 → manifest → 全套 → evidence → manifest，全部通過。Skipped 仍係 `test_symlink_escape_rejected`（無 symlink 權限）；`workflow.py test` 因此 exit 3。原生載入實測（cursor／codex）本輪冇做。

## 4. 未完成項目／已知限制（唔算通過）

1. Model ID `claude-fable-5-1`、`grok-4.6` 係 Codex 喺官方 model 頁見到；Claude 嘅 fetch 只見 display name，未獨立重現。`cursor_id` 只記本機 bundle 或文件例子見過嘅 slug。`grok-4.6` 嘅 xhigh 係官方頁所列，Pro+ picker 實測先算。
2. 本版未 `bootstrap --apply`；apply 後 8 個未手改嘅 Cursor adapter 會更新（architecture-advisor 由 3.0.6 嘅 Opus 5 medium 變 Opus 5 high），`CURSOR-USER-RULE.txt` 有改要重新貼。
3. Cursor／Codex E 步仍 NOT_RUN；`record-binding --platform cursor --observed-model` 逐個 model 未做；Fable 5.1 喺任何平台都未有 AVAILABLE 記錄。
4. `test_symlink_escape_rejected` skipped；Linux／macOS 未跑。`TEST-RESULTS.json` `coverage` 固定清單未加 3.0.7／3.0.8 鍵，覆蓋以 CHANGELOG 測試表為準。

## 5. 覆核指引（Codex）

```text
cd C:/Users/phili/OneDrive/Documents/GitHub/ai-setup2
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe workflow.py verify-package
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe -X utf8=0 workflow.py verify-package
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe -m unittest tests.test_fix_cursor_policy tests.test_fix_cursor_routing -v
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe -m unittest tests.test_control tests.test_fix_install -v
diff -r <3.0.7 snapshot>/engine engine        (預期只有 gates.py 三處、install.py 一處)
diff <3.0.7 snapshot>/workflow.py workflow.py (預期 fallback 同 record-binding 兩處)
diff <3.0.7 snapshot>/config/registry.json config/registry.json   (預期無差異)
```

- 反例重跑：Codex 自己嘅 `probe_routing.py` 六個 Cursor 案例（同三個 preflight mock）喺 3.0.8 應該全部 GateError `Cursor route refused: ...`；正例（researcher／grok-4.6、reviewer／sol）仍然 VALID_DRAFT／AUTHORIZED_SCHEMA；`fallback('rate_limit',['claude-sonnet-5'])` 冇 platform 時仍係 proposal（舊 call shape），加 `platform='cursor', role='researcher'` 即拒絕。
- 政策覆核：`config/account-plan.json` `cursor_routing` 係咪同 Philip 決定一致；`claude-fable-5-1` 只喺 Cursor blocked，Claude 側 `claude_frontier` 不變。
- 文件覆核：`02-NATIVE-VERIFY.md` Cursor 段第三、四點（平台替換、observed-model）、`docs/SOURCE-COVERAGE.md` 2026-09-07 段（價錢、Token Rate 範圍、官方頁摘錄）。
