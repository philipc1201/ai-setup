# Fable 5.1 獨立 workflow review 原評

2026-09-20，現有Claude Max訂閱；CLI指定Fable5.1/max，canonical model回報claude-fable-5-1。以下回覆原文未改。它係只讀來源review，唔係部署指令或行為實測。

**先留意核對結果：** 第5點catalog review欄為null源於主agent交接摘要投影錯誤，唔代表原本catalog全鎖死；原檔與activate preview已確認PASS。未附入包嘅三個維護檔在source均存在；OneDrive當前路徑preview成功；Cursor readonly及Antigravity GEMINI路徑已有官方文件支持。其餘採納／不採納原因見[主審報告第7節](../WORKFLOW-REVIEW-2026-09-20.md)。原評嘅「零風險修正」及固定三次失敗規則不視為已批准政策。

---

我已按 REVIEW-REQUEST.md 同 OFFICIAL-NOTES.md 定義嘅範圍，讀晒 package 內嘅 templates、config、docs、catalog summary、十份 SKILL.md 連相關支援檔、六個 role 檔同四個維護程式。以下係獨立審查，全部屬建議，唔係部署授權。上一位負責 reset 嘅 assistant 下文叫 lead。標記方法：**事實** 係我喺 package 直接核對到嘅內容，**判斷** 係我嘅評估，**未測** 係要本機驗證先算數嘅建議。

## 一、總體判斷同最有根據嘅問題

**總體判斷。** Lead 話搵到強制批准、commit、刪碼重寫、重複測試、觸發過闊五類問題。我逐份核對，全部喺原文搵到，行號見第二節個表。所以「有冇搵到真問題」嘅答案係：來源文本層面有，行為層面未證明。Package 內冇任何一次 skill 實際干擾工作嘅紀錄。WORKFLOW-PLAN.md:176 自己都寫明呢個係「來源條款審查，並非所有方法已比較行為」。SKILL-PLACEMENT.md:13 嘅 JSON 小試係單一場景，冇對照組。我嘅判斷係：降級係合理預防，唔係已證明嘅修正。「淨係一個 global」呢個數字冇比較支持，但「九個全部還原」同樣冇證據支持。工作約定 GLOBAL-AGENTS.md:8 已經寫明已批准範圍等於滿足 skill 內部程序批准，理論上已中和咗 HARD-GATE 類條款。但 skill 原文用全大寫 MUST 同 HARD-GATE 寫，運行時邊個贏係模型相關，package 冇測過。呢一點係最值得先測嘅嘢。

**兩個補充判斷。** 第一，context 成本唔係降級嘅有力理由：PLUGIN-SCOPE.md:3 同 REVIEW-REQUEST.md:24 顯示 Codex 列表由 33 項變 24 項，系統同 plugin skill 一直係 23 項，個人方法只係少數，而 OFFICIAL-NOTES.md:6 亦話列表成本唔等於載入全文。真正嘅理由係行為衝突，而行為衝突未測。第二，退役有 exact backup，見 deploy.py:80-87 同 transaction.py，還原只係改 policy 再 apply。決定成本低，所以應該用測試而唔係辯論嚟決定。對 Philip 嘅實際工作，比「九個 skill 去留」更大嘅問題係 catalog 嘅按需路徑實際上行唔通，見下面第 5 點。

**最有根據嘅問題：**

1. **grilling 本身都有 lead 批評其他 skill 嘅特徵，而且冇設 explicit-only 控制。** 事實：`skills/grilling/SKILL.md:3` 嘅觸發條件包括「user wants to stress-test their thinking」，唔限於 grill 字眼。`skills/grilling/SKILL.md:26` 要求 agent 派 sub-agent 搵事實。`skills/grilling/SKILL.md:28` 要求用戶確認先可以行動，即係一個批准閘。`skills/grilling/agents/openai.yaml:1-3` 只有 interface 欄位，冇 OFFICIAL-NOTES.md:5 提到嘅 allow_implicit_invocation 設定。`source/config/native-policy.json:19` 將 grill-me 呢個 manual entrypoint 退役，但保留自動觸發嘅 grilling engine。判斷：呢個安排同「明確要求先用」嘅意圖相反。grill-me 原文唔喺 package，我評唔到佢。

