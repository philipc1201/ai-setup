# Workflow Kit 3.0.3 — Claude 第三輪修正報告（回應 Codex 對 3.0.2 嘅覆核）

2026-09-05｜Philip｜修改位置：`C:/Users/phili/OneDrive/Documents/GitHub/ai-setup2`

## 0. 結論與狀態

- Codex 覆核 3.0.2：R02、R04、R05 關閉；剩 R2-01（P1，`__pycache__` 子目錄繞過 skill 校驗）同 R2-02（P2，升級被拒前已刪走舊資源、journal 不一致）。本輪兩項都已修正，各有回歸測試，並以 Codex 保存嘅 3.0.2 快照證明新測試喺舊版會失敗。
- 保留已確認 workflow 同 94 項 registry：`config/registry.json`、`skills/**`、docs CSV 仍係原 bytes。
- **仍只修套件**：未 `bootstrap --apply`、未 fetch upstream、未改任何全域設定；未 commit／push（HEAD `76a0726`，套件檔案 untracked）。
- 狀態：`INSTALLER_TESTED`（Windows 11，Python 3.13.14 同 3.11.15）= 通過但各 1 個 skipped；`SOURCES_REVIEWED`、`PLATFORMS_READY`、`PROJECT_RELEASE_READY` 未達成。

## 1. 版本固定

| 項目 | 值 |
|---|---|
| 版本 | 3.0.3（`PACKAGE-MANIFEST.json`） |
| SHA256SUMS | 以最終 `SHA256SUMS` 為準（本報告寫入後會再重生成一次；行數同 hash 請直接讀檔） |
| 3.0.2 → 3.0.3 改動 | `engine/install.py`（`kit_files`、`Managed.plan_sync`／`sync`／`remove_stale`、`copy_skill`、`expose_codex`、新 `plan_skill`、`activate_core`、`promote`）；`tests/test_fix_rereview.py`（新增 `R201PycacheBypass`、`R202AtomicSync` 共 6 個）；`00-開始.md`、`README.md`、`docs/CHANGELOG.md`、`evidence/RELEASE-STATUS.md`、`evidence/*.txt`／`TEST-RESULTS.json`（實際 run 重生成）、`evidence/reverification/r2-tests-on-3.0.2-snapshot.txt`、本報告 |
| 基準 | Codex 覆核時保存嘅 3.0.2 快照（`workflow-review-3.0.2/snapshot`）；本輪紅色證據亦以該快照為基準 |

## 2. R2-01、R2-02 處理

| ID | Codex 重現 | 修正 | 回歸測試 |
|---|---|---|---|
| R2-01 P1 | `skills/capability-router/__pycache__/unlisted-reference.md`：`verify-package` 通過、preview 無 conflict／unlisted、apply FILES_PREPARED，檔案進入 Claude global skill、Codex mirror 同 catalog | `install.kit_files` 對 `skills/**` 唔再過濾任何檔案，令校驗集同 skill 複製端（`skill_files`、`stage_custom`、`planned_writes`、mirror）嘅部署集完全相同。`package-manifest` 永遠唔 attest bytecode cache，所以 skills 下嘅 `__pycache__` 檔案一律 `unattested-skill-file` conflict，apply 乜都唔寫，直至該檔案被移除；唔係靠重建 SHA256SUMS 將反例變成已批准檔案。engine／config／tests／examples 嘅 `__pycache__` 維持「唔係 kit 檔案、唔部署」 | `R201PycacheBypass`：Codex 反例逐字重現→conflict、apply 拒絕、home 空；attest 後仍拒絕（cache 不可 attest），移除後先通過；engine cache 唔算 kit 檔案；真實 kit 嘅 skill 部署集等於校驗集 |
| R2-02 P2 | `remove_stale` 邊驗證邊刪：`obsolete.md` 已刪、遇 `z-user-notes.md` 先拋錯；Claude 副本缺資源、mirror 未變、`managed.json`／`activated-core.json` 舊狀態（經 `activate_core` 重現） | `Managed.plan_sync`：先驗證整個目標目錄（extras 必須 journal 記錄且未改、kept 必須 new／unchanged／update、樹內同上層無 link），任何一項唔合即 GateError，磁碟零改動；`Managed.sync`：驗證通過先刪除（每刪一檔即寫 journal）再 put；`copy_skill`、`expose_codex` 改用 `sync`；`activate_core` 先對全部 15 個目標同 mirror `plan_skill`，全部通過先執行；`promote` 喺 demotion 前先對 requested `plan_skill`；`remove_stale` 保留為 `sync` 嘅薄包裝 | `R202AtomicSync`：Codex 排序（`obsolete.md` 前、`z-user-notes.md` 後）喺 `copy_skill`、`activate_core`（15 個合成 global-method rows）、`promote` 三個入口都係「拒絕、檔案／journal／`activated-core.json`／`PROMOTED.json` 原封不動」，移除外來檔案後升級成功、installed == source hash |

