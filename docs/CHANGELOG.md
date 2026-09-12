# CHANGELOG

## 3.2.3（2026-09-12）— OneDrive 鎖住 managed.json：replace 重試 ＋ journal 寫唔到就還原；大 repo fetch 唔再撞 60 秒；hyperframes 三條記錄補 curator 條件

來源：ignite session phase 2 promote 連續三次 `[WinError 5] Access is denied: .managed.json-<rand> -> managed.json`（OneDrive 抓住啱寫嘅檔），留低已 project 但未入 journal 嘅檔，下次 promote 話「unmanaged file exists」；加上今朝 kit `fetch` 447 MB 上游撞 `run()` 60 秒上限。Philip「批」。

| 問題 | 改動 |
|---|---|
| **`os.replace` 間歇 `WinError 5`** | `core.write_bytes`：`PermissionError` 重試 10 × 100 ms，再唔得就 GateError 寫明路徑同「sync client 可能鎖住，暫停 sync 再試」，temp 檔一定清走 |
| **Journal 寫唔到 → 磁碟同 journal 唔一致** | `install.Managed.put`：journal 寫入失敗即還原今次寫嘅檔（新檔 unlink，更新檔還原舊 bytes），in-memory data 同磁碟 journal 維持原狀，訊息寫明「undone」。**保留逐檔 journal**（3.1.1 R13-03 crash-consistency），冇改做成批 |
| **大 repo fetch／checkout 60 秒 timeout** | `core.git()` 加 `timeout` 參數；`catalogue.FETCH_TIMEOUT=3600` 用於 `fetch --depth 1` 同 `checkout --detach` |
| **`TimeoutExpired` 冇包裝** | `core.run()` 包成 GateError（命令、秒數、cwd），CLI 印 BLOCKED 唔印 raw traceback |
| **Registry** | `hyperframes-core`／`hyperframes-cli`／`talking-head-recut` notes ＋ identity_evidence 加 2026-09-12 對 staged copy 嘅 curator 條件（`small.en`、`-latin` 字型覆蓋未證實、GSAP Standard License ＋ 字型冇 licence 文字、`HYPERFRAMES_SKIP_SKILLS=1`、`play`＝上傳、`add`／`publish` 逐次批）；SKILL-MATRIX 同步。`source_status` 照舊由 catalog-state 講 |

Tests：新 `tests/test_fix_managed_journal.py`（8 case，先紅：`evidence/history/red-3.2.3-managed-journal.txt`，3 fail ＋ 5 error）。Promote 個 end-to-end case 用 mock 令第二次 journal 寫入 `PermissionError`，斷言磁碟上每個 projected 檔都有 journal、再 promote 唔使人手清理。Engine 改動 → 一次全套 suite。

## 3.2.2（2026-09-12）— 相對 interpreter 路徑喺 Windows 死於 `WinError 2`；drift 訊息教你點補救

來源：ignite session phase 1 acceptance 第二批發現（2026-09-12）；Philip「繼續」即刻做。

| 問題 | 改動 |
|---|---|
| **`acceptance --execute` 只報 `[WinError 2] The system cannot find the file specified`**：bundle 綁咗 `argv[0] = .venv/Scripts/python.exe`（3.2.0 `video-render-profile` notes 都係咁寫）；ignite 四路重現（父 cwd repo／其他 × 斜線／反斜線，只有 repo-cwd＋反斜線跑得）證明 Windows CreateProcess 將相對 executable 對住**父 process** cwd 解析，唔理 `subprocess` 嘅 `cwd=`，而且唔接受相對路徑入面嘅正斜線 | 新 `core.resolve_argv0()`：`argv[0]` 有路徑分隔符而且係相對，就對住命令 cwd resolve，唔存在即 `GateError` 印出 `argv[0]`、cwd 同 resolve 結果；bare name（`git`、`python`）照用 PATH。`core.run()` 同 `workers.process()` 都用；`FileNotFoundError` 一律變成有名有姓嘅 GateError。`video-render-profile` notes（registry ＋ SKILL-MATRIX）、release-gate `references/video-acceptance.md`、`docs/ACCEPTANCE.md` 改為要求絕對 interpreter 路徑，kit 嘅 resolve 只係後備 |
| **Merge worker branch 後 acceptance 話 `approved HEAD has drifted`**，冇講點做 | `gates.authorize` 訊息印出 HEAD 同 approved base_sha，並講明「re-bind base_sha 同每個 worker fork_point_sha 去 HEAD → validate → re-approve」 |

Tests：新 `tests/test_fix_relative_argv.py`（7 case，先紅：`evidence/history/red-3.2.2-relative-argv.txt`，2 fail ＋ 5 error；`test_fix_video_registry` 一句斷言跟 notes 改字）。Engine 改動 → red/green ＋ 一次全套 suite。Deploy 會再撞 `catalog/release-gate` custom-catalog-drift（reference 改咗字），照 3.1.14 方法。

## 3.2.1（2026-09-12）— 首次真實派工（ignite-marketing，Windows ＋ OneDrive）嘅三個修正

來源：ignite session 用 3.2.0 promote／dispatch `ignite-p1-impl` 時報返嚟嘅三個問題；Philip 2026-09-12 批「三個都入、唔自動 scrub、即刻做」。

| 問題 | 改動 |
|---|---|
| **Promote 撤舊 projection 唔 atomic**：`install.promote` 用裸 `shutil.rmtree` 刪 `.claude/skills/<id>`／`.agents/skills/<id>`，遇到 read-only 檔（copytree 保留 mode bits，Windows R 屬性）`WinError 5` 中途停，留低半刪 tree，下次 preflight hash 過唔到 | 改用本來已有嘅 `rmtree_force`（`onerror` 清 R 再刪）；刪完逐個路徑核對，仲喺度就 `GateError` 列出路徑，並且喺 managed state 重寫之前拒絕，舊 promotion record 繼續描述磁碟實況 |
| **Billing gate 誤觸 `ANTHROPIC_BASE_URL`**：Claude Code desktop 會注入落自己個 session shell；舊訊息只話「API/provider environment detected」 | `workers.dispatch` 訊息列出觸發嘅變數名（永遠唔印值），指明 desktop harness 情況同 `env -u ANTHROPIC_BASE_URL` 做法；**唔自動 scrub**（Philip 決定：gate 要人眼確認）。`03-PROJECT.md` 加說明 |
| **Timeout 上限檢查太遲**：3600 上限喺 `process()` 先驗，`prepare()` 已經開咗 worktree ＋ branch | 新 `workers.check_timeout()`／`TIMEOUT_CAP`，`dispatch` 同 `acceptance --execute` 入口先驗，任何 lock、worktree、branch、log 目錄建立之前拒絕；`process()` 保留做最後防線；CLI `--timeout` help 寫明上限 |
| **OneDrive 無聲刪檔**（`.agents/skills` 少咗 `openai.yaml`、`0-LICENSE`）：kit 阻止唔到 | `install.sync_folder_warning()`：`doctor`（home）同 `init`（repo）路徑含 OneDrive 就回報 `onedrive_warning`；純提醒 |

Tests：新 `tests/test_fix_first_dispatch.py`（6 case，先紅：`evidence/history/red-3.2.1-first-dispatch.txt`，4 fail ＋ 2 error；read-only case 真係喺 `install.py:476` 重現 `WinError 5`）。Engine 改動 → red/green ＋ 一次全套 suite。

## 3.2.0（2026-09-12）— Ignite Marketing 影片條目：registry 13 條、project-resident skill、notice 跟住走、hosted-generation gate、release-gate 影片驗收

來源：Philip 2026-09-11 對 ignite-marketing 設計階段嘅決定（該 repo `docs/ai/DESIGN.md` §6、`docs/ai/SKILL-CURATION-2026-09-11.md`）；2026-09-12 approach conversation 揀咗做法 A、版本 3.2.0、要 gate、唔開 review round。

| 層 | 改動 |
|---|---|
| **Registry**（`config/registry.json` 94→107；`docs/SKILL-MATRIX.csv`／`RECONCILIATION.csv` 同步） | `reels-cut`（project-custom，新 `source_status: PROJECT_SOURCE`，住喺 ignite repo `reels-cut/`）；`cut-silences`／`cut-mistakes`／`short-form-edit`（project-catalog，student-kit `b1afdb1d`，`path_hint` `.agents/skills/<id>`，新欄 `notice_files` 指 `licenses/PIPELINE-USE-PERMISSION.txt` ＋ `THIRD_PARTY_NOTICES.md`；notes 記 CJK wrapper、SKILL.md 54–58 行不具約束力）；`hyperframes-core`／`hyperframes-cli`／`talking-head-recut`（project-catalog，官方 `ea7e1dbd`，CLI 0.8.34，`HYPERFRAMES_NO_TELEMETRY=1`；cli 依賴 core、recut 依賴 cli）；`embedded-captions`／`media-use`／`hyperframes-video-beats`／`edit-video` 四條 reference-only（`tier: excluded`、`selected: false`，provenance 留低）；`video-render-profile`（project-tool-profile，notes 寫死 `-m reelscut all …` 同 `-m pytest -v` argv）；`higgsfield`（platform-capability，新欄 `hosted_generation: true`，硬依賴 `asset-rights-register`） |
| **Engine：project-resident skill**（`core.project_resident()`、`install.promote`、`workers.projection_preflight`／`method_inputs`／`dispatch`、`catalogue.stage_from_checkout`） | `PROJECT_SOURCE` 記錄唔 fetch、唔 stage、唔 project：promote 落 `not_materialised` 並寫明「lives at `<path_hint>/SKILL.md` in the repository at the bundle base_sha」；`method_inputs` 出 `<worktree>/<path_hint>/SKILL.md`（`source: project-resident`），`installed` 由 `git cat-file -e <base_sha>:<path>` 讀，唔睇 HEAD；`dispatch --execute` 喺 base_sha 冇該檔就拒絕；stage 明文拒絕 |
| **Engine：notice_files**（`catalogue.inspect_source`） | registry 可列 LICENSE walk 睇唔到嘅 notice 檔，staging 時一併 copy 入 `_UPSTREAM_LICENSES/`；缺檔拒絕 stage；喺 licence 文字判定之後先加入，notice 冒充唔到 licence；row 記 `notice_files` |
| **Engine：hosted-generation gate**（`gates.validate` execute 分支） | active phase 揀咗 `hosted_generation: true` 記錄而 `data_policy.classification` 係 `client-confidential`，要 `data_policy.hosted_generation_consent.<id>` 有 Philip 嘅陳述，否則拒絕；internal／public 唔受影響；draft validate 照過，執行先擋 |
| **release-gate** | 新 `skills/release-gate/references/video-acceptance.md`（五項：per-cut frames＋safe-zone mask contact sheet 要真正睇過、subtitle text check、ffprobe／ebur128 spec、hook-gate 記錄、Philip verdict 連 mp4 sha256；點樣綁入 bundle；方法證明唔到嘅嘢）；SKILL.md 加一句指向。deploy 時會撞 `custom-catalog-drift`，按 3.1.14 方法處理 |
| **Docs** | `docs/ACCEPTANCE.md` 加 video 段；`docs/CHANGELOG.md`；`evidence/RELEASE-STATUS.md`、`TEST-RESULTS.json` |
| **Tests** | 新 `tests/test_fix_video_registry.py`（11 case，先紅：`evidence/history/red-3.2.0-video-registry.txt`，2 fail ＋ 9 error）；`test_additional` registry 數目 94→107 |

**未驗證、照實記：**六條上游記錄維持 `NOT_FETCHED`（冇網絡批准），`license_verified` false；frontmatter 名同路徑係由 ignite session scratchpad 內兩個 clone（HEAD 同 pin 一致）讀出，唔係 kit `fetch` 結果。`-m reelscut` 解析與否取決於 worker Task 1 嘅 pyproject。Higgsfield CLI 1.1.20 已登入係 ignite session 2026-09-11 嘅 operator observation。Hyperframes 0.8.34 Windows render 未試。

## 3.1.16（2026-09-11）— Effort 下限嘅唯一例外：Philip 自己喺 picker 揀；Luna 列 high

來源：Philip 2026-09-11 對 3.1.15 嘅補充——「除咗我自己主動喺 picker 度揀 medium 以下先會 override，否則任何情況下都會推到去 high」；「Luna 一定有 high」。

- 契約：加明文例外——唯一 override 係 Philip 本人為自己 session 喺平台 picker 揀低 effort；bundle／adapter／dispatch／fallback 永遠唔會低過 high。Kit 本身唔會觀察到 picker，所以呢句係規則陳述，唔係 gate 改動。
- `account-plan.json`：`gpt-5.6-luna` efforts 加 `high`，並記 `effort_note` 係 Philip 陳述；仍然冇 `codex:gpt-5.6-luna` binding，probe 前照樣派唔出。`effort_policy.override` 同樣記低。
- `tests/test_fix_effort_floor.py`：fallback 個「冇 high 嘅 model」例子改用 mock 住嘅 plan（Luna 而家有 high）；加一句守住契約例外 token。

純 config ＋ template ＋ docs ＋ test；冇 engine。按 cadence：只跑受影響模組。

## 3.1.15（2026-09-11）— Effort 下限 high：任何 fixed-model route，派出去定自己做都一樣；Cursor Auto 唔郁

來源：Philip 2026-09-11「如果dispatch出去或者自己做嘅model最少都要effort要有high，如果只係medium的話要修改，任何model都好，最低都要行high，更複雜嘅可以上extra/max/ultra都可以；auto就唔洗理」。

