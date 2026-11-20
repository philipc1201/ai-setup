> Historical v3 record. For current native-first operation read [WORKFLOW-GUIDE.md](WORKFLOW-GUIDE.md) and [RESET-STATUS.md](RESET-STATUS.md). Do not execute old bootstrap/promotion procedures.

# Source coverage — 2026-09-05

**誠實界線：本輪（2026-09-09）喺本機定位到用戶提供嘅System Card PDF，但仍未做逐頁分析，亦未引用其中表格/benchmark。** 檔案：`C:/Users/phili/Downloads/Claude Fable 5.pdf`，16,397,488 bytes，SHA-256 `b0d59edc7a60eef32a879c13d713cce60c3fefd7e6b5183afdc8b835af3c8c39`，mtime 2026-09-05T11:59:28。封面經 Claude 直接讀取核實為《System Card: Claude Fable 5.1 & Claude Mythos 5.1》（Anthropic，2026-09-01）——即係之前記錄「下載失敗」嗰份文件本身，Philip 唔需要再下載一次。只核實咗身分（封面頁），未讀全文；任何 benchmark、ranking 或數據保留結論仍然未有依據。原下載與 web fetch 失敗屬歷史事實，精確PDF網址保留在sources.json。Mythos 維持 disabled，定位到文件唔改變呢一點。

| 指定資料 | 本次取得程度 | 系統處理 |
|---|---|---|
| Astra model-data-and-training | exact path fetch失敗；官方deploymentsafety索引另有training/robustness文字 | 不把training/system card當權限配置；不推論model已安全到可授全權 |
| latest-model guide | direct page回傳較舊5.6；search索引有Astra版內容 | 明確記source差異；不將latest別名硬寫入production，live availability gate |
| Anthropic Fable/Mythos 5.1文章 | exact path未成功fetch；官方Fable頁有當前Fable5.1搜尋資料 | Fable candidate only；不能當本帳戶權利證明；Mythos disabled |
| Fable/Mythos 5.1 System Card PDF | 2026-09-09 喺本機定位到（見上方 SHA-256）；只核實封面身分，未讀全文/圖表 | 不做其中benchmark衍生ranking或數據保留承諾；要引用先另行逐頁閱讀 |

## 可用的官方補充

- https://support.claude.com/en/articles/15036540-use-the-claude-agent-sdk-with-your-claude-plan
  讀到June15 update：原計費/credit變更暫停，`claude -p`/SDK仍扣subscription allowance。下半篇舊credit表不是有效條款。
- https://help.openai.com/en/articles/9793128-about-chatgpt-pro-tiers
  Pro5x與Pro20x為不同usage tier；不沿用已過期promotion。
- https://cursor.com/docs/models-and-pricing
  Cursor原生與Other Models兩個pool；第三方模型扣Cursor自己的pool。
- https://cursor.com/docs/subagents
  Native .cursor/agents與Claude兼容路徑；不是只有Custom Modes。
- https://code.claude.com/docs/en/sub-agents
  Native tools/model/permission和project/user層。
- https://learn.chatgpt.com/docs/agent-configuration/subagents
  Codex standalone TOML agents。
- https://code.claude.com/docs/en/cli-reference
- https://learn.chatgpt.com/docs/non-interactive-mode
  CLI flags/permissions是候選配置，運行前再次用local --help確認。

## 2026-09-07補充（3.0.7 Cursor兩條line）