**紅色證據**：將新測試複製到 Codex 快照嘅未修改 3.0.2 engine 上執行（`evidence/reverification/r2-tests-on-3.0.2-snapshot.txt`）：6 個測試 3 個失敗，正正係 pycache bypass（3.0.2 `kit_files` 唔含該檔）同 copy_skill／activate_core 嘅 `obsolete.md` 已被刪；其餘 3 個係 guard（`promote` 原本已有前一輪 projection preflight，同 Codex 判斷一致；engine cache；集合相等）喺兩個版本都通過。3.0.3 上 6 個全部通過。

## 3. Windows 實測（本輪）

| 執行 | 結果 | 證據 |
|---|---|---|
| Python 3.13.14，`workflow.py test` | 209 個：0 failures、0 errors、1 skipped；exit 3 | `evidence/all-test-run.txt`、`TEST-RESULTS.json` |
| Python 3.11.15，`workflow.py test` | 209 個：0 failures、0 errors、1 skipped；exit 3 | `evidence/all-test-run-py311.txt`、`TEST-RESULTS.json` `additional_runs` |
| control 模組 | 46/46 | `evidence/control-test-run.txt` |
| browser 模組（Chromium build 1200） | 10/10 | `evidence/browser-test-run.txt` |
| A01–A09 反例 | 9/9 | `evidence/reverification/results.json` |
| R2 測試對 3.0.2 快照 | 3/6 失敗（預期）；對 3.0.3 6/6 通過 | `evidence/reverification/r2-tests-on-3.0.2-snapshot.txt` |
| `verify-package`（UTF-8 同 cp1252） | PACKAGE_BYTES_VERIFIED（見最終 SHA256SUMS） | — |

Skipped 仍係 `test_symlink_escape_rejected`（無 symlink 權限），兩個 interpreter 都照實報 skipped；`workflow.py test` 因此 exit 3。

## 4. 未完成項目／已知限制（唔算通過）

1. 62 個 upstream skills 未 fetch、未 curator review：`SOURCES_REVIEWED` 未達成。
2. 三平台 native 驗收 `NOT_RUN`；`bootstrap --apply` 未執行；Philip 早前批准嘅四項部署決定同 global／plugin 遷移未執行。
3. `test_symlink_escape_rejected` skipped；Linux／macOS 未為 3.0.3 跑。
4. Claude writer `acceptEdits`／`permission_denials` 實際行為屬 live evidence；Codex CLI 0.153.3 有 binary（`…/OpenAI/Codex/bin/<hash>/codex.exe`）但 native model／permissions 未測。
5. F10 維持「保留原行為／待需求確認」。
6. postcheck 仍不列舉 `.git/**`；`external_references` 係 heuristic；collapsed directory 內嘅 junction 只報該目錄。
7. 開發時改完套件檔案要先 `package-manifest`，bootstrap 相關測試先會通過；覆核者用未修改副本唔受影響。

## 5. 覆核指引（Codex）

```text
cd C:/Users/phili/OneDrive/Documents/GitHub/ai-setup2
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe workflow.py verify-package
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe -X utf8=0 workflow.py verify-package
set PW_BROWSER=C:\Users\phili\AppData\Local\ms-playwright\chromium-1200\chrome-win64\chrome.exe
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe workflow.py test          (預期 209 run，0 fail，0 error，1 skipped，exit 3)
C:/Users/phili/.ai-dev-workflow/venv311/Scripts/python.exe workflow.py test       (Python 3.11.15，預期相同)
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe -m unittest tests.test_fix_rereview.R201PycacheBypass tests.test_fix_rereview.R202AtomicSync -v
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe evidence/reverification/reverify_A01_A09.py   (預期 ALL_EXPECTATIONS_MET)
```

- R2-01 覆核：喺副本加 `skills/<id>/__pycache__/x.md`，`bootstrap` preview 應出 `unattested-skill-file`，`--apply` 應 `nothing written`，Claude／Codex／catalog／kit 四個位置都冇該檔；即使重建 manifest 亦應仍然拒絕。
- R2-02 覆核：重跑 Codex 嘅 `activation_failure_probe.py` 對 3.0.3；預期 BLOCKED 時 Claude 副本仍有 `obsolete.md`、`managed.json` 同 `activated-core.json` 唔變、mirror 唔變。
- 任何 bootstrap／init 探測用 `--home <temp>` 或 temp repo；請勿對真實 home 跑 `bootstrap --apply`。