| 層 | 改動 |
|---|---|
| **Engine gate**（`engine/gates.py`） | 新 `EFFORT_ORDER`／`EFFORT_FLOOR=high`／`effort_floor_error(mid,effort)`。`validate` 對每個 agent 執行（auto-selector 豁免）；`fallback` 拒絕任何冇 ≥high effort 嘅替代 model；`install.role_efforts`（adapter preflight）對 `roles.json` 同一把尺。訊息寫明「below the effort floor (high) Philip set on 2026-09-11」 |
| **Config** | `roles.json`：Claude 8 個 role medium→high；Codex 6 個 medium→high（reviewer／architecture-advisor 本來已 high）；Cursor 全部 `default` 不變。`account-plan.json`：`claude_primary`／`architecture` opus medium→high、`openai_frontier` astra medium→high、`claude_preferred` fable medium→high；新增 `effort_policy` 機讀欄 |
| **契約** | 「Choose effort separately by task, not automatically maximal」→ 加下限 high、medium 以下拒絕、xhigh／max 按難度、Cursor Auto 豁免 |
| **Docs** | `ACCOUNT-ROUTING.md` Terra／Fable／Opus／Sonnet 行改 high；Luna 注明 account-plan 只列 low／medium，未證明有 high 之前不可路由 |
| **Tests** | 新 `tests/test_fix_effort_floor.py`（5 case，先紅：`evidence/history/red-3.1.15-effort-floor.txt`）；既有 fixture 嘅 agent effort 同 probe 記錄 medium→high；`test_role_efforts_policy_and_validation`、`test_fix_cursor_routing` 期望更新 |

**兩個實際後果，唔係 kit 問題但要知：**

1. `availability.json` 而家只觀察過 `claude:claude-sonnet-5`／`claude:claude-opus-5`／`codex:gpt-5.6-terra` 嘅 **medium**。下限升到 high 之後，呢三條 route 派工會被 gate 以「effort not observed on this surface」擋住，**直到用 high 重新 probe**（本來 09-15～17 都要重 probe）。`codex:gpt-6-astra` 已觀察 high，唔受影響。`cursor:cursor-auto` 豁免。
2. `gpt-5.6-luna` 在 account-plan 只列 `low`／`medium`，所以喺下限之下變成不可路由；除非有平台證據話 Luna 有 high 先改 account-plan。

Cursor User Rule 冇改（Auto 豁免），**唔使重貼**。

## 3.1.14（2026-09-11）— 起手位改為「傾做法」，唔再由大腦判斷大細

來源：Philip 2026-09-11「唔好係分大嘢同細野，係要傾出嚟，based on 每一個project你嘅建議同我嘅考量最終決定用咩方案」；補充「中型任務都可以傾」。

**新起手位**：每個 project 開頭、每個新 phase bundle、以及同一 phase 入面任何有多過一種合理做法嘅任務，大腦先覆述目標，列出可行做法（mode、writer、reviewer、skills、訂閱成本同輪數、會留低咩未驗證）＋一個推薦同理由，問 Philip 嘅考量，一齊決定；bundle 就係將呢個決定寫死。已傾定嘅做法入面，例行步驟照舊唔逐項問。

| 檔案 | 改動 |
|---|---|
| `templates/GLOBAL-AGENTS.md` `## Scope and precedence` | 刪「Propose one concrete phase bundle only when the work is substantial or ambiguous」，換成 approach-conversation 規則；「Do not ask permission for each read, test or skill」保留 |
| `skills/capability-router/SKILL.md` | 「Select 一個 mode」→「列出各 mode 嘅含意 ＋ 一個推薦；mode 由 user 喺開頭傾定，never chosen silently by task size」 |
| `skills/project-kickoff/SKILL.md` | 「問目標，然後 propose discovery」→ 中間加 approach conversation |
| `templates/PROJECT-AGENTS.md` | bundle 嘅 mode 同角色嚟自開頭傾定，唔係大腦嘅大細判斷 |
| `templates/CURSOR-USER-RULE.txt` 第 2 行 | 「大型網站行cross…小任務可single-primary」→ 傾定做法寫入 bundle；**Philip 要再貼一次** |
| `tests/test_fix_contract_sync.py` | 第 7 case：五份檔各守 token，並斷言舊字眼「substantial or ambiguous」「小任務可single-primary」已消失 |

**純 templates ＋ 兩個 control skill ＋ test ＋ 文件，冇 engine**。按 Philip 2026-09-11 定嘅 release cadence：只跑受影響模組（`evidence/focused-run-3.1.14.txt`），全套 suite 證據維持 3.1.13。

## 3.1.13（2026-09-11）— Codex 對 3.1.12 覆核嘅兩個非阻塞尾項

來源：`CODEX-VERDICT-3.1.12.md`（gpt-6-astra high，read-only；session `01a08ea2-d563-7162-a0e6-1eafc66159e4`，釘住 commit `c5c3172`）。無 blocker；CONCERN 2／3／6 RESOLVED；EOL 處理（`.gitattributes` `* -text` ＋ renormalize）親驗一致；governance commit 內容同 manifest 一致，有界掃描無 secrets／bytecode。兩個尾項：

- `tests/test_fix_r14.py` 第二個 case 捕捉咗 `GateError` 但冇用——而家 `tree(self.home)==before` 斷言訊息帶 `str(cm.exception)`。冇加 `attempts` 斷言：原作者冇寫，我唔想為診斷而引入一個未經證實嘅期望。
- Evidence 3.1.11 段「It is not a 3.1.11 effect」太肯定——改為「唔能歸因於 3.1.11 改過嘅檔……但檔案不變唔證明成因，成因仍未辨認」。`TEST-RESULTS.json` 對應欄位同樣收窄。

另記低 Codex 提供嘅 Cursor native 核實方法（下次派工用）：先喺 Cursor Customize → Rules 逐字核對第 4 行，再開新 Auto Agent chat 做指定頁面 QA，保存真實 tool trace 同 viewport 截圖，核對 nav click、sticky 實際位置、capture 有否完成；「設定存在」同「該次行為合規」分開記錄，唔靠模型話「已遵守」。

純 test ＋ evidence ＋ 文件改動；engine／config／templates／skills／examples 同 3.1.12 逐 byte 相同。

## 3.1.12（2026-09-11）— 回應 Codex 對 3.1.11 嘅覆核（無 blocker，四個 CONCERN）

來源：`CODEX-VERDICT-3.1.11.md`（gpt-6-astra high，read-only；session `01a08e86-7ba5-7c62-bbcd-31e479082413`）。CONCERN 2 核心行為 RESOLVED（Codex 親自核實 gate 喺 `which`／lock／`prepare()` 之前）；四個 CONCERN 全部接受：

| CONCERN | 處置 |
|---|---|
| 「任何寫入之前」證據唔夠；gate 訊息冇平台／路徑 | gate 測試加 `prepare` 被 mock 成 `self.fail`，並斷言 `worker-runs/` 同 `DISPATCH.lock` 不存在；訊息改為「…for the codex worker…: <完整缺檔路徑>」，測試斷言路徑同平台字眼 |
| Hermeticity：`DispatchExecute` 依賴開發者 home | `run_dispatch` 改傳 `home=self.home`，新 helper `seed_global_skills` 為每個 active global selection 喺 scratch home 放 placeholder `SKILL.md`。唔使 full bootstrap |
| attempt-1 根因未知；「未入 copytree」講得太死；test 唔印底層 exception | evidence 措辭更正（`attempts.append` 喺寫半個檔之後，兩種情況都符合 `attempts=0`）；`R1402` 兩處 `assertRaisesRegex … as cm`，`len(attempts)` 斷言訊息帶 `str(cm.exception)`，下次再爆就有得睇 |
| User Rule 三個 capture 情況寫成必然 | 改成「並確認冇用scripted scroll代替nav click、截圖冇將sticky元素合成到真人睇唔到嘅位置、capture冇被無限動畫卡住」；PROJECT-AGENTS 已係 checking-that 形式，不變 |

另加 root `.gitignore`（`__pycache__/`、`*.pyc`），令 Philip 若批准 governance commit 時唔會掃入 bytecode cache。**engine 只改咗一句 refusal 訊息文字，冇行為改動，所以本版冇「先紅」步驟可展示**；受影響模組先重跑，再跑全套。

**User Rule 文字第三次改，Philip 要貼嘅係本版。**

## 3.1.11（2026-09-11）— 回應 Codex 對 3.1.9＋3.1.10 嘅合併覆核（無 blocker，三個 CONCERN）

來源：`CODEX-VERDICT-3.1.9-3.1.10.md`（gpt-6-astra high，read-only；session `01a08e4a-93d0-7bd0-8fd9-310be6b4fd0c`）。B2 RESOLVED——Codex 親自重砌反例，prompt 有兩個平台各自嘅絕對 `SKILL.md` 路徑；`worker_prompt` 抽出經 AST ＋ bytes 比對零改動；部署 bytes 全部自驗通過。三個 CONCERN 全部接受：

| CONCERN | 處置 |
|---|---|
| `installed` 只報告，執行時冇 gate；缺檔就履行唔到「open each」 | **engine（additive，第二個 3.1.6 後改動）**：`dispatch(execute=True)` 喺 `shutil.which`／lock／`prepare()` 之前 `require` 所有 active global skill 已安裝，缺就拒絕，**未建 worktree**；preview 照舊只報告。`method_inputs` 嘅 `home` 加 `.resolve()`（Codex 小建議：相對 home 唔會漏相對路徑入 prompt）。新 case 先紅後綠：缺檔 execute 拋 `GateError`、`assert_no_worker`；補檔後 preview `installed: True`；相對 home 出絕對路徑 |
| User Rule 第 4 行漏「active phase」同三個 capture 檢查；PROJECT-AGENTS 亦漏 capture 檢查 | 兩處補齊，同 global 契約等義：User Rule 加「今輪active phase」、「封面文件唔算」、三個 capture 檢查（廣東話）；PROJECT-AGENTS 加三個 checking-that 子句。test token 各加 `sticky`，User Rule 加 `active phase` |
| 文件：「第六 case」應為第五；保留嘅舊版段落仍指向現版 `all-test-run.txt` | 更正；3.1.8／3.1.9／3.1.10 段改指 `evidence/history/`，3.1.7 段明寫未保存 |

`engine/`、`config/`、`skills/`、`examples/` 除 `engine/workers.py` 外同 3.1.10 逐 byte 相同。既有 `DispatchExecute` 測試用 `Path.home()`（開發機已 bootstrap，21 個 global skill 齊）所以唔受新 gate 影響；新 gate 測試自己用 scratch home，hermetic。

**User Rule 文字再改，Philip 要貼嘅係本版嘅 4 行**（3.1.10 嗰版未貼就唔使貼兩次）。

## 3.1.10（2026-09-11）— 兩條規則同步到 Cursor 讀得到嘅地方（Philip 決定 B1）

來源：Philip 2026-09-11「兩樣都要」——3.1.9 派 Codex 覆核，同時將兩條規則推入 Cursor 嗰邊。Codex 3.1.7／3.1.8 兩輪覆核都指出 Cursor 唔讀 home 契約（`02-NATIVE-VERIFY.md` 亦明寫），所以 3.1.7 起嘅兩條規則之前只約束 Claude 同 Codex。

**純 templates ＋ 文件 ＋ 測試改動，冇 engine 改動，冇 config 改動。** `engine/`、`config/`、`skills/`、`examples/` 同 3.1.9 逐 byte 相同。

| 檔案 | 改動 | 邊個讀 |
|---|---|---|
| `templates/PROJECT-AGENTS.md` | 第 2 段之後加一段，講明「因為 Cursor 只讀呢個檔同 User Rules 所以重複」，兩條規則原意不變，加一句「writer 自己 QA 同樣適用」 | 每個 `init` 出嚟嘅 repo `AGENTS.md`——三個平台都讀 |
| `templates/CURSOR-USER-RULE.txt` | 加第 4 行（廣東話，兩條規則） | Cursor 每個 session；**要 Philip 重新貼入 Cursor Settings → Rules → User Rules** |
| `02-NATIVE-VERIFY.md` | User Rule 要重新貼嘅 bullet 補 3.1.10 | 文件 |
| `tests/test_fix_contract_sync.py` | 第 5 個 case：兩份 Cursor-facing template 各自守 6 個 token（User Rule 用中文 token）（3.1.10 原文誤寫「第 6 個」，Codex 指出，3.1.11 更正） | — |

**已存在嘅 project 唔會自動更新**：`init_project` 只喺新 repo 寫 `AGENTS.md`（契約寫明 New repository setup is once）。`u03-pilot-20260910` 同 U04 worktree 嘅 `AGENTS.md` 仍係舊版；要用嘅話由該 project 嘅 brain 做 semantic merge，唔係 kit 自動覆寫。

Codex 對 3.1.9（engine 改動）嘅獨立覆核連同本版一齊派，見 `~/.ai-dev-workflow/live-evidence/codex-review-3.1.7-2026-09-11/`。

## 3.1.9（2026-09-11）— 回應 Codex 對 3.1.8 嘅有界再覆核：補 runner prompt 嘅 global skill 路徑

來源：Codex 再覆核（同一 folder，`CODEX-REREVIEW-VERDICT-3.1.8.md`）判 B3／NB4／NB5／NB6／兩個 NOTE 全部 RESOLVED，B1 PARTIALLY（留 Philip 決定），**B2 仍係 blocker**：3.1.8 改契約措辭之後，project-tier skill 嘅相對路徑＋`operation` 已合規，但 `workers.py` 只投射 project tier，**bundle 揀咗 global method／control skill 嗰陣，runner prompt 只有 id ＋ operation，完全冇路徑**。Codex 用 in-memory 反例（active skill `verification-before-completion` → `projection_preflight()` 回 `[]` → prompt 無路徑）證實。Claude 讀 code 同意。

**本版係 3.1.6 之後第一個 engine 改動，純 additive**：