2. **幾份 skill 之間有硬依賴，唔可以逐份單獨還原。** 事實：`skills/writing-plans/SKILL.md:61`、`:166`、`:170` 要求必須用 subagent-driven-development 或 executing-plans，兩者喺 `source/config/native-policy.json:17` 同 `:20` 已退役，亦唔喺十份之內。`skills/systematic-debugging/SKILL.md:177` 同 `:189` 用 superpowers namespace 引用 TDD 同 verification，而 `source/native/deploy.py:210` 已停用 superpowers plugin，個人安裝版冇呢個 namespace。`skills/brainstorming/SKILL.md:103` 同 `:230` 規定終點必須 invoke writing-plans。

3. **brainstorming 唔係純方法 skill，係帶本機 server 同外連嘅工具型 skill。** 事實：`skills/brainstorming/scripts/server.cjs:99-102` 開本機 HTTP 同 WebSocket。`skills/brainstorming/visual-companion.md:95-102` 容許綁 0.0.0.0。`server.cjs:106` 同 `:247-249` 未設 telemetry 停用時，瀏覽器會向 primeradiant.com 載入品牌圖。`skills/brainstorming/scripts/start-server.sh:117-121` 會喺 project 目錄寫 .superpowers 資料夾。`start-server.sh:102-107` 同 `:165-167` 喺 Windows 下強制 foreground 並需要 Git Bash。GLOBAL-AGENTS.md:26 明言 metadata 唔授權 script 同 network。判斷：review-request 要求分開個人方法同工具型 skill，呢份要當工具型處理。

4. **grilling 同 brainstorming 嘅提問方式互相矛盾。** 事實：`skills/grilling/SKILL.md:8` 同 `:24` 要求一輪問晒成個 frontier。`skills/brainstorming/SKILL.md:89`、`:97`、`:171` 要求每個 message 只問一條。判斷：兩者同時 global 嘅話，新項目討論一定撞。

5. **Catalog 嘅按需啟用被自己嘅安全門檻鎖住，而且好多 entry 冇本機內容。** 事實：`catalog-summary.json` 全部 entry 嘅 review_status 同 license_verified 都係 null，包括 grilling 自己，見 `catalog-summary.json:974-991`。`source/native/deploy.py:62-77` 嘅 checked_catalog 要求 identity VERIFIED、scripts_review REVIEWED、license 已認、40 位 commit 同 review_evidence hash 先准 activate。`deploy.py:189-190` 對 global method 同樣要求。未知：如果 summary 準確，activate 對全部 entry 都會 REFUSED，連 grilling 嘅 reset 都過唔到，但 acceptance 話 grilling 已成功部署，所以我傾向認為 summary 係唔完整嘅投影。要本機睇 catalog-state.json 先分得清。事實：另外有 50 條 tree_hash 係 null，即本機連 SKILL.md 都冇。當中部分係 project preset 或 profile 本來就冇 source，但亦包括 ml4t 三項、last30days、remotion-best-practices、typesafe-ai、playwright-cli 呢啲 upstream 候選。判斷：對 Philip 嘅 trading 研究、趨勢研究同剪片，呢啲只係書籤，唔係能力。相反，dev 同 marketing 類有本機內容嘅 entry 係可以經 CATALOG-INDEX 嘅路徑直接讀嘅，見 `deploy.py:133`。

6. **「dormant 可唔可以讀完照用」兩份文件講法唔一致。** 事實：GLOBAL-AGENTS.md:28 話 dormant 方法係「for deliberate task-specific use」。PROJECT-AGENTS.md:9 話「Dormant catalog entries are not active instructions」。判斷：agent 遇到時唔知可唔可以直接讀 catalog 嘅 SKILL.md 再按方法做，呢個直接影響第 5 點嘅實用性。

7. **維護程式三個細節。** 事實：`source/native/deploy.py:127` 同 `:150` 用 retire_global 前六個位置嚟判斷 legacy controller，重排 list 會靜默錯分類。事實：`source/native/transaction.py:42` 拒絕 reparse point 路徑，而 `catalog-summary.json:1701` 顯示 Philip 有 repo 放喺 OneDrive。未測：OneDrive Files On-Demand 用 reparse point，activate 指向 OneDrive repo 有機會被拒。未知：`source/workflow.py:10` import native 嘅 VERSION，但 package 冇 native/__init__.py。`workflow.py:58` 要 PACKAGE-MANIFEST.json，`deploy.py:120` 要 config/registry.json，三樣都唔喺 package。