- https://cursor.com/docs/models 、 https://cursor.com/docs/models-and-pricing
  Cursor Models pool：Composer 2.5（$0.5/$0.2/$2.5每百萬token入/cache read/出）、Grok 4.6（$2/$0.5/$6）、Grok 4.6 Fast（$4/$1/$12）、Grok 4.5；「Significantly more included usage」。Other Models pool按model API價扣：Claude Sonnet 5（$2/$0.2/$10）、Claude Opus 5（$5/$0.5/$25）、Claude Fable 5.1（$10/$0.25/$50，Privacy Mode用戶要先批data retention）、GPT-5.6 Sol（$4/$0.4/$20）、GPT-5.6 Terra（$2/$0.2/$12）；Cursor列表冇GPT-6 Astra。Auto有Cost／Balance／Intelligence三個mode，按被route到嘅model list price計價。Cursor Token Rate $0.25/M只適用Teams／Enterprise（直接揀第三方model或Auto route到第三方都計；Grok／Composer豁免），唔適用Philip嘅Pro+（C7-01更正）。方案價：Pro $20/月、Pro Plus $60/月（同頁）。Pro+可以調Grok／Composer effort。兩頁只列display name，冇slug欄。
- https://cursor.com/docs/models/claude-fable-5-1
  「Automatic fallback to Opus」：「When a request trips one of those guardrails, Cursor routes it to Claude Opus automatically so your work continues without an error. You don't need to retry or switch models yourself.」；Privacy Mode要先批Data Retention Policy；建議high thinking。→ 3.0.8將Cursor上嘅Fable列入`cursor_routing.blocked_models`（R7-01）。Codex覆核報告該頁列Model ID `claude-fable-5-1`（Claude fetch只見display name）。
- https://cursor.com/docs/models/grok-4-6
  effort xhigh／high（預設）／medium／low；Cursor Models pool（individual同team plans）；冇自動替換條款；Fast變體另計價。Codex覆核報告該頁列Model ID `grok-4.6`。
- https://cursor.com/docs/models/claude-opus-5
  「Zero Data Retention compatible. Unlike Fable 5 and Fable 5.1, Opus 5 does not require Anthropic data-retention opt-in.」；冇自動替換條款；Fast變體id `claude-opus-5-fast`。
- https://cursor.com/docs/subagents
  `.cursor/agents/`同`~/.cursor/agents/`都支援（同名時project優先）；frontmatter `model:`接受`inherit`或具體id，方括號參數例如`claude-opus-5[effort=high]`、`composer-2.5[fast=false]`；`readonly`、`is_background`欄。2026-09-07再讀：「Cursor honors the model field in your subagent frontmatter unless」admin封鎖、legacy Max Mode、plan限制；「In these cases, Cursor falls back to a compatible model.」→ 驗收要記實際執行model（`record-binding --observed-model`）。
- https://cursor.com/pricing
  Individual分頁預設顯示$20並列Pro／Pro+／Ultra分頁，唔可以直接當Pro+價（C7-01更正：Pro $20、Pro Plus $60見models-and-pricing）；Pro+：「3x Pro limits on Agent」、「Generous limits for Grok」；included usage數字冇公開，用完可on-demand（billed in arrears）。
- https://cursor.com/docs/rules
  User Rules喺Customize → Rules，適用所有project；Cursor亦支援repo AGENTS.md。
- 本機Cursor 3.19.7 bundle（`resources/app/out`唯讀grep，2026-09-07）：見到slug `grok-4.6`、`grok-4.6-medium`、`grok-4.5`、`composer-2.5`、`composer-2.5-fast`、`claude-opus-5`、`claude-sonnet-5`；Fable只有Bedrock式`us.anthropic.claude-fable-5`，Cursor自己嘅Fable 5.1 slug要E步picker核實。
- vercel-labs/agent-skills（2026-09-06 GitHub API唯讀）：pin 063bee94仍係default branch HEAD，之後零commit，整個歷史冇LICENSE檔；兩個vercel id維持NOT_FETCHED，等上游加LICENSE，唔改pin。

## Github

Vercel鎖定commit063bee94c3f4df8453406c830b0a7df0f2860278中讀到：
`skills/react-best-practices/SKILL.md` → `name: vercel-react-best-practices`。
`skills/composition-patterns/SKILL.md` → `name: vercel-composition-patterns`（前輪同commit已讀）。

94項registry以先前matrix reconcile，但**未在此離線容器重新下載每個完整上游folder**。所以registry不宣稱all upstream verified；installer在用戶網絡按exact pin讀frontmatter/授權/resources，任何不吻合會block而不是改測試。