- `engine/workers.py` 新增 `method_inputs(bundle,a,home=None)`——每個 active 而 tier 屬 `global-method`／`global-control` 嘅 selection，輸出 `{id, operation, path, installed}`，`path` 係 worker 平台真正讀嘅 discovery root（Claude `~/.claude/skills`、Codex `~/.agents/skills`）下面嘅 `SKILL.md` 絕對路徑；`installed` 只係報告，**唔係新嘅拒絕條件**（缺 global skill 由 parent 睇到，唔會靜靜消失，亦唔會令 dispatch 多一個 gate）。
- 新增 `worker_prompt(bundle,a,projected,methods)`——將原本 inline 嘅 prompt 字串抽出，加 `method_inputs` key 同一句指示；**`projected_inputs` 嘅 worktree 相對路徑刻意不變**，因為 `inspect()`／`projection_check()` 就係用嗰啲路徑做 audit。
- `dispatch()` 加 `home=None`（default `Path.home()`，同本檔既有 `CODEX_HOME` 檢查一致），preview 同 report 都多咗 `method_inputs`；`workflow.py` 傳入已 resolve 嘅 `home`。舊 call site 全部唔使改。
- 新增 `tests/test_fix_dispatch_method_paths.py`（4 case，先紅後綠）：preview 列出 global skill 路徑；路徑跟 worker 平台；project selection 唔會被列入；prompt 有絕對路徑而 projected 路徑仍然相對。

順手修 Codex 兩個非阻塞：`cross-platform-handoff` 明寫 triad 條件同「absolute when pasted into a chat」；`test_fix_contract_sync.py` 檔頭殘留嘅「三平台一齊受約束」改正。

**Evidence 漏洞（Codex 指出）**：`evidence/all-test-run.txt` 每版覆寫，3.1.7 嗰份（288／286 ok／1 error）已經冇咗，只剩當時抄落嘅數字同 Codex 2026-09-11 覆寫前親自讀過嘅記錄。由本版起：跑新 suite 之前先將上一版 log 搬入 `evidence/history/all-test-run-<version>.txt`（3.1.8 已保存），`TEST-RESULTS.json` 舊記錄嘅 log 指向相應改正，3.1.7 如實寫「未保存」。

B1（要唔要將兩條規則推入 `PROJECT-AGENTS.md`／`CURSOR-USER-RULE.txt`）維持唔動，等 Philip 決定。

## 3.1.8（2026-09-11）— 回應 Codex 對 3.1.7 嘅獨立覆核

來源：Codex（gpt-6-astra high，read-only sandbox；rollout 證據見 `~/.ai-dev-workflow/live-evidence/codex-review-3.1.7-2026-09-11/`）判 3.1.7「仲有 blocker」：3 BLOCKER、3 NON-BLOCKING。Claude 逐條對實物核實後，全部接受修正，但其中兩條嘅**修法**同 Codex 建議嘅方向唔同，理由寫喺下面。

**純 templates ＋ 一個 control skill ＋ 測試 ＋ 文件 ＋ evidence 改動，冇 engine 改動，冇 config 改動。** `engine/`、`config/`、`examples/`、其餘 skills 同 3.1.7 逐 byte 相同。

| Codex finding | 處置 | 改動 |
|---|---|---|
| B1 Cursor 冇可靠入口讀到兩條新規則；RELEASE-STATUS 話三平台一齊受約束 | **接受措辭錯誤，唔推規則入 Cursor**。規則 1 綁派工方（brain），Cursor 係接收方；規則 2 綁做視覺聲稱嘅 reviewer。推入 `PROJECT-AGENTS.md`／User Rule 係擴範圍（每個 project init 都變、Philip 要重貼），留待 Philip 決定 | `RELEASE-STATUS.md` 3.1.7 段更正為「Claude 同 Codex 受約束；Cursor 只經 User Rule／repo AGENTS.md 讀規則，本版冇加」 |
| B2 kit runner 派工 prompt 冇逐個 skill 寫絕對路徑，違反新規則 | **接受，但改契約唔改 engine**。`engine/workers.py` 嘅 prompt 已有 id、`active_selections[].operation`（角色）同 worktree 內相對路徑，worker cwd 就係 worktree，開得到。「absolute」呢個字太硬，Codex finding 5 亦建議改成「接收方環境內可開嘅路徑」 | `## Behaviour` 句改為「a path the receiver can open from its own working directory (absolute when pasted into a chat)」，加「of the active phase」、「on every new dispatch, handoff or remediation task」 |
| B3 flake 判「環境性」冇證據；3 次單獨重跑冇 log；「唔會 half-apply」講得太闊 | **全部接受** | 新增 `evidence/focused-rerun-test_doctor_malformed.txt`（3 次、有 UTC 時間戳、3/3 OK）；`TEST-RESULTS.json`／`RELEASE-STATUS.md` 改標「推斷：`WinError 5` on `os.replace`，鎖檔程序未辨認」；「唔會 half-apply」收窄為「今次實例 rollback 路徑完成並驗證」 |
| NB4 `cross-platform-handoff` 寫死「Codex reviews fixed SHA」，同雙向流程唔一致（3.1.7 之前已存在） | **接受，順手將規則 1 落到 handoff 真正寫嘅地方** | skill 改為「the reviewer named by the bundle」，加一句每次 handoff／remediation 指示要用可開路徑＋角色點名 skill |
| NB5 三處定義宜收窄（absolute path、each approved skill、every round；視覺規則嘅 dirty tree 同 capture 描述） | **接受** | 見 B2 改動；`## Verification` 句加「or the exact served working-tree state」，三個 capture 陷阱由陳述句改為「check that … has not …」 |
| NB6 測試名講得比覆蓋闊；「deployed bytes」應為「planned bytes」 | **接受** | token 由 6 個名詞改為 10 個含限定語（`actually reads`、`active phase`、`working directory`、`role it plays`、`real user action`…）；docstring 改「PLANNED bytes … writes nothing; does not test apply」；新增第 4 個 case 守住 handoff skill |
| NOTE `TEST-RESULTS.json` 「byte-identical」只適用於修 fixture 之前；「setUp 拋錯」對 triad case 唔準確（validate 喺 test body） | **接受** | 兩處措辭更正，寫明時序 |
| NOTE evidence 含本機 username／路徑／session id；無 credentials 命中 | **記錄，不處理**。本 repo 私人；如日後公開先處理 | — |

Codex 同意嘅兩點照舊：`capability-router` 唔加重複句；r13 fixture 修正合理（Codex 用 AST 比較兩個 promotion test body 完全相同，availability helper 逐 byte 相同，親自調用 `codex_route_error` 確認舊 Terra fixture 被拒、新 Astra fixture 同 ordinary Terra worker 被接受）。

Codex NOT_RUN 嘅嘢維持 NOT_RUN：`workflow.py acceptance --execute`（源樹冇 promoted bundle，而且要寫檔）、native／模型行為／E2E、Claude 嘅 red→green 歷史。

## 3.1.7（2026-09-10）— 兩條 U03 實戰規則寫入共用契約

來源：Philip 2026-09-10 決定。U03 pilot 之後，有兩條做法一直只存在於 Claude 一邊嘅私人 memory（`~/.claude/projects/…/memory/`）。Codex 有自己一套 memory，兩邊唔互通，實測 Codex 讀嘅檔案冇一個指向 Claude 嗰個目錄。要兩邊都跟，唯一位置係共用契約。

**純 templates ＋ 文件 ＋ 新測試改動，冇 engine 改動，冇 config 改動。** `config/`、`engine/`、`skills/`、`registry`、`catalogue`、`examples` 同 3.1.6 逐 byte 相同。

| 加入 | 段落 | 解決嘅實際失誤 |
|---|---|---|
| 派工／交接必須喺對方真正讀到嗰段指示入面，用**絕對路徑**同角色點名每個已批准 skill，**每一輪**都要，包括 remediation 輪 | `## Behaviour` | U03 三份 handoff 只喺開頭表格列咗 `frontend-design`／`accessibility`，正文一個字都冇提。Round 1 Cursor 自己撞到，round 2／3 冇再讀，等於冇 skill lens |
| 視覺／版面／a11y 聲稱要有**真實 rendered view**（pinned SHA），而且要重演真人動作 | `## Verification` | U03 頭兩輪冇人親眼睇過個頁面。之後用截圖又出過兩次假報告：scripted scroll 唔等於 nav click；full-page capture 會將 sticky header 合成落一個冇人見過嘅位置；無限動畫會令 capture 卡住而唔係報錯 |

`capability-router` 嗰條**冇加**——共用契約 `## Scope and precedence` 第三段一早寫住「Before proposing skills, READ CATALOG-INDEX.md … Do not automatically activate every named skill」，Codex 已經受約束，重複寫只會溝淡。

契約由 5,223 bytes 變 5,869 bytes。一份原稿三個落點：`install.planned_writes` 由同一段 `global_text` 寫入 `<state>/global/AGENTS.md` 同 `~/.codex/AGENTS.md`，而 `~/.claude/CLAUDE.md` import 前者。新增 `tests/test_fix_contract_sync.py`（3 個 protected-token 案例，先紅後綠），其中一個直接比較 `planned_writes` 出嚟嘅兩份 bytes，確保規則真係到得咗 Codex 嗰邊，而唔係淨係 Claude 有。

### 順手修好 3.1.6 帶落嚟嘅三個壞測試（唔係本版改動引起）

跑全套嗰陣 `tests/test_fix_r13.py` 有 3 個 error，全部係 `Codex route refused: high-level work requires GPT-6 Astra`。**已核實同本版無關**：`tests/test_fix_r13.py`、`engine/core.py`、`engine/gates.py` 三個檔喺源樹同已部署嘅 3.1.6 kit 之間逐 byte 相同（sha256 前 16 位 `cb06ff0cd58f2686`／`d7fd0fb244f33efc`／`b315d1cfc5e21db5`），即係 3.1.6 出街時已經係咁。成因：3.1.6 新增 `codex_route_error` 拒絕 Terra 做 high-level role，但兩個舊 fixture 仲用緊 `control-tower` 加 `gpt-5.6-terra`，於是 `setUp` 未行到被測邏輯就已經拋錯。Codex 自己寫明「沒有重跑雙 Python 全套」，所以冇被發現。

**引擎係啱嘅，過時嘅係 fixture**，所以只改 fixture，唔郁 policy：

- 兩個 `control-tower` agent 由 `gpt-5.6-terra` 改 `gpt-6-astra`。第 80 行嗰個 Terra 保留，因為嗰個係 ordinary bounded worker，policy 容許。
- `R1302ActivePromotion.setUp` 嘅 `availability(...)` 本來只用 bundle `a` 嘅 agents 砌，舊 fixture 啱啱好靠 Terra 同時出現喺 `a` 度先至撞啱。改做用 `a['agents']+b['agents']`，因為呢個 record 係兩個 bundle 共用嘅，promotion switch 要搵到 incoming model。

`tests.test_fix_r13` 12/12 通過。

冇跑雙 interpreter 全套：本版冇 engine 改動，同 3.1.4／3.1.5 一樣，py3.11 log、模組 log 同 A01–A09 反例維持 3.1.3 證據。`verify-package` 照樣 UTF-8 同 `-X utf8=0` 兩次都跑。

## 3.1.6（2026-09-10）— Codex 接手的最小 policy／入口同步

Philip 今輪授權 Astra 高階主控、Codex 不用 Sol、共享一份 matrix、本機 setup／apply。Codex 先獨立覆核 3.1.5，再建立此版本；本節修改是 Codex 實作及自測，另由 Claude Opus 作聚焦覆核。

- 高階 role／work_class=high 只接受 Astra；普通角色可用 Terra／Luna。adapter、bundle、fallback 同用 codex_policy，未知 fallback role 拒絕。不聲稱腳本能分類自然語言。
- Codex discovery／pw profile 預設 Astra high；新增 CODEX-NATIVE-OVERRIDES 原稿，只 semantic merge 兩個 agents 預設。普通 named role 保留 Terra medium。
- Claude 保留 Fable 偏好；本機 Fable 最小 read 成功，其後 review 遇訂閱 quota，沿用已批准 Opus。沒有 API／購買 credits。
- Cursor Auto-only；registry、matrix、skills、examples 不變。兩個方向用順序 phase bundle，每 phase 一個 frontier lead。
- 新 policy 測試先紅後綠；107 項 focused run 首輪有 4 fail／1 error（舊 fixture／文件預期），修正後受影響範圍 34／34。首輪 control 46、install 35 通過。舊 R15 三個資料／rollback 反例獨立重現，符合修正後預期。沒有重跑雙 Python 全套；舊 release logs 是歷史。
- Claude 聚焦覆核主要修正成立；CLI 還原狀態記錄的小問題已補。native child、PATH、實際 apply 由本輪隨後實測，結果存獨立整合報告，不用單元測試代替。


## 3.1.5（2026-09-09）— 餘下三個 Sol role 全部轉 Astra

來源：Philip 2026-09-09 決定（緊接 3.1.4）。純 config ＋ 文件改動，冇 engine 改動，冇 test 改動；templates、registry、skills、catalogue、examples 同 3.1.4 逐 byte 相同。

| Role | codex 由 | 改為 | effort |
|---|---|---|---|
| `architecture-advisor` | `gpt-5.6-sol` | `gpt-6-astra` | `high`（不變） |
| `design-director` | `gpt-5.6-sol` | `gpt-6-astra` | `medium`（不變） |
| `release-verifier` | `gpt-5.6-sol` | `gpt-6-astra` | `medium`（不變） |

**Effort 一律保留原值**，唔跟住 model 一齊升。Philip 冇指定 effort，而 `01-SETUP.md` 同全域契約都寫明 effort 由工作難度決定：`release-verifier` 做機械式讀檔對證據、`design-director` 出方向，兩者維持 medium 係刻意，唔係漏改。`tests/test_fix_install.py::test_role_efforts_policy_and_validation` 斷言 codex effort（reviewer／architecture-advisor high、其餘 medium）因此照樣通過，唔使改 test。

