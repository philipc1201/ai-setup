# Workflow Kit 3.0.2 — Claude 第二輪修正報告（回應 Codex 對 3.0.1 嘅覆核）

2026-09-05｜Philip｜修改位置：`C:/Users/phili/OneDrive/Documents/GitHub/ai-setup2`

## 0. 結論與狀態

- Codex 覆核 3.0.1 結論 NO-GO，列出 R01–R05（3 項 P1、2 項 P2）同三項證據校正。本輪由同一 writer 逐項重現、先寫失敗測試、再修正；五項全部有回歸測試（`tests/test_fix_rereview.py`，17 個），證據校正亦已落實。
- 保留已確認 workflow 同 94 項 registry 分類：`config/registry.json`、`skills/**`、docs CSV 仍係原 bytes；冇恢復舊版 controllers。
- **本階段仍只修套件**：未 `bootstrap --apply`、未 fetch upstream、未改任何全域設定；未 commit／push（HEAD 仍係 `76a0726`，套件檔案全部 untracked）。
- 狀態：`INSTALLER_TESTED`（Windows 11，Python 3.13.14 同 3.11.15 兩個宣稱支援版本）= 通過但各有 1 個 skipped；`SOURCES_REVIEWED`、`PLATFORMS_READY`、`PROJECT_RELEASE_READY` 未達成。

## 1. 版本固定

| 項目 | 值 |
|---|---|
| 版本 | 3.0.2（`PACKAGE-MANIFEST.json`） |
| SHA256SUMS | 以最終 `SHA256SUMS` 為準：本報告寫入後 manifest 會再重生成一次，覆核時請直接讀 `SHA256SUMS` 行數同 hash，唔好靠報告內數字 |
| 3.0.1 → 3.0.2 改動檔案 | `engine/core.py`、`engine/install.py`、`engine/workers.py`、`workflow.py`、`tests/test_fix_install.py`（兩個 wiring test 預期）、新增 `tests/test_fix_rereview.py`；文件：`00-開始.md`、`README.md`、`01-SETUP.md`、`docs/CHANGELOG.md`、`evidence/RELEASE-STATUS.md`、`evidence/reverification/reverify_A01_A09.py`、`evidence/CLAUDE-FIX-REPORT-2026-09-05.md`（勘誤註）、本報告；`evidence/*.txt`／`TEST-RESULTS.json` 由實際 run 重生成 |
| 修改前備份 | 3.0.0：`ai-setup2-v3.0.0-backup-before-fix.zip`（SHA-256 `4c587e69…`）；3.0.1 → 3.0.2 嘅差異可由 Codex 覆核時保存嘅 3.0.1 快照對照 |

## 2. R01–R05 處理

