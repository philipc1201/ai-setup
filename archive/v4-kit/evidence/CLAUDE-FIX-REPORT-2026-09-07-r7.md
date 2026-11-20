# Workflow Kit 3.0.7 — Claude 第七輪修正報告（Cursor 兩條 usage line 路由 + E 步文件備註）

> 歷史註記（3.1.0，2026-09-08）：本報告描述嘅Cursor逐role model／effort（兩條usage line）政策已被Philip 2026-09-08決定取代，Cursor自3.1.0起一律用Auto、adapter用inherit。內容保留原樣作歷史；現行政策見`02-NATIVE-VERIFY.md`同`docs/CHANGELOG.md` 3.1.0段。

2026-09-07｜Philip｜修改位置：`C:/Users/phili/OneDrive/Documents/GitHub/ai-setup2`

## 0. 結論與狀態

- 本版由 Philip 2026-09-07 嘅決定觸發（唔係 Codex finding）：Cursor 行兩條 usage line。Line 1 = Cursor Models pool（`grok-4.6`，五個操作型 role）；line 2 = Other Models pool，只限 review／advisor 三個 role（independent-reviewer `gpt-5.6-sol` high、architecture-advisor `claude-fable-5-1` high、design-director `claude-opus-5` high）。Sonnet 5 唔再係 Cursor 路由，亦冇 fallback 鏈。Claude／Codex 側 adapter 不變。
- 同時落 3.0.6 部署後 E 步嘅兩個文件備註（E-01 worker worktree 冇 PROMOTED.json、E-02 `--max-turns` 被 help 隱藏），同三個 registry `notes`（impeccable curator guard、vercel LICENSE 研究結果；repo、commit、tier、dependencies、promote_allowed 全部不變）。
- **仍只修套件**：未 `bootstrap --apply`、未改全域設定、未 fetch 上游；未 commit／push（HEAD `76a0726`，套件檔案 untracked）。真實 home 冇任何改動；`~/.cursor/agents/pw-*.md` 仍係 3.0.6 生成嘅 Claude-column 版本，等 Codex review 同 Philip 批 apply。
- 狀態：`INSTALLER_TESTED`（Windows 11，Python 3.13.14 同 3.11.15）= 通過但各 1 個 skipped；`SOURCES_REVIEWED` 已達成（2026-09-06，60/60 curator review，記錄喺 `~/.ai-dev-workflow/SETUP-CHECKPOINT.json`）；`PLATFORMS_READY`、`PROJECT_RELEASE_READY` 未達成。

## 1. 版本固定

| 項目 | 值 |
|---|---|
| 版本 | 3.0.7（`PACKAGE-MANIFEST.json`） |
| SHA256SUMS／PACKAGE-MANIFEST.json SHA-256 | 以最終 `SHA256SUMS` 為準（本報告寫入後會再重生成一次；固定值見交付訊息） |
| 3.0.6 → 3.0.7 改動 | `config/roles.json`（8 個 role 加 `cursor` 欄；三個 line-2 role 嘅 `effort.cursor` = high）；`config/account-plan.json`（加 `grok-4.6`；每個 Cursor 有提供嘅 model 加 `cursor_pool`，已知 slug 加 `cursor_id`；`route_strategy` 以 `cursor_line1`／`cursor_line1_ui`／`cursor_line2_*` 取代 `cursor_ui`；加 `cursor_lines` 說明）；`config/registry.json`（三個 `notes` 字串）；`engine/install.py`（`role_efforts` 驗證 cursor 欄、adapter 寫 `cursor_id`／kit id、`draft_bundle` 由 `route_strategy` 派生）；`tests/test_fix_install.py`（三個 assertion：role effort 政策、adapter model、Cursor project draft 起始 model）；新增 `tests/test_fix_cursor_routing.py`（8 個）；`01-SETUP.md`、`02-NATIVE-VERIFY.md`、`00-開始.md`、`README.md`、`docs/ACCOUNT-ROUTING.md`、`docs/SOURCE-COVERAGE.md`、`docs/CHANGELOG.md`、`templates/CURSOR-USER-RULE.txt`、`templates/PROJECT-AGENTS.md`、`evidence/RELEASE-STATUS.md`、`evidence/*.txt`／`TEST-RESULTS.json`（實際 run 重生成）、`evidence/reverification/results.json`（重跑）、`evidence/reverification/cr-tests-on-3.0.6-snapshot.txt`（新）、本報告 |
| 不變 | `engine/core.py`、`gates.py`、`catalogue.py`、`workers.py`、`media.py`、`profiles.py`、`workflow.py`、`skills/**`、docs CSV、`templates/GLOBAL-AGENTS.md`、`CODEX-CONFIG-SNIPPET` 生成邏輯 |
| 基準 | 3.0.6 來源 tree（SHA256SUMS SHA-256 `b0499f393fd23c5703572a30529d44a32082629d6b4ec7c37fa4c10d1029e886`），改動前複製到 scratch 做紅色證據；Codex 手上嘅 3.0.6 快照應該逐 byte 相同 |