結果：Codex 側變成四個判斷型 role 用 Astra（兩個 high、兩個 medium），四個執行型 role 用 Terra medium。**`gpt-5.6-sol` 唔再係任何 role 嘅 Codex route**；佢仍然留喺 `account-plan.json` 嘅 `models[]`（連 `cursor_pool` metadata）同 `availability.json` 嘅 `cursor:gpt-5.6-sol` 歷史記錄，唔刪。`route_strategy.review` 喺 3.1.4 已經係 `gpt-6-astra/high`，本版唔再改。

**同 3.1.4 一樣：呢個係候選路由，唔係可用性聲稱。** `codex:gpt-6-astra` 至今只記錄咗 efforts `["xhigh"]` 而且冇任何 capability grant，所以四個 Astra role 派工全部會被 gate 擋（`effort not observed on this surface`）。要 high 同 medium 兩個 effort 都做過 probe，先至派得出。

## 3.1.4（2026-09-09）— 派工 reviewer 改用 Astra high

來源：Philip 2026-09-09 決定。純 config ＋ 文件改動，冇 engine 改動；templates、registry、skills、catalogue、examples 同 3.1.3 逐 byte 相同。

| 項目 | 由 | 改為 |
|---|---|---|
| `config/roles.json` `independent-reviewer.codex` | `gpt-5.6-sol` | `gpt-6-astra`（`effort.codex` 維持 `high`） |
| `config/account-plan.json` `route_strategy.review` | `gpt-5.6-sol/high` | `gpt-6-astra/high` |
| `tests/test_fix_cursor_routing.py` | 斷言 `rs['review']=='gpt-5.6-sol/high'` | 斷言 `'gpt-6-astra/high'` |
| `01-SETUP.md`、`docs/ACCOUNT-ROUTING.md` | 「independent-reviewer 同 architecture-advisor 用 codex=high（Sol high）」 | 兩個 role 分開寫：reviewer Astra high、architecture-advisor 維持 Sol high |

理據：Philip 平時用 Codex 就係以 Astra 為基礎，所以由 kit 派出去嘅獨立 reviewer 應該同佢一致。`gpt-6-astra` 喺 `account-plan.json` 嘅 `models[]` 本身已經容許 `high`，所以 bootstrap preflight 唔需要改。

**冇改嘅**：`architecture-advisor`（Sol high）、`design-director`（Sol medium）、`release-verifier`（Sol medium）仍然行 Sol；Philip 今次只要求改 reviewer。Terra 四個 role（researcher、marketing-content-specialist、isolated-code-worker、skill-curator）不變 —— 派出去寫 code 嘅 worker 照舊 Terra medium。Cursor 全部維持 `cursor-auto`/`default`。

**注意**：呢個係候選路由，唔係可用性聲稱。`availability.json` 已經有 `codex:gpt-6-astra` binding（2026-09-08 記錄，efforts `[xhigh]`）。用 `high` 派工之前，按 `02-NATIVE-VERIFY.md` 要有一次觀察到 `high` 嘅記錄；未有就照樣會被 gate 以 effort 未驗證擋住，唔會靜靜當通過。

## 3.1.3（2026-09-09）— Codex 3.1.2 A 覆核（R15-01～R15-03）修正版

來源：Codex `workflow-review-3.1.2/CODEX-INTEGRATION-REVIEW.md`（A：BLOCKED，3 個 P2；R14-03、R13-02、R13-04 保留 CLOSED）。Engine 同文件改動；config、templates、registry、skills、catalog、docs CSV、examples 同 3.1.2 逐 byte 相同。新增 `tests/test_fix_r15.py`（11 個反例）。

| ID | 原問題（Codex 重現） | 修正 | 覆蓋測試 |
|---|---|---|---|
| R15-01 P2 | 3.1.1 布林 grant 遷移時，`_record_proof` 攞成筆 record 最新嗰個檔案；read 同 write 可以嚟自兩次 probe，於是 read grant 被指向 write.txt。用真實 3.1.1 producer 記 read→write 之後改壞 read.txt，3.1.2 仍然 authorize、promote、acceptance 全過 | `_traced_proof()`：由 record 再到 `history`（新到舊）搵第一個 `last_probe.capability` 相符嘅記錄，攞佢自己嘅 `evidence_path`／`evidence_sha256`／`last_probe.at`；嗰次 probe 冇 grant 到（例如 write／TOOL_DENIED）或者完全搵唔到，就唔遷移、唔授權，要重新 probe。pre-3.1.1 coarse record 分開處理（一次 fixture 同時測 read＋write，保留自己嘅檔案同日期，唔重新蓋時間）。另加：聲稱 granted 但冇 evidence_path 嘅 grant 一律拒絕 | `R1501BooleanGrantProvenance`（5） |
| R15-02 P2 | `stage_custom` 用固定名 `<id>.txn-staging`，喺 ownership 判斷同 journal 之前 `rmtree_force`；preflight 亦冇檢查。預先放一個未管理嘅同名 folder，preview 零 conflict，apply 直接刪咗佢，之後 copytree 失敗仍報 `rolled back and verified` | staging 名改為 `<id>.txn-staging-<今次 apply 嘅 token>`（`Txn.token`，`os.urandom`），寫入前入 journal，已存在即 `require` 拒絕；`preflight` 掃 catalog，任何 `.txn-staging` 路徑報 `stale-staging` conflict（新 HINT），apply 喺寫任何嘢之前拒絕，installer 永遠唔刪 | `R1502OwnedStagingPath`（3） |
| R15-03 P2 | rollback 驗證段嘅 `p.read_bytes()` 冇 catch；再次 PermissionError 就令 `txn.rollback()` 拋出，呼叫端收唔到 problems，行唔到 `rollback INCOMPLETE`／`.txn-failed.json` | 驗證段逐項 try／except OSError，讀唔到記 `UNKNOWN: could not be verified after rollback`，唔中斷其餘 path；created folders／links 同樣處理；呼叫端再包一層：`txn.rollback()` 自己拋錯都會寫 journal（記 `rollback itself raised …`），journal 寫唔到就喺錯誤訊息講明 | `R1503VerificationSafeRollback`（3） |

### 文件更正

- C15-01（Codex P3）：r15 報告寫「現有 Claude record 已過 7 日」有誤。實測 `verified_at` 係 2026-09-06T14:20:46.125216+00:00，Codex 2026-09-09T04:56Z 核對時只過 2.61 日，7 日期限喺 2026-09-13T14:20:46Z（香港 22:20:46）先到。r15 報告、checkpoint 同 memory 已更正；實際使用時按當時 timestamp 計，唔好因為文件日期誤算而多跑模型。

### 本階段未完成／已知限制

- 同 3.1.2：`codex:gpt-6-astra` 要先記 read probe；`cursor:cursor-auto` 未存在；W01 只到 managed 指示同 bundle 驗證；O01 runner INTERRUPTED 未實作；B 部分 NOT_RUN。

## 3.1.2（2026-09-09）— Codex 3.1.1 A 覆核（R14-01～R14-03）修正版

來源：Codex `workflow-review-3.1.1/CODEX-INTEGRATION-REVIEW.md`（A：BLOCKED，3 個 P2；R13-02、R13-04 CLOSED）。Engine＋CLI＋文件＋測試改動；config、templates、registry、skills、catalog 同 3.1.1 逐 byte 相同。新增 `tests/test_fix_r14.py`（10 個反例）。

| ID | 原問題（Codex 重現） | 修正 | 覆蓋測試 |
|---|---|---|---|
| R14-01 P2 | `record-binding` 將舊 grant 布林值抄入新記錄，整筆 proof 換成今次 probe；使用端只驗最新 proof，改動舊 read proof 或舊 write grant 過期，writer 仍可 authorize／promote／acceptance／dispatch | `grants.<capability>` 變成 object：`granted`、`outcome`、`at`、`evidence_path`、`evidence_sha256`、`source`、`context`；舊 entry 原樣 carry forward；3.1.1 布林同 pre-3.1.1 legacy flag 遷移到該 record 自己嘅 evidence 檔同 `verified_at`（真實來源、日期）；`gates.grant_error()` 逐 grant 核對自己嘅檔案 hash 同 7 日期限，validate execute 同 `workers.dispatch` 共用 | `R1401PerGrantProof`（3）、`R1401LegacyMigration`（1，即 Codex 第二個重現） |
| R14-02 P2 | `stage_custom` 喺 `copytree` 成功後先登記 created dir；copy 一半失敗留低半份 catalog 檔，卻報 `every write … rolled back`，重試報 `custom-catalog-drift` | copy 入 `<rid>.txn-staging`（登記喺任何檔案出現之前），成功先 `os.replace` 入 catalog；`Txn.rollback` 先刪 created folders 再 restore，並做還原後驗證（每個 path 對照 pre-apply 狀態），只有全部吻合先講 `rolled back and verified`，否則 `rollback INCOMPLETE`＋`.txn-failed.json` 列問題；錯誤訊息用實際還原統計 | `R1402StagedCatalogCopy`（3：全新 home 半份 copy、升級中半份 copy、restore 失敗如實報告） |
| R14-03 P2 | 新記錄無條件用 `args.cli_tested` 重建 `cli_help_verified`，照文件兩步記權限會清走 CLI 驗收，writer dispatch 被拒 | `cli_check`（`at`、`evidence_path`、`evidence_sha256`）由 `--cli-tested` 寫入，之後嘅 probe 原樣 carry forward；`gates.cli_error()` 核對佢嘅檔案 hash 同 7 日期限；pre-3.1.2 記錄用 record 自己嘅 proof | `R1403CliProofCarriedForward`（2） |

### 本階段未完成／已知限制

- 同 3.1.1：`codex:gpt-6-astra` 要先記 read probe；`cursor:cursor-auto` 未存在；B 部分 NOT_RUN。r14 報告第 1 節將新測試數寫成 11 個並漏列 `test_fix_binding_lifecycle.py`（實際 12 個），本段更正，報告頂部已加註。

## 3.1.1（2026-09-09）— Codex 3.1.0 整合覆核（R13-01～R13-04）修正版

來源：Codex `CODEX-INTEGRATION-REVIEW.md`（A 部分 BLOCKED：四個 P2）。維持 Cursor Auto-only；registry、skills、catalog、docs CSV 不變。Engine＋CLI＋templates＋文件＋測試改動；新增 `tests/test_fix_r13.py`（11 個反例）。

| ID | 原問題（Codex 重現） | 修正 | 覆蓋測試 |
|---|---|---|---|
| R13-01 P2 | Auto record 冇 permissions-tested 仍 AVAILABLE；含 Cursor primary-writer 嘅 bundle 通過 authorize、公開 promote、acceptance；record-binding 冇失敗 outcome 可撤銷 grant | `record-binding --capability read|write|readonly-enforced --outcome <…>`（兩個一齊）：SUCCESS 先 grant，其他 outcome 撤銷該 grant（history 保留，exit 2）；record 帶 `grants`／`last_probe`；`gates.granted()` 供使用端：所有 agent 要 read，writer 要 write，`workers.dispatch` 要 write；auto-selector 永不繼承 legacy `tool_permissions_tested`；固定 route 舊記錄 `true` 當 read＋write（2026-09-06 Claude fixture） | `R1301CapabilityGrants`（5） |
| R13-02 P2 | 換 phase／主控後舊 receipt 仍 authorize／dispatch／acceptance；持有 DISPATCH.lock 時仍可 promote | `gates.authorize(..., require_active=True)`：prepare／dispatch／acceptance 只服務 PROMOTED.json 嘅 bundle（`bundle superseded`）；`install.promote` 拒絕 DISPATCH.lock 存在，PROMOTED.json／結果加 `supersedes`（舊 digest、phase、未完成 worktree）；approve／promote 本身不受影響，re-promote 可恢復 | `R1302ActivePromotion`（2） |
| R13-03 P2 | 升級中途 OSError 留低混合版本（gates.py 3.1.0、其餘 3.0.12、managed.json 已更新），部署副本 verify exit 2 | `install.Txn`：apply 前 journal 每個 path 嘅原 bytes（含 managed.json、managed-links.json、bootstrap.json、catalog-state.json、CATALOG-INDEX.md、stale 刪除、新建 catalog folder 同 link），失敗即 restore（用 `Path.write_bytes`＋`os.replace`，唔經可能已壞嘅 write 路徑），錯誤寫明 `rolled back`；restore 失敗留 `.txn-failed.json` 並報 `rollback INCOMPLETE` | `R1303TransactionalApply`（3：升級中斷、首次安裝中斷、stale 刪除 journal） |
| R13-04 P2 | `init --platform codex` 生成嘅 AGENTS.md 仍寫 Claude plans／Codex reviews；User Rule 只寫單一方向 | `templates/PROJECT-AGENTS.md` 用 `{{BRAIN}}`／`{{REVIEWER}}`，`init_project` 按 primary_platform 填（claude→Codex review，codex→Claude review，cursor→bundle 指定）；User Rule、`03-PROJECT.md`、`docs/ACCEPTANCE.md` 寫兩個方向同一 matrix；PROJECT-AGENTS 加 active promotion 規則 | `R1304DirectionAwareInstructions`（2，含 Codex brain triad bundle authorize） |

### 本階段未完成／已知限制

- 現有 runtime 記錄：`codex:gpt-6-astra`（tool_permissions_tested false）喺 3.1.1 使用端下要先記 read probe 先用得；`claude:claude-sonnet-5` 靠 legacy flag 維持 read＋write。Cursor Auto probe 仍未做。
- W01 cross-Codex 只到 managed 指示同 bundle 驗證；冇新 mode schema。O01 runner INTERRUPTED 狀態未實作。