| ID | Codex 重現 | 修正 | 回歸測試 |
|---|---|---|---|
| R01 P1 | `skills/capability-router/unlisted-reference.md` 未列入 SHA256SUMS，仍被裝入 `~/.claude/skills`、`~/.agents/skills`、catalog | `install.kit_manifest` 對照 SHA256SUMS：`skills/**` 未列入→preflight conflict `unattested-skill-file`；任何將部署檔案 bytes 同 checksum 行不符→`checksum-mismatch`；有 conflict 即 `apply` 乜都唔寫。engine／config／tests／examples 未列入檔案維持「點名、唔部署」（kit 副本仍完全 attested） | `R01UnattestedSkillFiles`：unlisted skill file 三個 runtime 位置＋kit 都冇部署；attest 後四個位置一致部署；listed 檔案改過 bytes 即拒絕；engine 未列入檔案維持舊政策 |
| R02 P2 | 改 worker 內 `.agents/skills/<id>/SKILL.md` 後 `inspect-worker` CLI 回 PASS | 新 `workers.inspect_worker`：scope 檢查＋`projection_check`＋record 一致性（bundle digest、worker id、worktree）；record 唔匹配即豁免全部失效並記 violation；CLI exit 1 | `R02InspectWorkerEntry`：intact→PASS；改檔→SCOPE_VIOLATION／PROJECTION_TAMPERED、CLI exit 1；投放目錄被刪→TAMPERED；record 屬另一 bundle／worktree→violation；unknown worker→refused |
| R03 P2 | 新版本刪除 `obsolete.md` 後，兩份啟用副本仍有該檔，`installed_hash` 記錄混合 tree | `Managed.remove_stale`：只刪 journal 記錄且 bytes 未改嘅舊檔；`copy_skill`／`expose_codex` 同步後要求 installed == source hash；bootstrap 升級對 global control skills 同 mirror 同樣處理（preview `will_remove`）；非 journal 或改過嘅檔案→拒絕（`unmanaged-extra`／GateError） | `R03SupersededResources`：copy_skill 移除舊檔、hash 相等；user-modified／foreign extra 永不刪除並拒絕；promote 換 pin 後兩份副本都冇 `obsolete.md`、`installed_hash`==`source_hash`；bootstrap 升級移除 owned 舊檔、foreign→conflict |
| R04 P1 | `core.ignorecase=true` 下寫 `.CLAUDE/skills/unapproved/SKILL.md`，inspect 回 PASS | `workers.ignorecase(repo)` 讀 git `core.ignorecase`；大小寫不敏感 checkout 上 protected／allowed／projected 同 git 路徑全部 casefold 比對（`allowed_change(..., ignorecase)`、`ignored_protected`） | `R04CaseInsensitiveCheckout`：`.CLAUDE/…`→SCOPE_VIOLATION；`.CLAUDE/skills/x` 對 projected `.claude/skills/x` 豁免、對 other 唔豁免；`SRC/a.py` 喺 `src/**` 內；`DOCS/AI`、`Agents.md` 仍 protected；ignorecase=false 唔 fold |
| R05 P1 | Python 3.11 無 `Path.is_junction`，junction parent 放行寫入 | `core.is_link`：symlink 或 `os.lstat().st_file_attributes` reparse-point（3.11 可用）；`Managed.put`／`status`／preflight／`contained`／`tree_hash`／worker junction／projection_check 全部共用 | `R05LinkGuardsWithoutIsJunction`（喺 `Path.is_junction` 被強制回 False 嘅環境下跑）：junction parent 拒絕、preview `symlink-parent`、目標目錄零寫入；`contained`／`tree_hash` 拒絕 junction；worker 建 junction 被報 |

R05 另有實際 3.11 證據：`evidence/all-test-run-py311.txt`（venv `C:/Users/phili/.ai-dev-workflow/venv311`，Python 3.11.15，pinned dependencies）全套 203 個通過，含上述測試。

## 3. 證據校正（回應 Codex 第四節）

1. **A03**：`reverify_A01_A09.py` 改用實際存在嘅 worker id `one`，斷言拒絕原因係 `promote the approved bundle before dispatch`，並斷言冇 worktree 同冇 `pw/one` branch 留低。重跑結果 `pre_promotion_prepare` 即係該 guard 訊息。
2. **Codex CLI**：codex-cli 0.153.3 由 Codex app 安裝於 `C:/Users/phili/AppData/Local/OpenAI/Codex/bin/2d468d2a6f48dd72/codex.exe`；本 session PATH 入面嘅 `…/OpenAI/Codex/bin` 係指向唔存在目錄嘅 link，所以 `shutil.which('codex')` 搵唔到。3.0.1 報告「未安裝」係錯，已加勘誤註。CLI 存在唔等於 native model／permissions 已驗收。
3. **檔案數**：3.0.1 報告寫 69 係最後一次 manifest 重生成前嘅值；本輪一律以 `SHA256SUMS` 為準。
4. **F10**：維持「保留原行為／待需求確認」，唔當已解決；CHANGELOG 同本報告都咁寫。
5. **Skipped／NOT_RUN**：兩個 interpreter 各 1 個 skipped（`test_symlink_escape_rejected`，無 symlink 權限），`workflow.py test` exit 3；native 行為全部 NOT_RUN。

