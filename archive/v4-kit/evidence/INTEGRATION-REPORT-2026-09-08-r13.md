# INTEGRATION REPORT — Workflow Kit 3.1.0（Cursor Auto-only；field review 整合）

2026-09-08｜Philip｜修改位置：`C:/Users/phili/OneDrive/Documents/GitHub/ai-setup2`｜同時係 Claude 第十三輪修訂報告（r13）

## 0. 結論與狀態

- 依 Philip 2026-09-08 指令（Cursor 只用 Auto、取消逐 role model／effort、保留已完成修復、唔用 3.2.0 整包覆蓋、唔重設計 skill matrix、套件改動＋測試＋deploy preview 先交 Codex、global apply 等批准）同 `PHILIP-FIELD-REVIEW-AND-CURSOR-AUTO-2026-09-08/01-PASS-TO-CLAUDE.md`（第三方設計輸入，只借需求同驗收矩陣）完成 3.1.0。
- **停喺 apply preview**：3.1.0 未 `bootstrap --apply`（部署副本仍係 3.0.10）、未改全域設定、未 commit／push（HEAD `76a0726`）、冇 model call。3.0.12 未經 Codex 覆核就被 3.1.0 取代（Philip 指令），3.0.12 嘅修正全部保留喺 3.1.0 入面。
- 狀態：`INSTALLER_TESTED`（Windows 11，Python 3.13.14 同 3.11.15）= 通過但各 1 個 skipped；`SOURCES_REVIEWED` 已達成（catalog 68 條 tree hash 今日重驗全部吻合）；`PLATFORMS_READY` 未達成（Cursor Auto selector probe 未做，Codex Terra／Sol 未 call）；`PROJECT_RELEASE_READY` 未達成。

## 1. Actual baseline（今日 read-back，唔係聊天記憶）

| 項目 | 實際值 |
|---|---|
| Source tree | 3.0.12（SHA256SUMS `dcdb4330…`，verify PACKAGE_BYTES_VERIFIED），快照存 scratch `kit-3.0.12-snapshot` 作紅色證據基準 |
| Deployed kit（`~/.ai-dev-workflow/kit`） | 3.0.10（49 檔全部吻合 3.0.10 快照；deployed SHA256SUMS `6ebce128…`） |
| Checkpoint | `SETUP-CHECKPOINT.json`：kit_version 3.0.10 deployed，kit_3011／3012 prepared，Codex 3.0.11 NEEDS_CORRECTION（已修於 3.0.12） |
| availability.json | claude:claude-sonnet-5 [medium]；cursor:grok-4.6 [high, medium]、cursor:gpt-5.6-sol [high]、cursor:claude-opus-5 [high]（2026-09-08 03:33 UTC 對住 frozen evidence 重錄，hash 全部 MATCH）；codex:gpt-6-astra [xhigh]；**冇** cursor:cursor-auto |
| Catalog | 68 rows：60 REVIEWED（upstream）＋ 8 PACKAGE_REVIEWED；68/68 `tree_hash` 同 `~/.ai-dev-workflow/catalog/<id>` 重算吻合；vercel 兩項維持 NOT_FETCHED（無 LICENSE） |
| Field review 包 | zip SHA-256 `55ee6279…`，11 個檔案 SHA256SUMS.txt 全部 OK；原本放喺 kit root，會被 package manifest 當套件檔，已搬去 `../ai-setup2-field-review-2026-09-08/`（原封不動） |

## 2. 保留嘅修復（keep）與移植（port）

- keep（唔重寫，沿用既有測試）：UTF-8 明確讀寫、case-insensitive protected paths、junction／reparse 防護、manifest／hash／copy 同源＋unattested file 阻擋、stale managed resource 清理、user-modified 先報 conflict、全部 target 預檢後先寫、source pin drift 阻擋、`approval_policy="on-request"`、profile load probe、evidence 檔＋hash、R8-01／R8-02 substitution 撤銷、R11-01 evidence freeze／addendum、R11-02 outcome 分類。3.2.0 探針 P01–P05 對應嘅本機保護全部存在（見 CHANGELOG 3.1.0 對照表）。
- port：C03「Auto 可保留 unknown backend」→ auto-selector binding；「custom subagent inherit」→ adapter generator；outcome 分類 → `02-NATIVE-VERIFY.md`。
- n-a／deferred：3.2 嘅 `wfcore`／`wf.py` schema 唔移植；cross-Codex 主控 mode（Codex brain＋Claude review）呢輪唔加（Philip 指令冇要求，屬 mode 改動，另行決定）；Cursor Auto 真實 pilot 要 Philip 另批一次 model call。

## 3. Changed files（3.0.12 → 3.1.0）

