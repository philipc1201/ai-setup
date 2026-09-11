# Workflow Kit 3.0.1 — Claude 修正報告（供 Codex 獨立覆核）

> 勘誤（見 `CLAUDE-FIX-REPORT-2026-09-05-r2.md`）：Codex CLI 0.153.3 其實由 Codex app 安裝於 `C:/Users/phili/AppData/Local/OpenAI/Codex/bin/<hash>/codex.exe`，只係唔喺本 session 嘅 PATH（第 0／6 節「未裝」係錯）；A03 反例原本用咗不存在嘅 worker id，已改正；本文寫嘅 checksum 數目（69）係最後一次 manifest 重生成之前嘅值，以 manifest 為準。3.0.1 已被 Codex 覆核為 NO-GO（R01–R05），修正版係 3.0.2。

2026-09-05｜Philip｜修改位置：`C:/Users/phili/OneDrive/Documents/GitHub/ai-setup2`

## 0. 結論與狀態

- 依 Codex audit（`CODEX-WORKFLOW-AUDIT-2026-09-05.md`）處理 F01–F11 全部，另加「其他落地事項」三項（O1 部署副本可驗證、O2 adapter effort、O3 Claude writer 權限模式）。
- 每項先由獨立 agent 讀碼並重現（scratch fixture，唔碰真實 home），再由 skeptic 嘗試反駁；唯一被反駁嘅係 F10（skeptic 指出 hard dependency 係刻意設計）。Owner 決定見第 5 節。
- 保留已確認 workflow 同 94 項 registry 分類：`config/registry.json`、`skills/**`、docs CSV 完全冇改（bytes 相同）；冇恢復任何舊版 controllers。
- **本階段只修套件**：未跑 `bootstrap --apply`、未 fetch 任何 upstream、未改 `~/.claude`／`~/.codex`／`~/.cursor`／`~/.agents`／`~/.ai-dev-workflow`（後者只有本次用嘅 venv 同 local-evidence 資料夾）。未 commit、未 push（`git status` 仍係全部 untracked）。
- 狀態：`INSTALLER_TESTED`（Windows 11，本次）= 通過但有 1 個 skipped；`SOURCES_REVIEWED`、`PLATFORMS_READY`、`PROJECT_RELEASE_READY` 全部未達成。

## 1. 版本固定

| 項目 | 值 |
|---|---|
| 受查 baseline | `C:/Users/phili/Downloads/PHILIP-WORKFLOW-INSTALL-KIT-v3.0.0.zip`，SHA-256 `9db6c580b20f2681f93fec0f8d0666aa7e6b684c5e5787b1401ea937ce5ce037`（同 audit 一致） |
| 修改前備份 | `C:/Users/phili/OneDrive/Documents/GitHub/ai-setup2-v3.0.0-backup-before-fix.zip`，SHA-256 `4c587e6914e1cd0032129343e194b630e834c19c4a9894e8af22389187d7c361`；zip 內每個套件檔案同原 SHA256SUMS 逐一吻合（0 mismatch）；另含之前一次探路測試留低嘅 `__pycache__`，可忽略 |
| 修改後 | `PACKAGE-MANIFEST.json` version `3.0.1`，`SHA256SUMS` 69 行（68 個檔案＋manifest），`python workflow.py verify-package` → `PACKAGE_BYTES_VERIFIED` |
| Git | HEAD 仍係 `76a0726`（只有 `.gitattributes`）；套件檔案全部 untracked，冇 add／commit／push |

## 2. 修改清單

程式（LF、UTF-8 無 BOM，已逐檔 byte scan）：

