# Workflow Kit 3.0.4 — Claude 第四輪修正報告（回應 Codex 對 3.0.3 嘅覆核）

2026-09-05｜Philip｜修改位置：`C:/Users/phili/OneDrive/Documents/GitHub/ai-setup2`

## 0. 結論與狀態

- Codex 覆核 3.0.3：R2-01、R2-02 關閉；剩 R3-01（P2，目標／父路徑位置係普通檔案或新 mirror 父路徑係 junction 時預檢漏過，造成部分啟用）。本輪已修正，6 個回歸測試，並以 Codex 保存嘅 3.0.3 快照（engine 逐 byte 相同）證明呢啲測試喺舊版全部失敗。
- 保留已確認 workflow 同 94 項 registry：`config/registry.json`、`skills/**`、docs CSV 仍係原 bytes。
- **仍只修套件**：未 `bootstrap --apply`、未 fetch upstream、未改全域設定；未 commit／push（HEAD `76a0726`，套件檔案 untracked）。
- 狀態：`INSTALLER_TESTED`（Windows 11，Python 3.13.14 同 3.11.15）= 通過但各 1 個 skipped；`SOURCES_REVIEWED`、`PLATFORMS_READY`、`PROJECT_RELEASE_READY` 未達成。

## 1. 版本固定

| 項目 | 值 |
|---|---|
| 版本 | 3.0.4（`PACKAGE-MANIFEST.json`） |
| SHA256SUMS | 以最終 `SHA256SUMS` 為準（本報告寫入後會再重生成一次） |
| 3.0.3 → 3.0.4 改動 | `engine/core.py`（`is_link` 只認 junction／symlink reparse tag）；`engine/install.py`（`Managed.plan_path`、`plan_sync` 先行 `plan_path`、`Managed.put` 檔案父路徑 guard、`plan_skill` 對未存在 mirror 走 `plan_path`、preflight `blocked_parent` 同 `file-in-path` conflict）；`tests/test_fix_rereview.py`（新增 `R301DestinationPreflight` 6 個）；`00-開始.md`、`README.md`、`01-SETUP.md`、`docs/CHANGELOG.md`、`evidence/RELEASE-STATUS.md`、`evidence/*.txt`／`TEST-RESULTS.json`（實際 run 重生成）、`evidence/reverification/r3-tests-on-3.0.3-snapshot.txt`、本報告。`engine/workers.py`、`workflow.py`、`gates.py`、`catalogue.py` 冇改 |
| 基準 | Codex 保存嘅 3.0.3 快照（`workflow-review-3.0.3/snapshot`） |

## 2. R3-01 處理

| Codex 重現 | 修正 | 回歸測試 |
|---|---|---|
| `~/.claude/skills/writing-skills` 或 `~/.agents/skills/writing-skills` 係普通檔案：`plan_sync` 只喺目標係目錄先檢查，`status(folder/'SKILL.md')` 回 `new`，父路徑檢查只拒 link；預檢全過，去到 mkdir 先 `FileExistsError`，前 14 個 skills 已寫，有 `managed.json` 冇 `activated-core.json` | `Managed.plan_path(folder)`：目標同每一層祖先必須不存在或係真正目錄，普通檔案（`managed path is occupied by a file`）或 link（`link on managed path refused`）即 GateError；`plan_sync` 先行 `plan_path`，所以 `copy_skill`、`expose_codex`、`activate_core`（15 個目標先全部 plan）、`promote`（demotion 前先 plan）都喺零改動下拒絕 | `test_activate_core_refuses_when_a_file_occupies_a_target_or_parent`：四個位置（最後一項 skill 本身 × Claude／Codex、父目錄位置 × Claude／Codex）全部零寫入、無 journal、無 activation record，移走後 15 項完整啟用 |
| 新 mirror 父路徑 `.agents/skills` 係 junction：`plan_skill` 只喺 mirror 已存在先 `plan_sync`，Claude 嘅 `brainstorming` 同 journal 已寫先被 `Managed.put` 擋 | `plan_skill` 對未存在嘅 mirror 一樣走 `plan_path`（整條祖先鏈） | `test_activate_core_refuses_new_mirror_under_linked_parent_before_any_write`：零寫入、outside 保持空、無 `.claude/skills`、無 journal |
| （同類）bootstrap 只查 link parent | preflight `blocked_parent`：link → `symlink-parent`，普通檔案 → 新 conflict `file-in-path`（hint：移開再跑）；apply 乜都唔寫 | `test_bootstrap_preview_reports_file_in_path_and_apply_writes_nothing`：`.claude/skills`、`.agents/skills`、`.claude/skills/capability-router`、`.codex` 四個位置係檔案，preview 有 conflict、apply 零寫入 |
| （同類）`Managed.put` 遇檔案父路徑係 traceback | `put` 加 `managed destination parent is a file` guard（GateError） | `test_managed_put_reports_file_parent_as_gate_error` |
| （同類）project promote 目標被檔案佔用 | `plan_skill` 路徑鏈 | `test_promote_refuses_occupied_project_target_before_any_write`：`.claude/skills/<id>` 同 `.agents/skills` 係檔案時零寫入、無 PROMOTED.json；移走後 PROMOTED |
| 加固（非 Codex finding）：`is_link` 以 reparse attribute 判斷會將 OneDrive cloud placeholder 當成 link | 只認 `IO_REPARSE_TAG_MOUNT_POINT`／`IO_REPARSE_TAG_SYMLINK` | `test_is_link_only_for_junction_and_symlink_reparse_tags` |