## 2. 決定嘅事實基礎（2026-09-07 讀取，見 `docs/SOURCE-COVERAGE.md`）

| 來源 | 讀到嘅事實 | 點樣入 kit |
|---|---|---|
| cursor.com/docs/models、/docs/models-and-pricing | 兩個 pool：Cursor Models（Composer 2.5 $0.5/$2.5、Grok 4.6 $2/$6 每百萬 token 入/出，「significantly more included usage」）同 Other Models（Sonnet 5 $2/$10、Opus 5 $5/$25、Fable 5.1 $10/$50、GPT-5.6 Sol $4/$20，按 API 價扣 Cursor 自己嘅 pool）；Auto 按被 route 到嘅 model 計價，第三方另加 $0.25/M；Cursor 列表冇 GPT-6 Astra；Fable 5.1 Privacy Mode 要先批 data retention | `cursor_pool`、`cursor_lines`、ACCOUNT-ROUTING quota 段；Auto 唔入 bundle |
| cursor.com/docs/subagents | `~/.cursor/agents` 支援；`model:` 接受具體 id 加 `[effort=high]` 之類方括號參數 | adapter 格式不變（`<id>[effort=<e>]`） |
| 本機 Cursor 3.19.7 bundle（唯讀 grep） | slug `grok-4.6`、`grok-4.6-medium`、`composer-2.5`、`claude-opus-5`、`claude-sonnet-5`；Fable 只有 Bedrock 式 `us.anthropic.claude-fable-5` | `cursor_id` 只記已見到嘅 slug；`claude-fable-5-1` 留 kit id，E 步核實 |
| Philip 決定 | 唔要 fallback 鏈；操作型全部 line 1；review／advisor 先用 line 2 | roles.json cursor 欄；tests 鎖定分線 |

## 3. Windows 實測（本輪）

| 執行 | 結果 | 證據 |
|---|---|---|
| Python 3.13.14，`workflow.py test` | 226 個：0 failures、0 errors、1 skipped；exit 3 | `evidence/all-test-run.txt`、`TEST-RESULTS.json` |
| Python 3.11.15，`workflow.py test` | 226 個：0 failures、0 errors、1 skipped；exit 3 | `evidence/all-test-run-py311.txt`、`TEST-RESULTS.json` `additional_runs` |
| control 模組 | 46/46 | `evidence/control-test-run.txt` |
| browser 模組（Chromium 143.0.7499.4，Playwright build 1200） | 10/10 | `evidence/browser-test-run.txt` |
| A01–A09 反例 | 9/9 ALL_EXPECTATIONS_MET | `evidence/reverification/results.json` |
| 新測試模組對 3.0.6 快照（紅色證據） | 8 個全部唔過：3 failures + 5 errors（`KeyError: 'cursor'`、`KeyError: 'grok-4.6'`、`cursor_ui` 仍存在、draft 仍係 Sonnet 5、文件冇 grok-4.6）；對 3.0.7 全部通過 | `evidence/reverification/cr-tests-on-3.0.6-snapshot.txt` |
| `verify-package`（UTF-8） | PACKAGE_BYTES_VERIFIED（見最終 SHA256SUMS） | — |