| 類別 | 檔案 |
|---|---|
| config | `config/account-plan.json`（新 model `cursor-auto`；`cursor_policy` 取代 `cursor_routing`／`cursor_lines`；`route_strategy.cursor_auto` 取代五個 `cursor_line*`／`cursor_bounded_economy`）；`config/roles.json`（八個 role cursor＝`cursor-auto`、effort.cursor＝`default`） |
| engine | `engine/gates.py`（`cursor_route_error` 改 Auto-only gate；execute block 分 fixed／auto-selector；fallback 唔再要 `--role`）；`engine/install.py`（adapter `model: inherit`；draft 嘅 model＋effort 由 route_strategy 嚟）；`workflow.py`（`record-binding --selector auto`、auto 唔要求 observed-model、record 帶 kind／selector） |
| templates | `templates/CURSOR-USER-RULE.txt`（Auto 文字，**要重新貼**）；`templates/PROJECT-AGENTS.md`（一句） |
| tests | `tests/test_fix_cursor_routing.py`（重寫，7 個）、`tests/test_fix_cursor_policy.py`（重寫，10 個）、`tests/test_fix_binding_lifecycle.py`（改用 Codex 固定 route＋新 E01／E02 case，9 個）、`tests/test_control.py`（availability fixture 支援 auto-selector）、`tests/test_fix_install.py`（cursor 斷言） |
| docs | `01-SETUP.md`、`02-NATIVE-VERIFY.md`（Cursor 段重寫）、`docs/ACCOUNT-ROUTING.md`、`docs/SOURCE-COVERAGE.md`（2026-09-08 補充段）、`docs/CHANGELOG.md`（3.1.0 段＋keep／port 對照）、`README.md`、`00-開始.md`、`evidence/RELEASE-STATUS.md`；六份歷史報告（r7–r12）頂部加「歷史註記」，內容不變 |
| evidence | `evidence/reverification/ca-tests-on-3.0.12-snapshot.txt`（新，紅色證據）、`evidence/reverification/results.json`（重跑）、`evidence/*-test-run*.txt`、`TEST-RESULTS.json`、本報告 |
| 不變 | `config/registry.json`、`skills/**`、`docs/*.csv`、`templates/GLOBAL-AGENTS.md`／`CLAUDE-ADDENDUM.md`、`examples/**`、`03-PROJECT.md`；catalog／activated-core／availability（home）未動 |

## 4. 測試結果

| 執行 | 結果 | 證據 |
|---|---|---|
| Targeted red（3.1.0 測試對 3.0.12 快照） | 42 個之中 20 個 fail、16 個 error（Auto policy、inherit adapter、selector binding、documents 斷言；3.0.12 冇 `cursor-auto`、冇 `cursor_policy`、冇 `--selector`），21 個通過（Codex 固定 route 嘅 lifecycle case 同唔涉及新政策嘅 install case）；對 3.1.0 全部通過 | `evidence/reverification/ca-tests-on-3.0.12-snapshot.txt` |
| Targeted green（routing、policy、lifecycle、install、control、additional、workers） | Cursor 三個模組 26/26；test_fix_install＋test_control＋test_additional＋test_fix_workers 122 個 OK（1 skipped） | 本輪 unittest 輸出 |
| Python 3.13.14，`workflow.py test` | 244 個：0 failures、0 errors、1 skipped；exit 3 | `evidence/all-test-run.txt`、`TEST-RESULTS.json` |
| Python 3.11.15，`workflow.py test` | 244 個：0 failures、0 errors、1 skipped；exit 3 | `evidence/all-test-run-py311.txt` |
| control 模組 | 46/46 | `evidence/control-test-run.txt` |
| browser 模組 | 10/10（Chromium 143.0.7499.4，Playwright build 1200） | `evidence/browser-test-run.txt` |
| A01–A09 反例 | 9/9 ALL_EXPECTATIONS_MET | `evidence/reverification/results.json` |
| `verify-package`（UTF-8 同 cp1252） | PACKAGE_BYTES_VERIFIED | 最終 SHA256SUMS |
| Native | NOT_RUN 本輪：Cursor Auto probe（要批准）、Codex Terra／Sol call、Sol／Opus 拒寫 | — |

Skipped 仍係 `test_symlink_escape_rejected`（無 symlink 權限，LIMITED），`workflow.py test` 因此 exit 3。

## 5. 驗收矩陣對照（field review `acceptance/REGRESSION-MATRIX.json`）