8. **HANDOFF.md 缺一行授權範圍。** 事實：GLOBAL-AGENTS.md:33 要求跨 provider 交客戶資料要 scope-specific 授權。`source/templates/CURRENT.md:10` 有呢行，`source/templates/HANDOFF.md:1-13` 冇。

9. **Catalog 數目核對。** 事實：catalog-summary.json 有 121 個 id，tier 分佈係 1 個 global-method、4 個 prohibited、116 個 catalog，116 入面有 6 個 custom-control-skill。同 WORKFLOW-COLLAB-ACCEPTANCE.md:7 講嘅 1／110／6／4 一致。

## 二、十份 skill 同整體 workflow 嘅建議

**十份 skill 建議矩陣。** 「衝突」欄係事實同行號，「建議」同「信心」係判斷，「需要證明」係未測。行號冇寫檔名嘅，指該 skill 自己嘅 SKILL.md。

| Skill | 具體強項 | 同 Philip 要求嘅衝突 | 依賴 | 建議放置 | 信心 | 需要證明 |
|---|---|---|---|---|---|---|
| grilling | frontier 分輪。每題附建議答案。事實由 agent 自查。尊重已定決定 | `:3` 觸發偏闊。`:26` 內置派 sub-agent。`:28` 確認閘 | 無 | 保留 global，改 explicit 或 user-invocable-only。補 openai.yaml policy。重評 grill-me | 保留高，控制方式中 | 本機驗 Claude skillOverrides 同 Codex allow_implicit_invocation 喺已裝版本嘅支援。做正負觸發測試 |
| brainstorming | spike／bounded／architectural 分類。兩三個方案帶推薦。YAGNI。design for isolation | `:14-20`、`:54-61`、`:91` 每件事都要批准，直接撞 GLOBAL-AGENTS.md:8。`:100`、`:209` commit spec。`:171` 一次一問。visual companion 有 server 同外連 | writing-plans。elements-of-style `:208`。node。bash | dormant catalog。分類 heuristic 已大致喺 WORKFLOW-PLAN.md 第 2 節 | 高 | 如想還原，先測 HARD-GATE 會唔會壓過約定 :8 |
| writing-plans | 任務界線。interface 欄。no placeholder 檢查。self-review | `:10`、`:52`、`:123-128` 每步 commit。`:61`、`:166`、`:170` 必須用已退役 sub-skill。`:47` 兩至五分鐘步驟。`:18` docs/superpowers 路徑。Philip 用 native plan mode | using-git-worktrees。subagent-driven-development。executing-plans | dormant。大型 dev 項目要交 pw-worker 時可放 repo 改寫版。HANDOFF.md 已覆蓋輕量需要 | 高 | 一個真實多任務 dev 項目比較 HANDOFF 模板同完整 plan |
| systematic-debugging | 四階段。單一假設。三次失敗停手 `:191-212`。root-cause-tracing。condition-based-waiting | `:3` 「任何 bug」觸發太闊。`:14-20` 絕對禁令。`:172-177` 修 bug 前必須有 failing test。`:177`、`:189` namespace 斷。find-polluter.sh 假設 npm test。CREATION-LOG 同 test-pressure 檔會一齊裝 | TDD。verification | 候選 global explicit-only。或 dormant，並將「三次失敗就停」抽入約定 :35。唔好 auto | 中 | 重要 debug 任務 A/B：約定 :35 單句對比明確 invoke |
| test-driven-development | red-green 驗證。writing-good-tests.md 質素高 | `:35-45`、`:244`、`:296` 刪碼重寫。`:24-28`、`:320` 例外要問人。`:18-22` 連 refactoring 同 config 都要 TDD，同約定 :35 「where applicable」相反。媒體、內容、研究工作唔適用 | 無 | repo 放置，只喺有測試套件同 Philip 明確想 TDD 嘅項目。writing-good-tests.md 可作 repo reference。永不 global auto | 高 | 唔需要額外證明。project AGENTS.md 註明 testing strategy 即可 |
| verification-before-completion | claim 對應 evidence 表 `:40-48`。派工結果要查 VCS diff `:100-103`。短 | `:20` 「呢個 message 冇跑就唔可以 claim」撞約定 :37。`:53`、`:109-120` 監控任何滿意字眼。`:84` revert 再跑儀式 | 無 | 改寫吸收：將 `:40-48` 表抽四五行入 GLOBAL-AGENTS.md。本體 dormant 或 explicit-only | 中高 | 抽入後用一次完成報告檢查 agent 有冇按表列證據 |
| requesting-code-review | reviewer 唔攞 session history `:8`、`:80`。code-reviewer.md 嘅嚴重程度分級輸出 | `:14-17` 每 task 強制 review。`:27-30` 要 git SHA。code-reviewer.md:35 建議開 /tmp worktree。同 pw-reviewer 重疊 | git。general-purpose subagent | dormant。將 code-reviewer.md:89-118 輸出格式 port 入 pw-reviewer instructions，即 deploy.py:100-106 | 高 | 下次 pw-reviewer 真實運行時檢查輸出有冇分級同 file:line |
| receiving-code-review | 先核實再實作。YAGNI grep。技術性 push back。同約定 :35 一致 | `:43-48` 有一項唔明就全停。`:29-33`、`:139-148` 禁止致謝等風格規則對 Philip 冇意義。`:205` GitHub 專用 | 無 | dormant。觸發窄、害處低，邊際價值亦低 | 中 | 唔值得單獨測 |
| dispatching-parallel-agents | 一域一 agent。自足 prompt。回收後查衝突。同約定 :19-22 一致 | `:70-74`、`:149-152` 例子係三個 writer 同一 checkout 並行改 code，冇要求隔離，撞約定 :21。`:165` 全套重跑 | 無 | dormant。約定派工段已覆蓋 | 中高 | 無需 |
| using-git-worktrees | Step 0 偵測已隔離。優先 native worktree tool `:51-57`。.gitignore 檢查 | `:41-45` 問 consent。`:86` 自動 commit .gitignore，撞約定 :34。`:100`、`:155` sandbox 失敗就改回共用目錄，撞約定 :21。`:106-119` 自動 npm 或 pip install。`:121-131` 自動跑全套 test。媒體資料夾無意義 | git。package managers | repo 放置，限 git-based dev repo，或 dormant。永不 global | 高 | 真實並行 writer 任務比較 native worktree tool 同呢份 skill |