前兩次完整 release run 各有 1 個 failure，都係 `tests/test_fix_install.py::DraftCases::test_draft_reads_setup_state`：舊測試預期 Cursor project 嘅 discovery draft 用 `claude-sonnet-5`（舊政策），同 3.0.7 嘅 `cursor_line1` 派生相衝；改咗預期（`grok-4.6`），唔係改程式。第一次 run 另外因為 A01–A09 反例喺 manifest 生成之後重寫 `results.json`，令 `verify-package` 短暫 BLOCKED；重生成 manifest 後消失，最終 run 順序係 反例 → manifest → 全套測試 → evidence → manifest。

Skipped 仍係 `test_symlink_escape_rejected`（無 symlink 權限）；`workflow.py test` 因此 exit 3。原生載入實測（cursor／codex）本輪冇做：Cursor slug 同 effort 值係候選，要 E 步 picker 實測。`TEST-RESULTS.json` 嘅 `coverage` 鍵未加 3.0.7 項目（release 腳本嘅固定清單），覆蓋以本報告同 CHANGELOG 嘅測試表為準。

## 4. 未完成項目／已知限制（唔算通過）

1. `claude-fable-5-1` 嘅 Cursor picker slug 未核實；核實後如有不同，改 `account-plan.json` `cursor_id` 再 bootstrap（config 改動，唔手改 adapter）。`grok-4.6` 嘅 effort 值（low／medium／high）係候選。
2. 本版未 `bootstrap --apply`；apply 後 8 個未手改嘅 Cursor adapter 會更新，`CURSOR-USER-RULE.txt` 有改要重新貼入 Cursor Settings → Customize → Rules → User Rules。
3. `record-binding --platform cursor` 逐個 model（grok-4.6、gpt-5.6-sol、claude-fable-5-1、claude-opus-5）未做；Codex／Cursor E 步仍 NOT_RUN；Fable 5.1 喺 Claude 側都未有 AVAILABLE 記錄。
4. `test_symlink_escape_rejected` skipped；Linux／macOS 未跑。
5. vercel 兩個 id 維持 NOT_FETCHED（等上游 LICENSE）；impeccable 留喺 catalogue 唔預設 promote。

## 5. 覆核指引（Codex）

```text
cd C:/Users/phili/OneDrive/Documents/GitHub/ai-setup2
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe workflow.py verify-package
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe -X utf8=0 workflow.py verify-package
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe -m unittest tests.test_fix_cursor_routing -v
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe -m unittest tests.test_fix_install.BootstrapCases tests.test_fix_install.DraftCases -v
diff -r <3.0.6 snapshot>/engine engine        (預期只有 engine/install.py 三處差異)
diff <3.0.6 snapshot>/config/registry.json config/registry.json   (預期只有三個 notes 字串)
```

- 政策覆核：`config/roles.json` 嘅 `cursor` 欄同 `config/account-plan.json` 嘅 `route_strategy`／`cursor_lines` 係咪同 Philip 2026-09-07 決定一致（line 1 五個 role grok-4.6 medium；line 2 三個 role 如上；Sonnet 5 唔喺任何 Cursor 路由）。
- 文件覆核：`02-NATIVE-VERIFY.md` Cursor 段（User Rules 位置、slug 核實、逐 model record-binding、Fable privacy 批准）、Claude 段第三點（E-02）、`templates/PROJECT-AGENTS.md`（E-01）。
- 反例：喺 3.0.6 快照放入 `tests/test_fix_cursor_routing.py` 應該失敗（`cr-tests-on-3.0.6-snapshot.txt`）；喺 3.0.7 通過。