| 檔案 | 主要改動 |
|---|---|
| `engine/core.py` | `read_text()`（utf-8-sig）；`run()` subprocess 以 utf-8/surrogateescape 解碼；`verify_package` 用 utf-8 讀 SHA256SUMS；`PROJECT_TIERS`；`write_package_manifest()` |
| `engine/install.py` | `Managed.status`、`planned_writes`、`preflight`（全計劃分類、conflict hint、junction 視為 link）、apply 有 conflict 即 `nothing written`；`kit_manifest`（部署副本 `kit/SHA256SUMS`、`bootstrap.json` `kit` 記錄）；`role_efforts`／`agent_files`；`draft_bundle`；`init` 以 bytes append `.gitignore`、phase-neutral CURRENT-STATE；`promote` 寫完整 `PROMOTED.json` 並回傳 dict（含 `not_materialised`）；`doctor` 加 `kit`／`kit_verification`；版本由 manifest 派生 |
| `engine/workers.py` | Claude writer `acceptEdits`；`ignored_protected`／`inspect(..., projected=())`；`projection_preflight`／`project_skills`／`projection_check`／projection record；dispatch preview 要求 clean primary 並做 preflight；prompt 加 phase／bundle_digest／active_selections／projected_inputs；`permission_denials` 解析；acceptance 做 projection_check |
| `engine/catalogue.py` | `file_manifest`（完整 review_signals）、`external_references`、`_UPSTREAM_LICENSES` 保留名；`review_scripts` 集合等於 manifest；`pinned`／`pin_status`；`usable` 比對 registry pin；pin 改變自動 re-stage（未改過嘅 stage）；`index` 顯示 `PIN_DRIFT` |
| `engine/gates.py` | tier ⇔ operation `tool-profile` 綁定；missing dependencies 一次過列出 |
| `workflow.py` | stdout／stderr reconfigure utf-8；`draft` 讀 SETUP-STATE、`--mode`、拒絕非 git-ignored destination；`inspect-worker` 傳 projected paths；`package-manifest` 子命令；copy-check utf-8-sig |
| `config/roles.json` | 每個 role 加 `effort.{claude,codex,cursor}` |
| `templates/PROJECT-AGENTS.md`、`templates/GLOBAL-AGENTS.md` | 讀取次序（SETUP-STATE → PROMOTED.json → CURRENT-STATE）、not_materialised 說明、用 `kit.interpreter` 執行部署副本 |
| `tests/test_control.py`、`tests/test_additional.py` | 只加 `encoding='utf-8'`（hygiene） |

新增：`tests/test_encoding.py`（5）、`tests/test_fix_install.py`（35）、`tests/test_fix_workers.py`（31）、`tests/test_fix_catalogue_gates.py`（25）、`docs/CHANGELOG.md`、`evidence/reverification/reverify_A01_A09.py`＋`results.json`、本報告。

文件：`00-開始.md`、`README.md`（3.0.1 同行為變更）、`01-SETUP.md`（UTF-8 診斷句、preview／conflict 流程、部署副本核對、effort 來源、pin 改變、curator report 規則）、`02-NATIVE-VERIFY.md`（literal writer argv 同四步實測）、`03-PROJECT.md`（bundle 路徑、draft 規則、not_materialised、projection、新 session 讀取次序、web-quality 選法）、`docs/ACCEPTANCE.md`、`docs/ACCOUNT-ROUTING.md`、`docs/ARCHITECTURE.md`、`evidence/RELEASE-STATUS.md`、`evidence/*.txt`／`TEST-RESULTS.json`（由本次實際 run 重新產生）。

每項 finding 嘅原問題／修正／覆蓋測試對照表見 `docs/CHANGELOG.md`。

## 3. Windows 實測結果

環境：Windows 11 10.0.26200，Python 3.13.14（`C:/Users/phili/.ai-dev-workflow/venv`，PyYAML 6.0.3、playwright 1.57.0、Pillow 12.3.0），Chromium 143.0.7499.4（Playwright build 1200），git 2.54，無 symlink 權限（Developer Mode 關）。