**紅色證據**（`evidence/reverification/r3-tests-on-3.0.3-snapshot.txt`）：將新測試模組放入 Codex 3.0.3 快照嘅副本，副本 manifest 重生成以免 3.0.3 自己嘅 `checksum-mismatch` guard 掩蓋缺口（`engine/install.py`、`engine/core.py` 同快照逐 byte 相同，diff 已核對）。6 個測試全部失敗：activate_core／put／promote 係部分寫入後 `FileExistsError [WinError 183]`；linked-parent 案例已寫 `managed.json` 同 `brainstorming/SKILL.md`；bootstrap 四個 subtest 都係 apply 後 `FileExistsError`（3.0.3 冇 `file-in-path` conflict）；reparse tag 案例回 True。3.0.4 上 6 個全部通過。

## 3. Windows 實測（本輪）

| 執行 | 結果 | 證據 |
|---|---|---|
| Python 3.13.14，`workflow.py test` | 215 個：0 failures、0 errors、1 skipped；exit 3 | `evidence/all-test-run.txt`、`TEST-RESULTS.json` |
| Python 3.11.15，`workflow.py test` | 215 個：0 failures、0 errors、1 skipped；exit 3 | `evidence/all-test-run-py311.txt`、`TEST-RESULTS.json` `additional_runs` |
| control 模組 | 46/46 | `evidence/control-test-run.txt` |
| browser 模組（Chromium build 1200） | 10/10 | `evidence/browser-test-run.txt` |
| A01–A09 反例 | 9/9 | `evidence/reverification/results.json` |
| R3-01 測試對 3.0.3 快照 | 6/6 失敗（預期）；對 3.0.4 6/6 通過 | `evidence/reverification/r3-tests-on-3.0.3-snapshot.txt` |
| `verify-package`（UTF-8 同 cp1252） | PACKAGE_BYTES_VERIFIED（見最終 SHA256SUMS） | — |

Skipped 仍係 `test_symlink_escape_rejected`（無 symlink 權限）；`workflow.py test` 因此 exit 3。

## 4. 未完成項目／已知限制（唔算通過）

1. 62 個 upstream skills 未 fetch、未 curator review：`SOURCES_REVIEWED` 未達成。
2. 三平台 native 驗收 `NOT_RUN`；`bootstrap --apply` 未執行；Philip 早前批准嘅四項部署決定同 global／plugin 遷移未執行。
3. `test_symlink_escape_rejected` skipped；Linux／macOS 未跑。
4. Claude writer `acceptEdits`／`permission_denials` 實際行為係 live evidence；Codex CLI 0.153.3 有 binary 但 native model／permissions 未測。
5. F10 維持「保留原行為／待需求確認」。
6. postcheck 仍不列舉 `.git/**`；`external_references` 係 heuristic。
7. 開發時改完套件檔案要先 `package-manifest`；覆核者用未修改副本唔受影響。

## 5. 覆核指引（Codex）

```text
cd C:/Users/phili/OneDrive/Documents/GitHub/ai-setup2
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe workflow.py verify-package
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe -X utf8=0 workflow.py verify-package
set PW_BROWSER=C:\Users\phili\AppData\Local\ms-playwright\chromium-1200\chrome-win64\chrome.exe
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe workflow.py test          (預期 215 run，0 fail，0 error，1 skipped，exit 3)
C:/Users/phili/.ai-dev-workflow/venv311/Scripts/python.exe workflow.py test       (Python 3.11.15，預期相同)
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe -m unittest tests.test_fix_rereview.R301DestinationPreflight -v
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe evidence/reverification/reverify_A01_A09.py   (預期 ALL_EXPECTATIONS_MET)
```

- R3-01 覆核：重跑 Codex 嘅 `destination_preflight_probe.py` 同 `new_mirror_parent_probe.py` 對 3.0.4 固定副本；預期 `activate_core` 喺第一個寫入之前 GateError（`occupied by a file`／`link on managed path`），冇新增 skills、冇 `managed.json`、冇 `activated-core.json`，outside 保持空。
- 任何 bootstrap／init 探測用 `--home <temp>` 或 temp repo；請勿對真實 home 跑 `bootstrap --apply`。