**整體 workflow 保留／改／測矩陣。**

| 範疇 | 保留 | 改 | 測 |
|---|---|---|---|
| 共同約定 GLOBAL-AGENTS.md | 結構同 :8、:34、:37 | 補一句統一 :28 同 PROJECT-AGENTS.md:9：lead 可讀 catalog SKILL.md 並按方法做，script 另審。補 evidence 表四行。補「三次修唔好就停同傾」 | HARD-GATE 對比約定 :8 嘅運行時優先次序 |
| 原生 adapter | CLAUDE-ADDENDUM.md 全部 | 無 | Cursor role 檔嘅 readonly 欄位係咪真實 frontmatter。deploy.py:186 寫嘅 .gemini/GEMINI.md 係咪 Antigravity 真正讀嘅路徑 |
| 角色、model、effort | worker medium。reviewer high。Claude reviewer inherit | pw-reviewer instructions 加輸出格式 | Codex pw-worker adapter 真正 invoke 一次，WORKFLOW-COLLAB-ACCEPTANCE.md:37 承認未做 |
| 派工同 ownership | 全部 | HANDOFF.md 加「資料分享授權範圍」一行 | GED 真實切片派工一次 |
| 跨平台 | 有界只讀 review 模式 | 無 | 唔需要新測 |
| Catalog | CATALOG-INDEX 同 pin 制度 | 分清「讀取」同「安裝」兩條路。為剪片、SEO、social、trading 各揀一至兩條做完整 source review 並落本機 | activate preview 對 OneDrive repo |
| 維護 kit | preview、apply、rollback、doctor、activate。冇 daily command 同中央 orchestrator，native-policy.json:128 | deploy.py:127 同 :150 改用明確 list。verify-package 視乎 PACKAGE-MANIFEST 有冇維護 | 無新測。doctor rerun 0 drift 已做 |
| Memory 同 checkpoint | CURRENT.md 單一 checkpoint | 無。但 deploy.py:209 係將 Codex memory 全關而唔係只關舊嘅，同 native-policy.json:68 字面唔同，Philip 要知 | Cursor memories 狀態，WORKFLOW-PLAN.md:267 承認未驗 |
| 批准摩擦 | 約定 :8 同 :34 | 無 | pw-worker permissionMode default 喺真實 repo 會唔會逐次彈 prompt |