| 執行 | 結果 | 證據 |
|---|---|---|
| `python workflow.py verify-package`（修正後、重生成 manifest 後） | `PACKAGE_BYTES_VERIFIED`，69 個檔案 | 本報告第 1 節 |
| `python -X utf8=0 workflow.py verify-package`（cp1252 locale，唔設 PYTHONUTF8） | 修正後由 tests/test_encoding.py 以 child interpreter 驗證（3.0.0 係 `missing file: 00-開始.md`） | `evidence/all-test-run.txt` 內 `test_cli_verify_package_non_ascii_manifest_name` |
| `python workflow.py test`（全套 discover） | 186 個：0 failures、0 errors、1 skipped；runner exit 3（有 skip 即唔算 acceptance） | `evidence/all-test-run.txt`、`evidence/TEST-RESULTS.json` |
| `python -m unittest tests.test_control -v` | 46/46 | `evidence/control-test-run.txt` |
| `python -m unittest tests.test_browser -v`（`PW_BROWSER` 指向 build 1200） | 10/10 | `evidence/browser-test-run.txt` |
| 整合後第一次全套（release 前） | 186 個：185 pass、1 skipped | `~/.ai-dev-workflow/local-evidence/integrated-suite-run-1.txt` |
| 各 cluster 於 `-X utf8=0`、PYTHONUTF8 移除下重跑自己模組 | `test_encoding` 5/5；`test_fix_install` 35/35；`test_fix_workers` 31/31；`test_fix_catalogue_gates` 25/25；Phase 0 時整套（當時 95 個）94 pass＋1 skip | 各 agent 報告；可用第 7 節命令重現 |

Skipped 嘅唯一測試：`tests.test_additional.Additional.test_symlink_escape_rejected`（`symlinks unavailable`），同 3.0.0 baseline 喺本機一樣；唔當通過。Windows junction 情境由 `tests/test_fix_workers.py` 實際執行（唔係 skip）。

## 4. Workflow 反例驗證（A01–A09）

Script：`evidence/reverification/reverify_A01_A09.py`（同 Codex `reproduce_findings.py` 一樣嘅 fixture、隔離方式同 temp home），結果 `evidence/reverification/results.json`：**9/9 全部 expectations 成立**（`ALL_EXPECTATIONS_MET`）。

| Case | 3.0.0（audit 重現） | 3.0.1（本次） |
|---|---|---|
| A01 draft mode | triad repo draft 出 single-primary | 舊路徑 `.ai/discovery-bundle.json` 被拒（exit 2，冇寫檔）；`.ai/local/` 路徑 exit 0，mode＝cross-platform-triad、platform＝cursor，primary 保持 clean |
| A02 approved bundle blocks worker | prepare 因 untracked bundle 報 dirty | bundle 放 `.ai/local/`：approve／authorize／prepare 成功，worktree 喺 approved baseline；舊路徑仍會令 primary dirty（clean gate 保留） |
| A03 state + worker skills | SETUP-STATE 仍 discovery；worker 冇 skill | 未 promote 就 prepare 被拒且冇 worktree 留低；PROMOTED.json 有 phase／write_owner／base_sha／bundle；worker 兩個 discovery dir 都有 hash 相符嘅 skill；projection record 存在；CURRENT-STATE bytes 不變、receipt 仍有效 |
| A04 ignored protected file | DIFF_SCOPE_PASS、files=[] | `.ai/local/unauthorized.txt` → SCOPE_VIOLATION；`.next/server/app/[slug]/page.js` 之類 ignored build output → DIFF_SCOPE_PASS，冇 exception |
| A05 pin + review coverage | review_signals=[]；SKILL.md-only 可 REVIEWED；pin 不符仍 usable | review_signals 含 `helper.cmd`、`references/constraints.md`；SKILL.md-only report 被拒並點名；完整 report 通過；`usable()` 以 `registry pin` 拒絕 |
| A06 tool profile | promote 回 `[]` | operation `build` 被 validate 拒絕；promote 回 dict，profile 記入 `not_materialised`（NOT_MATERIALISED），輸出無 PASS 字眼 |
| A07 web-quality | 一次只報一個 missing id | registry dependencies 不變（owner 決定）；router 單獨選擇時一次過列出五個 leaf；leaf 單獨選擇仍 VALID |
| A08 preview / partial apply | preview 3 條路徑；apply 寫咗 45 個檔案先停 | preview 列出 conflict（unmanaged-exists）同完整計劃；apply `nothing written`，home 只剩 seed 檔案；`.claude/CLAUDE.md` 冇建立 |
| A09 installed verifier | 部署副本缺 manifest | `verify_package(state/kit)` → PACKAGE_BYTES_VERIFIED；`bootstrap.json` 記錄 interpreter／version；doctor `kit_verification` |

備註：第一次 re-run A04 第二個 expectation 失敗，原因係 fixture 留低咗一個空嘅 `.ai/local/` 目錄，git `--directory` 會列出佢，而 kit 正確地將 protected pattern 下嘅 ignored 目錄（即使空）視為 hit（fail-closed）。修正 fixture（移除空目錄）後通過；kit 行為冇改。