## 4. Windows 實測（本輪）

| 執行 | 結果 | 證據 |
|---|---|---|
| Python 3.13.14，`workflow.py test` | 203 個：0 failures、0 errors、1 skipped；exit 3 | `evidence/all-test-run.txt`、`TEST-RESULTS.json` |
| Python 3.11.15，`workflow.py test` | 203 個：0 failures、0 errors、1 skipped；exit 3 | `evidence/all-test-run-py311.txt`、`TEST-RESULTS.json` `additional_runs` |
| control 模組 | 46/46 | `evidence/control-test-run.txt` |
| browser 模組（Chromium build 1200） | 10/10 | `evidence/browser-test-run.txt` |
| `verify-package` | PACKAGE_BYTES_VERIFIED（見最終 SHA256SUMS） | — |
| A01–A09 反例（A03 修正後） | 9/9 全部符合 | `evidence/reverification/results.json` |

Codex 喺 3.0.1 嘅 3.11 全套見到 4 failures＋1 error；3.0.2 同一 interpreter 版本係 0／0。

## 5. 未完成項目／已知限制（唔算通過）

1. 62 個 upstream skills 未 fetch、未 curator review：`SOURCES_REVIEWED` 未達成。
2. 三平台 native 驗收 `NOT_RUN`；`bootstrap --apply` 未執行；Philip 早前批准嘅四項部署決定未執行；global／plugin 遷移未做。
3. `test_symlink_escape_rejected` 兩個 interpreter 都 skipped（無 symlink 權限）；Linux／macOS 未為 3.0.2 跑。
4. Claude writer `acceptEdits`／`permission_denials` 實際行為係 live evidence；Codex CLI 有 binary 但 native model／permissions 未測。
5. postcheck 仍不列舉 `.git/**`；`external_references` 係 heuristic；`ignored_protected` 對 collapsed directory 內嘅 junction 只報該目錄，唔逐個命名。
6. 開發時改完任何套件檔案要先 `package-manifest`，否則 bootstrap 相關測試會以 `checksum-mismatch` 拒絕（R01 設計結果）；覆核者用未修改嘅副本唔受影響。

## 6. 覆核指引（Codex）

```text
cd C:/Users/phili/OneDrive/Documents/GitHub/ai-setup2
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe workflow.py verify-package
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe -X utf8=0 workflow.py verify-package
set PW_BROWSER=C:\Users\phili\AppData\Local\ms-playwright\chromium-1200\chrome-win64\chrome.exe
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe workflow.py test          (預期 203 run，0 fail，0 error，1 skipped，exit 3)
C:/Users/phili/.ai-dev-workflow/venv311/Scripts/python.exe workflow.py test       (Python 3.11.15，預期相同)
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe -m unittest tests.test_fix_rereview -v   (R01–R05，17 個)
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe evidence/reverification/reverify_A01_A09.py   (預期 ALL_EXPECTATIONS_MET)
```

- 任何 bootstrap／init 探測用 `--home <temp>` 或 temp repo；請勿對真實 home 跑 `bootstrap --apply`（未批准部署）。
- R01 覆核：喺副本加一個未列入嘅 skill 檔案，`bootstrap`（preview）應出 `unattested-skill-file`，`--apply` 應 `nothing written`，四個位置都冇該檔。R04 覆核：`git config core.ignorecase true` 嘅 repo 寫 `.CLAUDE/…`，`inspect` 應 SCOPE_VIOLATION。R05 覆核：用 3.11 venv 跑 `tests.test_fix_rereview.R05LinkGuardsWithoutIsJunction`。
- 所有 fixture approval／availability 都係合成資料，唔係 Philip 真實授權或平台可用性證據。