## 三、分階段建議、已做檢查同未知

**分階段建議，全部未測：**

1. **唔郁現狀，先做三個零風險修正。** grilling 設 explicit-only。GLOBAL-AGENTS.md 補上面講嘅三句。HANDOFF.md 加一行。呢三樣唔改變任何 skill 數量。
2. **做最小代表評估。** 目的係分開四樣嘢：觸發質素、輸出質素、浪費流程、耗時。唔可以用之前嘅 acceptance 當生產力證明，WORKFLOW-COLLAB-ACCEPTANCE.md:46 自己都咁講。
3. **按結果決定 systematic-debugging 同 verification 係咪升 global explicit。** 唔設目標數量。
4. **Catalog 實用化。** GED 需要嘅兩三條先做完整審核落 repo。剪片同 trading 各補一條有本機內容嘅 entry。
5. **GED 真實切片做第一個單 agent baseline。** 記總耗時、介入次數、返工項。

**最小評估設計：**

| 項目 | 內容 |
|---|---|
| 任務 | 小 JSON 改動。有失敗測試嘅 bug fix。現有 repo 加小功能。繁中同英文文案改動，非 code。剪片資料夾出 cut list。grilling 正負觸發：「幫我 stress-test 呢個 plan」應觸發，「stress-test 個 landing page 負載」唔應觸發 |
| 條件 | A 現狀一個 global。B 九個 global auto。C 九個 global name-only 或 explicit，如平台支援 |
| 觸發質素 | 邊個 skill 被載入或引用，啱唔啱 |
| 輸出質素 | 交付物用事先寫好嘅 pass 或 fail rubric |
| 浪費流程 | 批准請求次數。未經要求嘅 commit 或檔案。重跑測試次數。多餘問題數 |
| 耗時 | turns 同 wall-clock |
| 限制 | 每格至少一次 fresh session。單次只能睇大差異。小 JSON 改動喺條件 A 已有結果可直接用 |

**已做嘅檢查。** 讀晒 REVIEW-REQUEST.md、OFFICIAL-NOTES.md、七份 templates、兩份 config、五份 docs、catalog-summary.json 全文、十份 SKILL.md、grilling 嘅 openai.yaml、brainstorming 嘅 visual-companion.md、spec reviewer prompt 同四個 scripts、writing-plans 嘅 plan reviewer prompt、systematic-debugging 嘅三份技術參考、find-polluter.sh、CREATION-LOG 同四份 test 檔、TDD 嘅 writing-good-tests.md、requesting-code-review 嘅 code-reviewer.md、六個 role 檔、四個維護 py、grilling 同 brainstorming 兩份 license。用 Grep 核對咗 superpowers namespace 依賴、catalog entry 數目同 tier 分佈、tree_hash 為 null 嘅數目、review 欄位有冇非 null 值、brainstorming scripts 嘅外連 URL。冇執行任何 script，冇上網，冇離開 package。

**未知同無法建立嘅嘢：**
- 官方文件我冇獨立 fetch，只能話 package 嘅講法同 OFFICIAL-NOTES.md 嘅摘要一致。skillOverrides、allow_implicit_invocation、skills.config enabled:false、effort frontmatter override 喺已安裝版本嘅實際行為要本機驗。
- HARD-GATE 同約定 :8 嘅運行時優先次序。
- catalog-state.json 入面 grilling 嘅 identity 同 scripts_review 值。
- grill-me 原文。
- Cursor readonly frontmatter 係咪有效。.gemini/GEMINI.md 係咪 Antigravity 讀嘅路徑。
- native/__init__.py、PACKAGE-MANIFEST.json、config/registry.json 唔喺 package，維護程式無法完整驗證。
- 九份 superpowers 系 skill 我只讀咗 brainstorming 嘅 license，其餘假設相同，未逐份讀。
- 所有 model ID 我冇核對。