## 3.1.0（2026-09-08）— Cursor Auto-only（Philip決定）、binding分型、field review整合

來源：Philip 2026-09-08指令（「Cursor只用Auto，取消舊的逐角色model及effort設定；保留已完成的Windows、來源審核、安裝交易及binding修復；不要用3.2.0整包覆蓋；不要重新設計skill matrix」）同佢交嚟嘅`PHILIP-FIELD-REVIEW-AND-CURSOR-AUTO-2026-09-08`（第三方設計輸入，只借需求同驗收矩陣）。以本機3.0.12為基礎；config＋engine＋文件＋測試改動；registry、skills、catalog不變。

| ID | 原問題／需求 | 修正 | 覆蓋測試 |
|---|---|---|---|
| CA-01 policy | 3.0.7至3.0.12逐role釘Cursor model／effort（兩條usage line），E-05證實Cursor唔理subagent effort suffix | `config/account-plan.json`：新增auto-selector model `cursor-auto`（provider cursor，kind auto-selector，efforts [default]）；`cursor_routing`／`cursor_lines`／`route_strategy.cursor_line*`改為`cursor_policy`（selection auto、selector_model cursor-auto、subagent_model_field inherit、blocked_models保留Fable）同`route_strategy.cursor_auto`；`config/roles.json`八個role cursor＝`cursor-auto`、effort.cursor＝`default`；`gates.cursor_route_error`改為Auto-only gate（固定backend一律refuse，Fable blocked） | `test_fix_cursor_routing.py`、`test_fix_cursor_policy.py::CursorPolicyGate`、`test_fix_install.py` |
| CA-02 generator | Cursor adapter寫`<id>[effort=...]` | `install.agent_files`：auto-selector→`model: inherit`（官方預設語意），無suffix，readonly保留；`install.draft_bundle`：model同effort都由route_strategy嚟（Cursor draft＝cursor-auto/default；亦修正咗3.0.11披露嘅「draft effort固定medium」） | routing tests（adapters inherit、draft）、`test_fix_install.py` |
| CA-03 binding分型 | Auto冇固定backend，舊「requested==observed」規則唔適用；但唔可以將舊固定record改名當Auto證據 | `workflow.py record-binding`：新增`--selector auto`（auto-selector model必填；固定model禁用），`--observed-model`對auto只接受省略／auto／unknown，record帶`kind`同`selector`；`gates.validate(execute=True)`：auto-selector要`kind`＋`selector`欄（否則「lacks selector probe fields」），唔要求equality，唔可以聲稱backend；固定route照舊（R8-01／R8-02），且唔可以帶auto-selector record | `test_fix_cursor_policy.py::AutoSelectorBinding`（A02、A03、A05、A08、E04）、`test_fix_binding_lifecycle.py`（改用Codex固定route；新增E01／E02 frozen evidence case） |
| CA-04 templates／docs | User Rule、01-SETUP、02-NATIVE-VERIFY、ACCOUNT-ROUTING、README、00-開始寫兩條line | 全部改為Auto政策；02-NATIVE-VERIFY Cursor段重寫：Auto binding指令、probe要記嘅欄位、outcome分類（MODEL_DECLINED／TOOL_DENIED／NO_WRITE_ATTEMPT／UNCHANGED_FILES／POSTCHECK_REJECTED／OPERATOR_OBSERVATION／SUCCESS／UNVERIFIED／INTERRUPTED）、最小pilot（要另行批准）；舊固定model時代嘅實測保留做歷史；`PROJECT-AGENTS.md`註明Cursor session on Auto | documents tests |

### 本機修復 ↔ 3.2.0意圖對照（keep／port／n-a）

- keep：UTF-8明確讀寫（F01）、case-insensitive protected paths、junction／reparse防護（R02／R03／R3-01）、manifest／hash／copy同源與unattested file阻擋（R2-01）、stale managed resource清理（R05）、user-modified先報conflict、全部target預檢後先寫（R2-02）、source pin drift阻擋（F01–F11）、`approval_policy="on-request"`（H1）、profile load probe（H2）、evidence檔＋hash（gates.py）、R8-01／R8-02 substitution撤銷、R11-01 evidence freeze／addendum、R11-02 outcome分類。
- port：C03「Auto可保留unknown backend」→ auto-selector binding（CA-03）；「custom subagent inherit」→ CA-02；outcome分類寫入E步文件（CA-04）。
- n-a／deferred：3.2嘅`wfcore`／`wf.py` schema唔移植；cross-Codex主控（Codex brain＋Claude review）呢輪唔加新mode（Philip指令冇要求，屬mode／matrix改動，另行決定）；Cursor Auto真實pilot要Philip另批一次model call。

### Owner 決定（可逆）

- Philip 2026-09-08：Cursor只用Auto，取消逐role model／effort；保留Windows、來源審核、安裝交易、binding修復；唔用3.2.0整包覆蓋；唔重設計skill matrix；套件改動＋測試＋deploy preview先交Codex，global apply等佢批准。
- Fable喺Cursor：kit唔釘，但Auto可能route到，kit睇唔到亦阻止唔到——記為接受嘅風險，唔係guard。

### 本階段未完成／已知限制

- `cursor:cursor-auto` binding未記錄（要真實Auto probe，需批准）；apply之後Cursor agent入bundle前會被gate拒絕（A05）。舊`cursor:grok-4.6`／`gpt-5.6-sol`／`claude-opus-5`記錄留history。Sol／Opus平台拒寫、Codex Terra／Sol本機call、TEST-RESULTS coverage keys：同3.0.12。

## 3.0.12（2026-09-08）— Codex 覆核 3.0.11（R11-01、R11-02）修正版

來源：Codex 對 3.0.11 嘅覆核（`CODEX-REVIEW-3.0.11-2026-09-08.md`：配置／套件 PASS，native 交接兩個 P2）。只改文件、測試同 runtime 紀錄；冇 engine 改動；config、templates、registry、skills 同 3.0.11 逐 byte 相同。

| ID | 原問題 | 修正 | 覆蓋測試 |
|---|---|---|---|
| R11-01 P2（runtime） | 三個 Cursor binding 共用 `live-evidence/cursor-2026-09-08.txt`，記錄之後檔案被追加，`gates.validate(..., execute=True)` 以 `availability evidence hash mismatch` 拒絕全部三個 model | 證據檔按 R11-02 更正後定稿並標明 FROZEN（之後觀察另開 addendum 檔），再重新 `record-binding`：grok-4.6 efforts high／medium（P1／P2 有平台拒寫）、gpt-5.6-sol high、claude-opus-5 high（P3／P4 冇發出寫入工具，唔記 permissions-tested）；使用端反例三個 model 通過。`02-NATIVE-VERIFY.md` 加 E-08：evidence 檔定稿先 record，記錄後唔可追加 | documents test（`hash mismatch`）；runtime 核對見 r12 報告 |
| R11-02 P2（文件） | `SOURCE-COVERAGE.md` 將 R1–R4 effort probe 寫成「四次寫入全部被拒」；`02-NATIVE-VERIFY.md` 將 R3／R4 嘅 picker／Auto 解讀寫成「證實」，但 R3／R4 之間嘅設定變更只有操作者確認；「每次 run 兩行、用 token 數分辨」被寫成一般規則 | 分開四樣嘢：模型自行唔寫、實際工具拒絕（只有 P1／P2 Grok）、fixture hash 未變、設定／dashboard 觀察；R3／R4 標明操作者確認嘅推論；row 對應限定於今次已記錄嘅 run；`01-SETUP.md`、`ACCOUNT-ROUTING.md` 同步改措辭 | documents test（無「四次寫入全部被拒」、有「操作者確認」） |

### 本階段未完成／已知限制

- Sol／Opus 嘅 Cursor 平台拒寫未實測（binding 冇 permissions-tested）；Codex Astra binding 同樣未測寫入拒絕；discovery draft effort 仍係 engine 固定 medium；`TEST-RESULTS.json` `coverage` 固定清單未加 3.0.7–3.0.12 鍵。

## 3.0.11（2026-09-08）— Cursor E 步實測：effort 跟 picker（E-05）、dashboard label mapping（E-06）、Fast tier（E-07）

來源：2026-09-08 Cursor E 步（fixture 讀寫、dashboard usage row、四次 effort probe）、Codex GPT-6 Astra xhigh 諮詢（`~/.ai-dev-workflow/live-evidence/codex-consult-cursor-auto-2026-09-08/`）同 Philip 決定（subagent 維持釘死 model、唔用 Auto；3.0.11 揀方案 (a)）。Config 同文件改動，冇 engine 改動；registry、skills、templates（含 User Rule）不變。

| ID | 原問題 | 修正 | 覆蓋測試 |
|---|---|---|---|
| E-05 | pw-release-verifier adapter 寫 `grok-4.6[effort=medium]`，dashboard 卻係 `cursor-grok-4.6-high-fast`；四次 probe（frontmatter suffix 同 slug `grok-4.6-medium`，各喺 picker High／Medium 下跑）顯示 Grok subagent 嘅 dashboard effort 跟 picker 對 Cursor Grok 4.6 嘅 effort 設定行；suffix 同 slug 都釘唔到，UI chip 只顯示設定字串（3.0.12 更正：R3／R4 之間嘅設定變更係操作者確認，讀法屬推論；四次 probe 冇寫入嘗試） | `config/roles.json`：release-verifier、skill-curator `effort.cursor` = high（五個 Grok role 全 high，同 Cursor 預設一致）；`config/account-plan.json` `route_strategy.cursor_line1` = `grok-4.6/high`；`02-NATIVE-VERIFY.md`／`01-SETUP.md`／`docs/ACCOUNT-ROUTING.md` 寫明 effort 跟 picker、kit 工作 picker 保持 High、suffix 只表達意圖；E 步要記 picker 嘅 Grok effort 設定 | `test_fix_install.py::test_role_efforts_policy_and_validation`；`test_fix_cursor_routing.py`：roles split、adapters、draft、documents |
| E-06 | 冇寫 dashboard label 同 `--observed-model` 嘅對應 | `02-NATIVE-VERIFY.md`：label 格式 `[cursor-]<id>-[thinking-]<effort>-<speed tier>`，`--observed-model` 記 base id，label 出現另一個 base model 即係替換 → STOP、唔記 binding | documents test（`cursor-grok-4.6-high-fast`） |
| E-07 | `ACCOUNT-ROUTING.md` 將 Grok $2/$6 當成 Pro+ 實際計價；官方頁：Fast 係 Pro 以上預設 speed tier（$4/$12） | 註明 Standard／Fast 同預設；on-demand 關閉時 included usage 用盡即停、唔收費；主 chat 用 Auto 時 dashboard 只顯示 `auto` | documents test（`Standard`、`Fast`） |

### Owner 決定（可逆）

- Philip 2026-09-08：Cursor subagent 維持釘死 model，唔改 Auto；主 chat 由佢自己揀，kit 工作建議 Cursor Grok 4.6 High；Fable 喺 Cursor 繼續 blocked（官方 help 頁 Router 模型清單有 Claude Fable 5.1；Router 只限 Teams／Enterprise，個人 plan Auto 會唔會揀 Fable 未能核實）。
- `grok-4.6-medium` slug：Cursor 接受呢個字串而且仍然行 Grok 4.6（冇替換），但釘唔到 medium，唔採用。

### 本階段未完成／已知限制

- `install.draft_bundle` 嘅 discovery draft main agent effort 係 engine 固定值 medium（所有平台），`route_strategy.cursor_line1` 只供應 model id；3.0.11 冇改 engine，所以 Cursor discovery draft 仍寫 medium（實際 effort 跟 picker）。
- Sol／Opus subagent effort 只喺 high 觀察過（P3／P4）；`TEST-RESULTS.json` `coverage` 固定清單未加 3.0.7–3.0.11 鍵；Codex Terra／Sol 本機 model call 未做（Astra xhigh 已由 `codex exec` session 紀錄證實並記錄 binding）。

## 3.0.10（2026-09-07）— Cursor line 1 effort 政策 + Codex 3.0.9 文件備註

來源：Philip 2026-09-07 決定（部署 3.0.9 之後，睇到五個 Grok adapter 全部 medium）同 Codex 3.0.9 覆核嘅輕微文件備註。Config 同文件改動，冇 engine 改動；Cursor 模型分工、pool 政策、registry、skills 不變。

| ID | 原問題 | 修正 | 覆蓋測試 |
|---|---|---|---|
| CE-01 | 3.0.7 加 Grok 時照搬「daily = medium」政策，五個 line 1 role 全部 `grok-4.6[effort=medium]`，低過 Cursor 官方 Grok 4.6 預設（high）；Philip 想工作型 role 跟 Cursor 預設 | `config/roles.json`：isolated-code-worker、researcher、marketing-content-specialist 嘅 `effort.cursor` = high；release-verifier、skill-curator（機械性讀檔對證據）維持 medium，慳 Cursor pool；xhigh 唔做預設，由 bundle 逐次指定（plan 已列）。Line 2 三個 role 維持 high | `test_fix_install.py::test_role_efforts_policy_and_validation`、`test_fix_cursor_routing.py::test_roles_split_between_the_two_cursor_lines`、`test_cursor_adapters_carry_the_cursor_column_and_slug`（worker high、verifier medium） |
| C9-01 doc | `02-NATIVE-VERIFY.md` 寫 `validate --execute`，但 CLI `validate` 只有 bundle 參數，`execute=True` 係內部 `gates.validate` 參數 | 改為內部函式寫法並註明 CLI `validate` 只做 draft schema 檢查 | 文件測試不變（`C701Documents` 仍要求 `--observed-model`、`blocked_models` 字樣） |

### Owner 決定（可逆）

- Effort 係候選值：Pro+ picker 實際可選嘅 Grok effort 要 E 步核實；`record-binding --efforts` 只寫實測過嘅值。