## 從guidance轉成工程而非過度推論

- 訓練數據/安全卡是能力與局限證據，不等於模型有工具權限或本帳戶有entitlement。
- 強模型仍需least privilege、外部副作用批准、可取消、可追蹤及source isolation。
- 只傳必要context，不批量把客戶機密/憑證送多個provider。
- 模型自我報告不當作執行/驗證證據；以exit status/diff/browser output和人類judgment分層。
- 只因“更強”不自動改每個route；同task/evidence比較。

## 2026-09-08補充（3.0.11 Cursor／Codex E步實測）

- https://cursor.com/dashboard/usage（Philip帳戶截圖，時間UTC）
  每個request一行：Type（Included）、Model label、Tokens、Cost。Label格式`[cursor-]<model id>-[thinking-]<effort>-<speed tier>`：實測見`cursor-grok-4.6-high-fast`、`cursor-grok-4.6-medium-fast`、`gpt-5.6-sol-high-fast`、`claude-opus-5-thinking-high-fast`；主chat揀Auto嗰啲行只顯示`auto`，冇model名。全部行Type=Included、Cost=Included（on-demand spending Disabled、Monthly Limit Disabled）。
- 四次effort probe（2026-09-08 01:55–01:57 UTC，project-level readonly subagent，fixture `~/.ai-dev-workflow/live-evidence/cursor-fixture-20260908-004053`）
  frontmatter `grok-4.6[effort=medium]`：picker Grok effort High→subagent行`high`，Medium→`medium`；slug `grok-4.6-medium`：Grok effort設定High→`high`，Medium→`medium`。R3／R4嘅主chat係Auto，Grok effort設定由High改Medium係Philip手動操作（Philip 2026-09-08 ~10:00 HKT確認；操作者陳述，唔係平台紀錄）。讀法（推論，由dashboard row加操作者確認支持，唔係Cursor文件證實）：Grok subagent實際effort跟picker對Cursor Grok 4.6嘅effort設定，suffix同slug都釘唔到；UI chip顯示設定字串（「Cursor Grok 4.6 Medium」／「grok-4.6-medium」）而非實際effort。呢四次probe只讀檔、報行數，prompt話明唔改，subagent冇發出任何寫入工具，所以只證明「冇改檔案、target.txt hash不變」，唔係平台拒寫嘅證據；平台拒寫嘅實測只有第一輪P1／P2（Grok，StrReplace被「You are in ask mode and cannot run non read-only tools」拒絕），P3／P4（Sol／Opus）冇發出寫入工具，未實測拒寫。Row同subagent嘅對應靠每run兩行、effort字眼同run分鐘，只適用於呢組已記錄嘅run，唔係一般驗收規則。→ 3.0.11 E-05；3.0.12更正（Codex R11-02）。
- https://cursor.com/docs/models/grok-4-6（2026-09-08再讀）
  「Grok 4.6 supports four effort levels: xhigh, high (default), medium, and low.」「Fast is the default speed tier on Pro and higher plans.」Standard $2/$6、Fast $4/$12每百萬token入/出。→ E-07。
- https://cursor.com/docs/cursor-router（2026-09-08）
  「Cursor Router is currently only available on Teams and Enterprise plans.」路由到嘅model預設隱藏，team admin可改為顯示（「Hidden is the default and recommended」）。
- https://cursor.com/help/models-and-usage/available-models（2026-09-08）
  「Cursor Router routes across these models: GPT-5.5, Claude Opus 5, Grok 4.5, Claude Fable 5.1」；個人plan嘅Auto模型範圍、Settings toggle會唔會約束Auto：頁面未講。→ Fable喺Cursor繼續blocked；主chat做kit工作唔用Auto。
- https://cursor.com/docs/subagents（2026-09-08再讀）
  `readonly: true`＝「restricted write permissions (no file edits, no state-changing shell commands)」；invoke方式：slash語法、自然語言「Use the X subagent to …」或自動delegation；文件冇講UI點顯示實際執行model。