| Case | 3.1.0 覆蓋 |
|---|---|
| A01 Auto＋inherit、無 suffix | routing `test_cursor_adapters_inherit_and_stay_readonly`、`test_every_role_points_at_the_auto_selector` |
| A02 backend 未公開／每 turn 變 | policy `AutoSelectorBinding.test_consumer_accepts_a_selector_probe…`（observed None／auto／unknown 接受） |
| A03 舊 Grok binding 改名 auto | 同上（「lacks selector probe fields」）；CLI `--selector` 必填 |
| A04 readonly role 喺 Auto | routing adapters test（readonly true、無 source-write） |
| A05 selector 未測 | policy（無 binding → unverified） |
| A06／A07 policy guard | `gates.fallback` STOP_POLICY test（A07）；A06 係文件規則（User Rule、02-NATIVE-VERIFY），冇 engine 判斷 |
| A08 固定 route mismatch | policy `test_fixed_routes_keep_the_observed_model_rule`、lifecycle R801 |
| E01／E02 frozen evidence | lifecycle `test_evidence_frozen_at_record_time_and_addendum_does_not_break_it` |
| E03／E04 | lifecycle R802（substitution 撤銷、invalid argument 唔撤銷） |
| E05／E06 report 分類 | `02-NATIVE-VERIFY.md` 分類文字（documents test） |
| I01–I07、C01、C02 | 既有測試（test_fix_install、test_control、test_fix_workers、test_encoding 等），本輪冇改 |
| C03 generator 跟 policy | routing `test_draft_for_a_cursor_project_starts_on_the_selector` |
| W01–W03 | W03 由 catalog hash 重驗覆蓋；W01／W02（cross-Codex 主控、角色切換）deferred |
| O01–O04 | O01 runner INTERRUPTED 語意未實作（記限制）；O02 已跟（docs-only 版本唔升 engine）；O03 本 session MCP 狀況見第 7 節；O04 memory／checkpoint 已標 superseded |

## 6. Runtime preview 同 rollback

- `workflow.py bootstrap`（無 apply）：PREVIEW，22 個寫入、0 移除、69 不變、0 衝突、0 unlisted。寫入：kit 內 `engine/gates.py`、`engine/install.py`、`workflow.py`、`config/account-plan.json`、`config/roles.json`、`templates/CURSOR-USER-RULE.txt`、`templates/PROJECT-AGENTS.md`、五個測試檔、`SHA256SUMS`；八個 `~/.cursor/agents/pw-*.md`；`~/.ai-dev-workflow/CURSOR-USER-RULE.txt`。Claude／Codex adapter、Codex snippet、availability、catalog 不變
- Apply 效果：kit 內 config／engine／workflow.py／tests／templates 更新；八個 `~/.cursor/agents/pw-*.md` 變 `model: inherit`；`~/.ai-dev-workflow/CURSOR-USER-RULE.txt` 更新（Philip 要重新貼）；availability／catalog／activated-core 唔動。
- Rollback：3.0.10 快照（Codex `workflow-review-3.0.10/snapshot`，SHA256SUMS `ef29ea12…`）再 `bootstrap --apply` 即可回到現時部署狀態；managed.json 會將 3.1.0 寫入嘅檔案再次覆蓋為 3.0.10 版本（同一 managed 機制，無需手改）。availability.json 唔受 apply 影響。

## 7. 例外、環境同待辦

- 本 session MCP：chrome-devtools／pdf-viewer／playwright 間歇 connect timeout，GitHub MCP 401（header），部分 marketing／design connector 未登入；全部與本輪本機工作無關，冇改任何憑證或安全設定。
- 待辦（要 Philip 決定或批准）：（1）Codex 覆核 3.1.0；（2）批准 `bootstrap --apply`；（3）重新貼 User Rule；（4）批准一次 Cursor Auto 最小 pilot（真實 model call）以記錄 `cursor:cursor-auto`；（5）cross-Codex 主控 mode 要唔要加。
- 已知限制：Sol／Opus 拒寫未測、Codex Terra／Sol 未 call、runner 未有 INTERRUPTED 狀態、TEST-RESULTS coverage keys 未擴。

## 8. Codex 覆核指引

```text
cd C:/Users/phili/OneDrive/Documents/GitHub/ai-setup2
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe workflow.py verify-package
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe -X utf8=0 workflow.py verify-package
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe -m unittest tests.test_fix_cursor_routing tests.test_fix_cursor_policy tests.test_fix_binding_lifecycle tests.test_fix_install.BootstrapCases -v
diff -r <3.0.12 snapshot>/engine engine ; diff <3.0.12 snapshot>/workflow.py workflow.py ; diff -r <3.0.12 snapshot>/config config ; diff -r <3.0.12 snapshot>/templates templates
diff -r <3.0.12 snapshot>/skills skills ; diff <3.0.12 snapshot>/config/registry.json config/registry.json   (預期無差異)
```

- 政策覆核：八個 Cursor adapter 係咪全部 `model: inherit`＋`readonly: true`、冇 suffix；固定 Cursor backend 係咪喺 preflight、gate、fallback 三處都被拒；auto-selector binding 係咪唔會借用去固定 route（A08），舊 Grok record 改名係咪被拒（A03）。
- 文件覆核：`02-NATIVE-VERIFY.md` Cursor 段有冇將 Auto 寫成已驗收（唔應該）、Fable 風險有冇寫成 guard（唔應該）。