### 本階段未完成／已知限制

- 同 3.0.9：Cursor／Codex E 步 NOT_RUN；`TEST-RESULTS.json` `coverage` 固定清單未加 3.0.7–3.0.10 鍵。

## 3.0.9（2026-09-07）— Codex 覆核 3.0.8（R8-01、R8-02）修正版

來源：Codex 對 3.0.8 嘅覆核（`CODEX-REVIEW-3.0.8-2026-09-07.md`：R7-01／R7-02／C7-01 已確認修正，兩個 interpreter 各 100 個針對性測試全過；新增兩個 P2：observed-model 只喺寫入入口檢查）。先照 Codex 嘅 `probe_binding_lifecycle.py`／`probe_binding_consumer.py` 寫成失敗測試（3.0.8 快照上紅），再修正；覆蓋於新增 `tests/test_fix_binding_lifecycle.py`（7 個）。改動：`engine/gates.py`（validate execute 段）、`workflow.py`（record-binding）、`tests/test_control.py`（availability fixture 加 `observed_model`）、`tests/test_fix_cursor_policy.py`（兩個 assertion 改為「記錄為 SUBSTITUTED」）、文件。config、registry、skills、docs CSV 不變；Cursor 模型分工不變。

| ID | 原問題 | 修正 | 覆蓋測試 |
|---|---|---|---|
| R8-01 P2 | `validate(..., execute=True)` 只查 status、effort、auth、證據檔／hash、日期，冇要求 `observed_model` 存在或同 requested model 一致；`authorize()` 直接用呢個結果：刪去 `observed_model`（3.0.7 舊格式）或改成 Opus 嘅 Grok binding 仍然 authorize True | execute 驗證層加規則：Cursor binding 必須有非空 `observed_model`（舊記錄以「predates observed-model recording; re-verify」拒絕）；任何平台有 `observed_model` 就必須等於 requested model（「binding contradicts itself」）；Claude／Codex 冇欄位嘅舊記錄保持相容。`promote`／`dispatch`／`acceptance` 共用 authorize，自動一致。fixture helper `availability()` 改為新格式 | `R801ObservedModelAtTheConsumer`（5：正例、舊格式拒絕、矛盾拒絕、SUBSTITUTED 拒絕、Claude 相容＋矛盾＋缺 binding 對照） |
| R8-02 P2 | 模型替換時 `require(observed == model)` 喺讀寫 availability 之前拋出：全新 home 唔會建立 AVAILABLE，但已有嘅成功記錄原樣保留，`authorize()` True，公開 `promote` 照樣 PROMOTED | `record-binding` 遇到有證據嘅替換觀察：先將該 platform／model binding 改寫為 `SUBSTITUTED`（requested_model、observed_model、reason、新 evidence path／hash），舊記錄（連 evidence path）保留喺 `history`（上限十項），其他 binding 不變，再以 GateError 退出；validate execute 對 `SUBSTITUTED` 以「model availability revoked …」拒絕；再有一次觀察相符嘅 `record-binding` 先恢復 AVAILABLE（revocation 留喺 history）。漏打 `--observed-model` 仍係命令錯誤：唔讀唔寫 availability | `R802SubstitutionRevokesTheBinding::test_full_sequence_success_substitution_refusal_recovery`（成功 → 替換 → validate／authorize／公開 promote 全部拒絕 → 命令錯誤不改記錄 → 相符再驗收恢復 → promote 成功；其他 binding 同舊證據保留）、`test_history_is_capped` |

### Owner 決定（可逆）

- 替換記錄以 `SUBSTITUTED` status 留喺同一個 key（唔另開 key），配 `history` 保存歷史；Claude／Codex 3.0.6 前嘅記錄（例如 Philip 已記錄嘅 `claude:claude-sonnet-5`）冇 `observed_model` 仍然有效。

### 本階段未完成／已知限制

- 本版未 `bootstrap --apply`；Cursor／Codex E 步仍 NOT_RUN；Philip 現有 `availability.json` 只有 Claude Sonnet 記錄，Cursor 記錄要用 `--observed-model` 新做。
- `TEST-RESULTS.json` `coverage` 固定清單未加 3.0.7–3.0.9 鍵，覆蓋以 CHANGELOG 測試表為準。

## 3.0.8（2026-09-07）— Codex 覆核 3.0.7（R7-01、R7-02、C7-01）修正版

來源：Codex 對 3.0.7 嘅覆核（`CODEX-REVIEW-3.0.7-2026-09-07.md`：兩個 interpreter 各 89 個針對性測試全過，但獨立反例證明 Cursor 政策未入 gates；官方 Fable 頁揭示平台自動換 Opus）。同前幾輪一樣先核對重現（Claude 獨立 fetch Cursor 官方 Fable／Grok／Opus／subagents／pricing 頁，確認 Codex 引述），再寫失敗測試、再修正；覆蓋於新增 `tests/test_fix_cursor_policy.py`（11 個），並以 3.0.7 快照確認新測試喺舊版會失敗。改動：`config/account-plan.json`（`cursor_routing` 政策、architecture-advisor 路由、grok-4.6 加 xhigh）、`config/roles.json`（architecture-advisor cursor = `claude-opus-5`）、`engine/gates.py`（`cursor_route_error`、validate、fallback）、`engine/install.py`（preflight 用同一政策）、`workflow.py`（`fallback --platform --role`、`record-binding --observed-model`）、tests（`test_fix_cursor_routing.py` 三個 assertion 跟 advisor 改 Opus；`test_fix_install.py::PromoteCases::test_write_owner_follows_bundle` 嘅 Cursor integration-owner fixture 改用 `grok-4.6`，因為 Sonnet 而家喺 Cursor 被 gate 拒絕）、文件。registry、skills、docs CSV 不變。

| ID | 原問題 | 修正 | 覆蓋測試 |
|---|---|---|---|
| R7-01 P1 | 3.0.7 將 Cursor architecture-advisor 指定為 Fable 5.1，但 Cursor 官方 Fable 5.1 頁寫明「When a request trips one of those guardrails, Cursor routes it to Claude Opus automatically so your work continues without an error」；呢個平台自動替換唔經 `gates.fallback`，同 Philip「safety／policy denial 即停」規則相衝；subagent 文件亦列 admin／legacy Max Mode／plan 限制下「falls back to a compatible model」 | Philip 2026-09-07 決定：architecture-advisor 喺 Cursor 改用 `claude-opus-5` high（官方 Opus 5 頁 ZDR-compatible、冇自動替換條款）；`claude-fable-5-1` 列入 `cursor_routing.blocked_models`，preflight、validate、fallback 一律拒絕，直到有官方支援並經驗證、可以 STOP 嘅方法。`record-binding` 加 `--observed-model`：Cursor binding 必須提供，同 `--model` 不符即拒絕（唔寫 AVAILABLE），binding 記 `observed_model`。文件區分 kit fallback（proposal helper，policy／safety 一律 STOP）同平台自動替換（要觀察、要停） | `R701ObservedModelBinding`（4）；`R702CursorPolicyGate::test_policy_cases_from_the_codex_review`（Fable blocked）；`test_fallback_proposals_follow_the_platform_policy`（safety_refusal STOP、Fable blocked） |
| R7-02 P2 | `role_efforts()` 只檢查 model 喺 plan 同 effort 列入；`gates.validate()` 只限制 Claude／Codex provider；Codex 反例：Cursor researcher／Sonnet 5、marketing／Opus、reviewer／Astra、reviewer／Grok 全部 VALID_DRAFT 同 AUTHORIZED_SCHEMA，mock 將 researcher cursor 改成 Sonnet／Opus／Astra 亦通過 preflight | `account-plan.json` 加機讀 `cursor_routing`（line1_pool、line2_pool、line2_roles、line2_models、excluded_models、blocked_models）；`gates.cursor_route_error(role, model)` 一份政策三處共用：`install.role_efforts`（adapter preflight）、`gates.validate`（platform cursor 嘅每個 agent，主 session role 亦當 line 1）、`gates.fallback(reason, alternatives, platform, role)`（Cursor alternatives 逐個過政策；Claude／Codex alternatives 檢查 provider；alternative 必須喺 plan）。拒絕：Sonnet 5、冇 `cursor_pool` 嘅 model（例如 Astra）、操作型 role 用 line 2 model、line 2 role 用 line 1 model、blocked model。Claude／Codex 路由不變 | `R702CursorPolicyGate`（6：Codex 六個案例 draft＋execute-synthetic、主 session role、Claude／Codex 回歸、preflight 三個 mock、政策存在／roles 對齊、fallback 正反例） |
| C7-01 P3 | `SOURCE-COVERAGE.md` 寫 Pro+ $20/月（官方 models-and-pricing：Pro $20、Pro Plus $60；pricing 首頁 $20 係 Individual 分頁預設）；`02-NATIVE-VERIFY.md`／`SOURCE-COVERAGE.md` 泛指第三方另收 Cursor Token Rate（官方：只適用 Teams／Enterprise） | 兩份文件更正；ACCOUNT-ROUTING quota 段同步；加 Fable／Grok／Opus 官方頁摘錄同 subagents 替換條款 | `C701Documents`（1） |

### Owner 決定（可逆）

- architecture-advisor 喺 Cursor 用 `claude-opus-5` high（Philip 2026-09-07，Codex R7-01 之後）；Fable 5.1 喺 Claude 側仍係升級路由，只係 Cursor 上 blocked。
- Cursor 唔設 fallback 鏈不變；`fallback --platform cursor --role <role>` 只係 proposal，仍要 availability check。
- `grok-4.6` efforts 加 `xhigh`（官方頁列 xhigh／high 預設／medium／low）；值係候選，Pro+ picker 實測先算。

### 本階段未完成／已知限制

- `claude-fable-5-1` 同 `grok-4.6` 嘅 Model ID 由 Codex 喺官方頁見到，Claude 嘅 fetch 只見 display name；`cursor_id` 只記本機 bundle 或文件例子見過嘅 slug（grok-4.6 兩者都有）。
- 本版未 `bootstrap --apply`；Cursor／Codex E 步仍 NOT_RUN；`record-binding --platform cursor --observed-model` 逐個 model 未做。
- `TEST-RESULTS.json` 嘅 `coverage` 固定清單未加 3.0.7／3.0.8 鍵；覆蓋以 CHANGELOG 測試表為準。

## 3.0.7（2026-09-07）— Cursor 兩條 usage line 路由 + E 步文件備註

來源：Philip 2026-09-07 決定（本機 Cursor 3.19.7；Cursor 文件 2026-09-07 讀取：Cursor Models pool 同 Other Models pool 兩條 line，價錢同 slug 證據見 `docs/SOURCE-COVERAGE.md`）同 3.0.6 部署後 E 步觀察（E-01、E-02）。改動：`config/roles.json`、`config/account-plan.json`、`engine/install.py`（三處）、`tests/test_fix_install.py`（三個 assertion：role effort 政策同 adapter model 改為 cursor 欄，Cursor project draft 起始 model 改為 `grok-4.6`）、新增 `tests/test_fix_cursor_routing.py`（8 個）、文件。本機兩個 interpreter 各 226 個測試 0 failures、0 errors、1 skipped；紅色證據 `evidence/reverification/cr-tests-on-3.0.6-snapshot.txt`。`config/registry.json` 只改三個 `notes` 字串（repo、commit、tier、dependencies、promote_allowed 全部不變）；`skills/**`、docs CSV 不變。

| ID | 原問題 | 修正 | 覆蓋測試 |
|---|---|---|---|
| CR-01 | 8 個 Cursor adapter 直接沿用 Claude column（Sonnet 5／Opus 5），全部扣 Cursor 嘅 Other Models pool（Sonnet 5 $2/$10 每百萬 token 入/出）；Cursor Models pool（Grok 4.6 $2/$6、Composer 2.5 $0.5/$2.5，included usage 明顯多）完全冇用；`draft` 為 Cursor project 起 bundle 亦硬編碼 Sonnet 5 | `roles.json` 每個 role 加 `cursor` model 欄：line 1（researcher、marketing-content-specialist、release-verifier、isolated-code-worker、skill-curator）= `grok-4.6` medium；line 2 只限 review／advisor：independent-reviewer = `gpt-5.6-sol` high、architecture-advisor = `claude-fable-5-1` high、design-director = `claude-opus-5` high。`account-plan.json` 加 `grok-4.6`（provider cursor，tier daily-cursor-native），每個 Cursor 有提供嘅 model 記 `cursor_pool`，已知 picker slug 記 `cursor_id`，`route_strategy` 以 `cursor_line1`／`cursor_line1_ui`／`cursor_line2_*` 取代 `cursor_ui`（Sonnet 5 唔再係 Cursor 路由，冇 fallback 鏈），加 `cursor_lines` 說明。`install.role_efforts` 要求 `cursor` 欄存在且喺 plan 內（缺欄或未列 model 一律 GateError，乜都唔寫）；adapter 寫 `cursor_id` 或 kit id；`draft_bundle` 起始 model 由 `route_strategy` 派生（Cursor = `cursor_line1`） | `tests/test_fix_cursor_routing.py::CursorTwoLines`（roles 分線、route_strategy、adapters、slug alias、preflight block、bundle gate、draft、文件）；`test_fix_install.py::test_role_efforts_policy_and_validation`、`test_adapters_follow_role_effort_and_stay_identical` 改為 cursor 欄，`DraftCases::test_draft_reads_setup_state` 嘅 Cursor 預期改為 `grok-4.6` |
| E-01 doc | worker worktree 永遠冇 `.ai/local/PROMOTED.json`（git-ignored、只喺 primary checkout），bare prompt 起嘅 worker 會拒絕實作；文件冇講授權嚟自 runner prompt | `templates/PROJECT-AGENTS.md` 寫明 worker 由 runner prompt（bundle_digest、phase、worker contract）授權，唔靠搵到 PROMOTED.json | `test_documents_state_the_two_lines_and_the_step_e_notes` |
| E-02 doc | `02-NATIVE-VERIFY.md` 要求 `claude --help` 列出 `--max-turns`；claude 2.1.260 隱藏咗但仍接受 | 改為喺 fixture 實跑 runner argv 確認，唔以 help 有冇列出判定 | 同上 |
| 文件 | 01-SETUP／02-NATIVE-VERIFY／ACCOUNT-ROUTING／CURSOR-USER-RULE／00-開始 仍寫「Cursor adapter 用 Claude model」「Cursor Sonnet high」 | 改為兩條 line 政策；User Rules 位置（Cursor Settings → Customize → Rules → User Rules，`Ctrl+Shift+J`）；逐 model `record-binding --platform cursor`；Fable 5.1 喺 Cursor 要先批 Privacy Mode data retention；Grok 新版係 config bump 加 live check，唔用「latest」別名；Auto mode 唔入 bundle。`SOURCE-COVERAGE.md` 加 2026-09-07 Cursor 四頁、本機 3.19.7 bundle slug 證據同 vercel LICENSE 研究結果 | 同上 |
| registry notes | impeccable curator review（risk high）同 vercel LICENSE 研究結果冇記入套件 | `impeccable` notes 加 env guard（`IMPECCABLE_LIVE_COPY_AGENT=off`、`IMPECCABLE_NO_TELEMETRY`／`NO_UPDATE_CHECK`／`NO_STALENESS_CHECK=1`、hook-admin／pin 冇批准唔准跑、唔預設 promote）；兩個 vercel notes 記「063bee94 仍係 HEAD、歷史冇 LICENSE、等上游、唔改 pin」 | 無（`notes` 係資訊性欄位，gates 唔讀） |