- Cursor picker（2026-09-08截圖）：Auto、Cursor Grok 4.6 High Fast、Composer 2.5 Fast、Claude Opus 5 High Fast、GPT-5.6 Sol High Fast、Claude Fable 5.1 High、Claude Sonnet 5 High、Kimi K3 Max（display name加effort／Fast字眼，冇slug）。Fable 5.1同Kimi K3有offer，kit唔用。本機bundle grep：只有`grok-4.6`，冇`grok-4.6-fast`slug（有`composer-2.5-fast`）。
- Codex CLI 0.153.4（2026-09-08）：`codex -a never --search exec --sandbox read-only -m gpt-6-astra -c model_reasoning_effort="xhigh" --json -o <file> -`成功（3分鐘，804K input／6.8K output tokens）；`~/.codex/sessions/.../rollout-*.jsonl`嘅`session_meta`／`turn_context`記錄model `gpt-6-astra`、reasoning_effort `xhigh`、sandbox read-only、approval never（平台寫入，唔係model自報）；`codex login status`＝「Logged in using ChatGPT」。諮詢答案同run metadata：`~/.ai-dev-workflow/live-evidence/codex-consult-cursor-auto-2026-09-08/`。Codex config入面未登入嘅MCP server（Stripe、GitHub Copilot）會喺stderr報auth錯誤，唔影響exec。

## 2026-09-08補充（3.1.0 Cursor Auto-only，field review整合）

- 輸入：Philip交嚟嘅`PHILIP-FIELD-REVIEW-AND-CURSOR-AUTO-2026-09-08`（zip SHA-256 `55ee627959b9ad8a201ec168f1e3a278ffaacc9b0d7b43ab6452ec9b1084e5e4`，內含00-REVIEW、01-PASS-TO-CLAUDE、CURSOR-AUTO-CONTRACT.json、REGRESSION-MATRIX.json、對附件3.2.0嘅8個探針結果）。屬第三方設計輸入：只借用需求意圖同驗收矩陣，冇整包覆蓋，冇改skill matrix；包已搬去`../ai-setup2-field-review-2026-09-08/`（放喺kit root會被package manifest當成套件檔）。
- https://cursor.com/docs/subagents（2026-09-08再讀）
  `model`欄：「Uses the same model as the parent agent. This is the default.」；`inherit`＝同一句；頁面冇`auto`呢個值；「The explore subagent uses a faster model by default.」；`readonly`＝「restricted write permissions (no file edits, no state-changing shell commands)」。→ 3.1.0 adapter寫`model: inherit`，唔寫`auto`。
- https://cursor.com/help/models-and-usage/available-models 、 https://cursor.com/docs/cursor-router（2026-09-08，見上一段）：Router模型清單含Claude Fable 5.1；Router只限Teams／Enterprise；routed model預設隱藏。個人plan嘅Auto模型池、Settings toggle會唔會約束Auto：仍未核實。→ Auto之下kit唔能夠保證Fable唔被route到，記為Philip接受嘅風險。
- 3.2.0附件探針（field review喺Linux做，唔係本機3.0.12結果）對照本機：P01（未審核檔案流入mirror）↔ 本機`unattested-skill-file`／`custom catalog drift`／skill_files hashing（R2-01）保留；P02（stale resource殘留）↔ 本機`superseded_skill_files_removed_on_reactivation`保留；P03（`.CLAUDE`大小寫）↔ 本機`case_insensitive_checkout_protected_paths`保留；P04（純文字evidence）↔ 本機evidence檔＋hash（gates.py）保留；P05（固定route requested≠served被接受）↔ 本機R8-01拒絕保留；C03（Auto可保留unknown backend）→ 3.1.0移植為auto-selector binding。
- Codex CLI／Claude／Cursor原生驗收狀態唔因3.1.0改變：Cursor Auto selector probe未做（要Philip批准一次真實model call），`cursor:cursor-auto` binding不存在，所以Cursor agent暫時入唔到可執行bundle。