## 5. Owner 決定同與 audit 建議嘅差異

- **F10**：唔改 registry 依賴語義（skeptic 指出 hard dependency 係刻意設計，且 01-SETUP 禁止為測試改 registry）；只改錯誤訊息（一次過列出全部缺少 id）同文件。如日後決定 router 可單獨批准，屬另一次明確決定。
- **O2**：只將文件明確要求嘅 independent-reviewer、architecture-advisor 嘅 codex effort 設 high；design-director、release-verifier 維持 medium；Cursor 跟 Claude effort。
- **F09**：用 `NOT_MATERIALISED`（附 tier 同 note）取代 audit 建議嘅 CONFIGURED／ADAPTER_REQUIRED／NOT_APPLICABLE 標籤，避免「已選＝已備妥」同 NOT_APPLICABLE 語義混淆；tool profile 命令仍綁 bundle acceptance 用 `acceptance --execute` 執行。
- **O1**：SHA256SUMS 未列出嘅檔案「點名且唔部署」，而唔係整個 bootstrap 拒絕（否則開發 tree 上任何新增檔案都會令 bootstrap 失敗）；來源 tree 完全冇 SHA256SUMS 先會拒絕。
- **F03**：可執行 bundle／receipt／worker log 一律 machine-local（`.ai/local/`），持久決定另行 commit；`core.clean()` 同 approve／authorize gate 不放寬。
- 版本：`PACKAGE-MANIFEST.json` 升 3.0.1，程式由 manifest 派生版本；`config/registry.json` 嘅 `version` 欄同記錄一律不動。

## 6. 未完成項目／已知限制（唔算通過）

1. 62 個普通 upstream skills 未 fetch、未 curator review：`SOURCES_REVIEWED` 未達成。
2. 三平台 native 驗收（`02-NATIVE-VERIFY.md`）`NOT_RUN`；`bootstrap --apply` 未執行；`~/.codex/AGENTS.md`、`config.toml`、superpowers plugins 嘅遷移決定已由 Philip 批准但未執行。
3. Codex CLI 未安裝於此機（PATH 指向唔存在嘅 `~/.codex/packages/standalone/current/bin`），`dispatch --execute` 同 Codex 驗收留待。
4. `test_symlink_escape_rejected` skipped（無 symlink 權限）；Linux／macOS 未為 3.0.1 重跑。
5. Claude writer `acceptEdits` 同 `permission_denials` 嘅實際行為屬 live evidence（`02-NATIVE-VERIFY.md` 四步），無 unit test 可以代替。
6. postcheck 不列舉 `.git/**`；`external_references` 只係 heuristic；`tree_hash` 會 hash 穿 projected tree 內較深嘅 junction；OneDrive 只讀屬性令 superseded stage 清理失敗時要手動移除（GateError 已指明路徑）。
7. `01-SETUP.md` A.4 寫「全新 home 係 83 條路徑」係本次觀察值，會隨檔案數變動。

## 7. 覆核指引（Codex）

```text
cd C:/Users/phili/OneDrive/Documents/GitHub/ai-setup2
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe workflow.py verify-package
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe -X utf8=0 workflow.py verify-package
set PW_BROWSER=C:\Users\phili\AppData\Local\ms-playwright\chromium-1200\chrome-win64\chrome.exe
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe workflow.py test            (預期：186 run，0 fail，0 error，1 skipped，exit 3)
C:/Users/phili/.ai-dev-workflow/venv/Scripts/python.exe evidence/reverification/reverify_A01_A09.py   (預期：ALL_EXPECTATIONS_MET)
```

- 任何 bootstrap／init 探測請用 `--home <temp>` 或 temp repo；請勿對真實 home 跑 `bootstrap --apply`（本階段未批准部署）。
- 修改前後對照：解壓 `ai-setup2-v3.0.0-backup-before-fix.zip` 同現行 tree 做 diff；程式 diff 集中喺第 2 節列出嘅檔案。
- 所有 fixture approval／availability 都係合成資料，唔係 Philip 真實授權或平台可用性證據。