### Owner 決定（可逆）

- Cursor 唔用 Auto mode 做可重現工作：Auto 按被 route 到嘅 model 計價（唔係獨立 pool），亦冇固定 id 可以記 evidence。
- Cursor 唔設 fallback 鏈：分線係按 role，唔係按失敗；`workflow.py fallback` 機制不變。
- Claude／Codex 側 adapter 不變：advisor Opus 5 medium、reviewer Sol high 係 default，Fable 5.1／Astra 維持升級路由（`frontier_concurrency` 1）。
- vercel 兩個 id 維持 NOT_FETCHED 等上游 LICENSE；impeccable 留喺 catalogue，唔預設 promote。

### 本階段未完成／已知限制

- `claude-fable-5-1` 嘅 Cursor picker slug 未見於 Cursor 文件或本機 bundle（bundle 只有 Bedrock 式 `us.anthropic.claude-fable-5`）；E 步核實後如有不同，改 `account-plan.json` `cursor_id` 再 bootstrap。`grok-4.6` 嘅 effort 值（low／medium／high）係候選，Pro+ picker 實測先算。
- 本版未 `bootstrap --apply`；apply 後 8 個未手改嘅 Cursor adapter 會更新，`CURSOR-USER-RULE.txt` 有改要重新貼。
- `record-binding --platform cursor` 逐個 model 未做；Codex／Cursor E 步仍 NOT_RUN。

## 3.0.6（2026-09-06）— Codex 覆核 3.0.5（H2）文件修正版

來源：Codex 對 3.0.5 嘅覆核（H1 已修正並獨立驗證：原樣 snippet 同 pw profile 都可以由本機 Codex CLI 0.153.3 載入；新增 H2 P2）。本版只改文件同一個文件一致性測試，`engine/**`、`workflow.py`、registry、skills、docs CSV 同 3.0.5 逐 byte 相同；H1 程式修正冇重做。

| ID | 原問題 | 修正 | 覆蓋測試 |
|---|---|---|---|
| H2 P2 | `02-NATIVE-VERIFY.md` 要求 `codex --profile pw features list` exit 0；0.153.3 嘅 `--profile` 只適用於 runtime commands 同 `codex mcp`，`features list` 會先以 `--profile only applies to runtime commands and \`codex mcp\`` exit 1（正確同錯誤 profile 都一樣），照文件跑 E 步會得出錯誤嘅失敗結果；「或任何唔會 call 模型嘅 subcommand」亦不準確 | 改為 Codex 已實測嘅 `codex --profile pw mcp list`（原樣 snippet exit 0；profile 內無效值 exit 1 並指出 `pw.config.toml` 行號；`untrusted` exit 1 報 no longer supported），並註明此步只證明 profile 載入得到，model／effort、service tier、權限、Desktop 生效設定要分別驗收；`01-SETUP.md` B 步同步指向呢個命令；Claude 以唯讀方式喺 codex.exe binary 確認同一句錯誤訊息 | `test_setup_documents_match_the_generated_policy` 加入：`02-NATIVE-VERIFY.md` 必須含 `codex --profile pw mcp list`，唔可以再含 `--profile pw features list` |

## 3.0.5（2026-09-06）— Codex 部署交接覆核（H1）修正版

來源：Codex 對 3.0.4 部署交接嘅覆核（3.0.4 程式修正已通過、R3-01 關閉；新增原生設定載入測試發現 H1 P1）。先核對重現證據（Codex 以本機 codex.exe 0.153.3 喺三個獨立 `CODEX_HOME` 跑 `features list`：installer 原樣 snippet exit 1、改 on-request exit 0、無效值 exit 1；Claude 另以唯讀方式喺 codex.exe binary 內確認同一句拒絕訊息，因為 Claude 本身執行 codex.exe 被 auto-mode classifier 擋住），再寫失敗測試、再修正；覆蓋於 `tests/test_fix_rereview.py` 新增 `H1CodexApprovalPolicy`（3 個），並以 Codex 保存嘅 3.0.4 快照確認新測試喺舊版會失敗。registry、skills、docs CSV 仍係原 bytes。

| ID | 原問題 | 修正 | 覆蓋測試 |
|---|---|---|---|
| H1 P1 | `agent_files` 生成嘅 `CODEX-CONFIG-SNIPPET.toml` 寫 `approval_policy = "untrusted"`；呢個 key 同值仍存在於 schema，但本機 Codex CLI 0.153.3 載入 config 時以 `approval_policy = "untrusted" is no longer supported; remove this setting` 拒絕，將 snippet 用作 `--profile pw` 檔案會令 Codex 完全開唔到 | snippet 改為 `approval_policy = "on-request"`（0.153.3 仍接受嘅互動審批 policy，唔係承諾同舊 untrusted 逐命令行為相同）；`sandbox_mode = "read-only"`、model、effort 不變；改 source，唔喺 runtime 偷改 generated 檔案 | `H1CodexApprovalPolicy`：generated snippet 只含四個 override 且 policy 係 on-request（service_tier 等其他 key 一律繼承）；bootstrap 寫出嘅 snippet 同 `.codex/**` 冇任何 `untrusted`，再 preview 零 conflict；`01-SETUP.md`／`02-NATIVE-VERIFY.md` 同 generated 值一致 |
| 文件 | 「profile 檔案已建立」容易被寫成「所有入口已切換」；`service_tier` 冇覆寫；01-SETUP 仍寫新 home 係 83 條路徑 | `01-SETUP.md` B 步：pw.config.toml 只影響明確 `--profile pw` 嘅 CLI，Desktop 同 dispatch runner（明確 argv `-a never --sandbox ...`）唔經佢；`service_tier` 由 config.toml 繼承，E 步要記錄實際生效值；路徑數改正為 88（3.0.1 起多咗五個 test 檔）。`02-NATIVE-VERIFY.md` Codex 段：runner literal argv、`codex --profile pw features list` 載入實測（3.0.6 H2 改正為 `codex --profile pw mcp list`）、`priority` = Fast mode（官方標示 2.5 倍 credits） | 文件一致性測試（同上） |

未變：`engine/workers.py` Codex worker argv 維持 `-a never`（0.153.3 global help 仍列出 `--ask-for-approval never`；binary 內另有「requirements 唔容許時 never 不可用」嘅訊息，屬 managed requirements 情況）；native 行為仍然 NOT_RUN，要喺 E 步實測。`engine/core.py`、`gates.py`、`catalogue.py`、`workers.py`、`workflow.py` 本輪冇改。

## 3.0.4（2026-09-05）— Codex 覆核第四輪（R3-01）修正版

來源：Codex 對 3.0.3 嘅覆核（R2-01、R2-02 已關閉；剩 R3-01 P2）。同前幾輪一樣先重現、寫失敗測試、再修正；覆蓋於 `tests/test_fix_rereview.py` 新增 `R301DestinationPreflight`（6 個），並以 Codex 保存嘅 3.0.3 快照確認新測試喺舊版會失敗。registry、skills、docs CSV 仍係原 bytes。

| ID | 原問題 | 修正 | 覆蓋測試 |
|---|---|---|---|
| R3-01 P2 | `plan_sync` 只喺目標係目錄先驗證內容；目標或父路徑位置係普通檔案時預檢照過，去到 mkdir 先 `FileExistsError`，`activate_core` 已寫入前 14 個 skills（Claude 同 mirror 兩邊都重現）；新建 mirror 嘅父路徑 junction 亦只喺 `Managed.put` 先被擋，Claude 副本已寫 | `Managed.plan_path`：目標同每一層祖先必須不存在或係真正目錄，普通檔案或 link 即 GateError；`plan_sync` 先行 `plan_path`；`plan_skill` 對未存在嘅 mirror 一樣走 `plan_path`；`Managed.put` 加「父路徑係檔案」guard（GateError，唔再係 traceback）；bootstrap preflight 新增 `file-in-path` conflict（apply 乜都唔寫） | `R301DestinationPreflight`：目標本身／父目錄位置係檔案，喺 Claude 同 Codex 兩邊、全套啟用最後一項，`activate_core` 零寫入、無 journal、無 activation record，移走後完整啟用；新 mirror 父路徑 junction 零寫入、outside 保持空；bootstrap preview 報 `file-in-path`；`promote` 目標被檔案佔用時零寫入 |
| 加固 | `core.is_link` 以 reparse attribute 判斷會將 OneDrive 之類 cloud placeholder 誤認為 link | 只認 `IO_REPARSE_TAG_MOUNT_POINT`（junction）同 `IO_REPARSE_TAG_SYMLINK` 兩個 tag | `test_is_link_only_for_junction_and_symlink_reparse_tags` |

## 3.0.3（2026-09-05）— Codex 覆核第三輪（R2-01、R2-02）修正版

來源：Codex 對 3.0.2 嘅覆核（結論 NO-GO；R02／R04／R05 已關閉，R01 仍有繞過路徑，R03 失敗路徑有狀態不一致）。同前兩輪一樣先重現、寫失敗測試、再修正；覆蓋於 `tests/test_fix_rereview.py` 新增 6 個（R201／R202 class），並以 Codex 保存嘅 3.0.2 快照確認呢啲測試喺舊版會失敗（見 r3 報告）。registry、skills、docs CSV 仍係原 bytes。

| ID | 原問題 | 修正 | 覆蓋測試 |
|---|---|---|---|
| R2-01 P1 | `kit_files` 排除所有 `__pycache__` 路徑，但 skill 複製端（`skill_files`、`stage_custom` 嘅 copytree）唔排除，`skills/<id>/__pycache__/x` 可以避過 attestation 進入 `~/.claude/skills`、`~/.agents/skills` 同 catalog | `kit_files` 對 `skills/**` 唔再過濾任何檔案，校驗集＝部署集；`package-manifest` 永遠唔 attest bytecode cache，所以 skills 下嘅 `__pycache__` 檔案一律 `unattested-skill-file` 拒絕，直至移除。engine／config／tests／examples 嘅 `__pycache__` 維持「唔係 kit 檔案、唔部署」 | `R201PycacheBypass`（3）：pycache 檔案被拒且四個位置零部署；engine cache 唔算 kit 檔案；真實 kit 嘅部署集等於校驗集 |
| R2-02 P2 | `remove_stale` 邊驗證邊刪：排序較前嘅舊檔已刪，遇到排序較後嘅外來檔案先拋錯，journal 未更新，Claude／Codex 兩邊不一致（`activate_core` 可重現） | `Managed.plan_sync`／`sync`：先驗證整個目標目錄（extras 必須 owned 且未改、kept 必須 new／unchanged／update、樹內同上層無 link），再刪除（每刪一檔即寫 journal）再 put；`copy_skill`、`expose_codex` 用 `sync`；`activate_core` 先對 15 個目標同 mirror 全部 plan 先執行；`promote` 喺 demotion 前先 plan requested | `R202AtomicSync`（3）：copy_skill／activate_core／promote 遇外來檔案時檔案、journal、`activated-core.json`／`PROMOTED.json` 全部原封不動；移除外來檔案後升級成功 |

## 3.0.2（2026-09-05）— Codex 覆核第二輪（R01–R05）修正版

來源：Codex 對 3.0.1 嘅獨立覆核（結論 NO-GO；R01–R05，另加三項證據校正）。同上一輪一樣先重現、寫失敗測試、再修正；全部覆蓋於 `tests/test_fix_rereview.py`（17 個）。`config/registry.json`、`skills/**`、docs CSV 仍然係原 bytes；冇恢復舊版 controllers。

| ID | 原問題 | 修正 | 覆蓋測試 |
|---|---|---|---|
| R01 P1 | 未列入 SHA256SUMS 嘅 skill 檔案照樣安裝到 `~/.claude/skills`、`~/.agents/skills` 同 catalog；只有 kit 副本排除 | bootstrap preflight 對照 SHA256SUMS：`skills/**` 有未列入檔案→`unattested-skill-file` conflict；任何將會部署嘅檔案 bytes 同 checksum 行不符→`checksum-mismatch` conflict；兩者都令 `apply` 乜都唔寫。engine／config／tests／examples 未列入檔案維持 3.0.1 政策（點名、唔部署） | `R01UnattestedSkillFiles`（3） |
| R02 P2 | `inspect-worker` CLI 對被改嘅投放檔案回 DIFF_SCOPE_PASS | 新 `workers.inspect_worker`：scope 檢查＋`projection_check`＋projection record 一致性（bundle digest、worker id、worktree）；record 不符即豁免全部失效並記 violation；CLI exit 1 | `R02InspectWorkerEntry`（3）；原 wiring test 更新為 fail-closed 預期 |
| R03 P2 | 新審核版本刪除嘅檔案仍留喺啟用副本，`installed_hash` 記錄混合 tree | `Managed.remove_stale`：只移除 journal 記錄且未改過嘅舊檔，其他一律拒絕；`copy_skill`／`expose_codex` 同步後要求 installed == source hash（fail closed）；bootstrap 升級對 global control skills 同 Codex mirror 做同樣處理，preview 新增 `will_remove`；非 journal 檔案→`unmanaged-extra` conflict | `R03SupersededResources`（4） |
| R04 P1 | Windows 大小寫變化（`.CLAUDE/`）避過 protected 檢查 | 以 git `core.ignorecase` 判斷 checkout 係咪大小寫不敏感，係就將 protected／allowed／projected 同 git 路徑 casefold 比對（`allowed_change(..., ignorecase)`、`ignored_protected`） | `R04CaseInsensitiveCheckout`（3） |
| R05 P1 | `Path.is_junction` 只有 3.12+ 先有，3.11 上 junction guard 放行 | `core.is_link`：symlink 或 `os.lstat` reparse-point attribute（3.11 可用）；`Managed.put`／`status`／preflight／`contained`／`tree_hash`／worker junction 檢查全部共用；3.11 venv 全套實測見 evidence | `R05LinkGuardsWithoutIsJunction`（4） |

證據校正：A03 反例改用實際存在嘅 worker id `one`，並斷言拒絕原因係 promotion guard、冇 worktree 或 branch 留低；Codex CLI 0.153.3 實際位於 `C:/Users/phili/AppData/Local/OpenAI/Codex/bin/<hash>/codex.exe`（PATH 入面嘅 `Codex/bin` 係失效 link），唔係「未安裝」；檔案數一律以 manifest 為準。F10 維持「保留原行為／待需求確認」，唔當已解決。

開發注意：改完任何套件檔案要先跑 `python workflow.py package-manifest --version X`，bootstrap 相關測試先會通過（preflight 會以 `checksum-mismatch` 拒絕未 attested 嘅 tree）。

## 3.0.1（2026-09-05）— Codex audit 修正版

來源：Codex 獨立 audit `CODEX-WORKFLOW-AUDIT-2026-09-05.md`（F01–F11，另加「其他落地事項」O1–O3）。每項先由獨立 agent 讀碼並重現，再由 skeptic 嘗試反駁，先落修正；全部以 TDD 加回歸測試，每項嘅覆蓋測試列於下表。冇新增能力：`config/registry.json`（含 94 項分類同 `version` 欄）、skill matrix、`skills/**` 同 upstream SKILL.md bytes 完全冇改；冇恢復任何舊版 controllers。

| ID | 原問題 | 修正 | 覆蓋測試 |
|---|---|---|---|
| F01 | Windows 預設 cp1252 令 `verify-package` 讀錯 `00-開始.md`、bootstrap 讀 template 時 `UnicodeDecodeError`、8 個 tests error；git 輸出、stdout JSON 同用戶 `.gitignore` 亦經 locale codec | kit 自有文字 I/O 全部明確 UTF-8：`core.read_text`（utf-8-sig）、`run()` 以 utf-8/surrogateescape 解碼 subprocess、SHA256SUMS 用 utf-8、templates 經 `read_text`、copy-check utf-8-sig、`workflow.py` main() 將 stdout/stderr reconfigure 為 utf-8；`init` 以 bytes append 用戶 `.gitignore`（保留原 bytes 同行尾） | `tests/test_encoding.py`（5 個，全部用 child interpreter `-X utf8=0` 驅動，永不 skip） |
| F02 | `draft` 硬編碼 `single-primary-dispatch`，`--platform` 預設 claude，唔讀 SETUP-STATE | `install.draft_bundle(repo, platform=None, mode=None)` 讀 `.ai/SETUP-STATE.json`；`--platform` 無 default，新增 `--mode`，明確 override 唔會寫返；未 init 或 subdirectory `--repo` 拒絕 | `tests/test_fix_install.py::DraftCases` |
| F03 | 文件叫人放 bundle 落 `.ai/discovery-bundle.json`（untracked），prepare/dispatch 因 checkout dirty 永遠 block；commit bundle 又令 HEAD 移位 receipt 失效 | 文件改用 git-ignored `.ai/local/`；`draft` 拒絕 repo 內非 git-ignored（含已 tracked）嘅 destination；`dispatch` preview 同樣要求 clean primary（preview 唔再假裝可執行）；`core.clean()` 同 approve/authorize gate 不變 | `DraftCases`（relative/tracked/documented/existing path）、`tests/test_fix_workers.py::DispatchPreview` |
| F04 | promote 後 SETUP-STATE 仍係 discovery、write_owner null，CURRENT-STATE 叫人 draft discovery，新 session 無 active contract 入口 | `promote` 寫完整 `.ai/local/PROMOTED.json`（schema 1：bundle_digest、原樣 bundle、phase、mode、base_sha、write_owner、active_ids、records、not_materialised、reload_required、promoted_at），tracked 檔案不動、HEAD 不動、receipt 仍有效；init 嘅 CURRENT-STATE `next` 改為 phase-neutral；`templates/PROJECT-AGENTS.md` 明確讀取次序（SETUP-STATE → PROMOTED.json → CURRENT-STATE）及 HEAD≠base_sha 規則 | `tests/test_fix_install.py::PromoteCases` |
| F05 | worker worktree 由 git baseline 建立，git-ignored 嘅 project skills 唔存在；prompt 冇 phase／selections；dispatch 甚至唔要求已 promote | `workers.projection_preflight`（worktree 建立前：PROMOTED digest、record set、parent tree_hash 核對）；`project_skills` 投射 hash 核實嘅真實副本入 `.claude/skills/<id>` 同 `.agents/skills/<id>`；projection record `.ai/local/worker-runs/<id>.projection.json`；`projection_check` 於 dispatch 後及 `acceptance --worker`（TAMPERED→BLOCKED）；prompt 加 phase、bundle_digest、active_selections、projected_inputs | `tests/test_fix_workers.py::Projection`、`AcceptanceProjection`、`DispatchExecute` |
| F06 | `changed()` 用 `--exclude-standard`，protected pattern 下嘅 git-ignored 檔案（kit 自己 ignore 嘅 `.ai/local/`、`.claude/skills/` 等）完全睇唔到，回 DIFF_SCOPE_PASS | `ignored_protected()`：`git ls-files --others --ignored --exclude-standard --directory -z` 以 directory 粒度、static prefix 比對（唔會因 `[slug]`／nested repo 拋錯）；projected inputs 豁免（改由 hash 核實）；symlink／junction 標記唔遍歷；`inspect(..., projected=())` 回傳有界 `ignored_protected`；`.git/**` 仍在 postcheck 以外（已註明） | `tests/test_fix_workers.py::IgnoredProtected` |
| F07 | `usable()` 唔比對 staged repo/commit 同當前 registry pin，pin 改咗舊 stage 照可啟用 | 非 `PACKAGE_SOURCE` 記錄一律要求 row repo/commit == registry pin（fail-closed）；pin 改變而 stage 未被改過會自動放到一邊並重新 stage 為 PENDING（舊 curator report 因 hash 不符失效）；改過嘅 stage 仍以 drift 拒絕；`index` 顯示 `PIN_DRIFT`；rmtree 失敗轉為 GateError 指明路徑 | `tests/test_fix_catalogue_gates.py::CatalogueFixes`（含 CLI `activate-core` 同 `promote` 被 block） |
| F08 | review_signals 只計六種副檔名，`helper.cmd`、`references/*.md`、binary 等唔喺清單，SKILL.md-only report 都算 REVIEWED | `review_signals` = staged folder 內每一個檔案（POSIX 路徑，排除 installer 加入嘅 `_UPSTREAM_LICENSES/`）；`review-source` 要求 `read_files` 集合完全等於 manifest（列出 missing／unknown；非字串、`\` 路徑拒絕）；upstream 自帶 `_UPSTREAM_LICENSES` 拒絕 staging；`external_references`（`../` 提示）記錄於 row，資訊性 | `CatalogueFixes` |
| F09 | tool-profile selection 可通過 validate 同 promote，但 promotion 靜默回 `[]`，容易被當成「已備妥」 | `validate` 綁定 tier 同 operation（project-tool-profile ⇔ `tool-profile`）；`promote` 回傳 `{"status":"PROMOTED","records","not_materialised","reload_required"}`，非 project-tier 嘅 active id 逐一記入 `not_materialised`（status `NOT_MATERIALISED`），永唔算 pass | `tests/test_fix_catalogue_gates.py::GateFixes`、`PromoteCases` |
| F10 | `web-quality-audit` 嘅 dependencies 令 router 單獨選擇即 block，一次只報一個缺少 id | Owner 決定：registry 依賴語義不變（hard dependency 保留，唔靜默加 leaf）；`validate` 一次過列出全部缺少 id（`missing approved dependencies for <id>: a, b, c`）；`03-PROJECT.md` 說明 router 同 leaf 嘅選法 | `GateFixes` |
| F11 | preview 只列 3 條路徑；apply 遇 unmanaged `~/.codex/AGENTS.md` 先寫咗 45 個檔案先停 | `Managed.status` 純分類器、`planned_writes` 單一計劃來源、`preflight` 逐路徑分類（unmanaged-exists、user-modified、symlink、symlink-parent、unexpected-link、mirror-drift、custom-catalog-drift、missing-checksum-manifest）；preview 回 `will_write`／`unchanged`／`conflicts`（附 hint）／`requires`／`unlisted`；有任何 conflict `apply` 即拒絕，乜都唔寫 | `tests/test_fix_install.py::BootstrapCases` |
| O1 | 部署副本 `~/.ai-dev-workflow/kit` 無 SHA256SUMS，`verify-package` 必 fail；冇記錄用邊個 interpreter | bootstrap 寫 `kit/SHA256SUMS`（只含實際部署檔案嘅原 checksum 行）同 `bootstrap.json` 嘅 `kit`（source_root、version、interpreter、python、files、checksums_listed、unlisted）；未列入 SHA256SUMS 嘅檔案點名且唔部署；`doctor` 加 `kit`／`kit_verification`（失敗原文 BLOCKED）；`GLOBAL-AGENTS.md` 指明用 `kit.interpreter` | `BootstrapCases` |
| O2 | 八個 adapter 全部硬編碼 effort medium，同文件「review = Sol high」不符 | `config/roles.json` 每個 role 加 `effort.{claude,codex,cursor}`；bootstrap preflight 對照 `account-plan.json` `models[].efforts`；只按文件所述設 high（independent-reviewer、architecture-advisor 嘅 codex），其餘 medium，Cursor 跟 Claude | `BootstrapCases` |
| O3 | Claude headless writer 用 `--permission-mode default`，`-p` 無人答 prompt 時 Edit/Write 會被拒 | writer argv 改 `acceptEdits`（非 bypass；reader 維持 `plan`；無 `--allowedTools`）；dispatch 盡力解析 native JSON 嘅 `permission_denials`，非空即 BLOCKED；`02-NATIVE-VERIFY.md` 列出 literal argv 同四步實測 | `tests/test_fix_workers.py::NativeArgv`、`PermissionDenials` |

### Owner 決定（可逆）

- **F10**：唔改 registry 依賴語義，只改錯誤訊息同文件。如日後決定 router 可以單獨批准，屬另一次明確決定。
- **O2**：只將文件明確要求嘅兩個 codex effort 設為 high；design-director、release-verifier 維持 medium。
- **F03**：可執行 bundle、receipt、worker log 一律 machine-local（`.ai/local/`）；持久決定另行 commit。

### 發佈機制

- 新增 `python workflow.py package-manifest [--version X]`：喺來源 tree 重新產生 `PACKAGE-MANIFEST.json`（先）同 `SHA256SUMS`（後，含 manifest）；只用於發佈，唔可以喺部署副本上跑。
- 套件版本由 `PACKAGE-MANIFEST.json` 嘅 `version` 派生（SETUP-STATE `version`、custom catalog commit tag `package-<version>`、bootstrap `kit.version`）。
- `evidence/` 全部由本機實際 unittest 輸出重新產生（環境、數量、skip 逐項記錄）；skipped 測試只會報 skipped。

### 本階段未完成／已知限制

- 62 個普通 upstream skills 仍未 fetch／curator review：`SOURCES_REVIEWED` 未達成。
- 三平台 native 驗收（Claude／Codex／Cursor）`NOT_RUN`；本階段只修套件，未部署到全域環境。
- 本機測試環境係 Windows 11；Linux／macOS 未為 3.0.1 重跑。`test_symlink_escape_rejected` 喺無 symlink 權限嘅主機 skipped（不算通過）。
- Codex CLI 未安裝於此機；`dispatch --execute`／Codex 驗收留待 CLI 就緒。
- postcheck 不列舉 `.git/**`；`external_references` 只係 heuristic 提示；`tree_hash` 會 hash 穿 projected tree 內較深嘅 junction（projected root 嘅 junction 會被拒）；OneDrive 只讀屬性令 superseded stage 清理失敗時需手動移除（GateError 已指明路徑）。
