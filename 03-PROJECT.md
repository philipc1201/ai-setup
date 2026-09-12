# 每個Git repo一次

Global安裝及三平台native驗證完成，才在existing private repo使用。不要把此包當網站source。

1. 跑`git status`。Unknown changes先處理。新repo沒有歷史也可init，但source bundle要等governance commit後先綁SHA。
2. 在kit目錄調用，repo是絕對路徑：

```text
python workflow.py init --repo <repo> --mode cross-platform-triad --platform claude
python workflow.py profile --repo <repo> --kind website
```

Social用`--kind social`；一般development用general。單平台用single-primary-dispatch。程式不會commit；顯示治理diff，得到同意後建立本地commit，唔push。
`web-quality-audit`係website-QA入口；選佢就必須喺同一phase bundle同時批准五個leaf（performance、core-web-vitals、accessibility、seo、best-practices），validate會一次過列出全部缺少嘅id。只想細bundle就直接揀所需leaf，唔揀router；validate永遠唔會自動幫你加leaf。
3. 建立draft：

```text
python workflow.py draft --repo <repo> --out <repo>/.ai/local/discovery-bundle.json
python workflow.py validate <repo>/.ai/local/discovery-bundle.json
```

draft由`<repo>/.ai/SETUP-STATE.json`讀取mode同primary platform，所以要先init（未init嘅repo或者用subdirectory做`--repo`會exit 2 BLOCKED：`run init first`／`run from repository root`）；`--platform`同`--mode`係明確override，永遠唔會寫返入SETUP-STATE。`--out`必須係git-ignored（例如`<repo>/.ai/local/`）或者喺repo以外：checkout入面一個untracked bundle會令佢dirty並block dispatch，所以draft會拒絕（exit 2，乜都唔寫），已tracked嘅路徑同樣拒絕；destination已存在亦拒絕。可執行嘅bundle、receipt（`.ai/local/approvals/`）同worker log全部係machine-local，放喺git-ignored嘅`.ai/local/`之下；持久決定（`.ai/CURRENT-STATE.json`、`docs/ai`）要喺draft之前commit，咁綁定嘅base_sha先已經包含佢哋，之後任何CURRENT-STATE修改都要喺dispatch前commit。已經init過嘅repo：將bundle搬入`.ai/local/`（或repo以外），或者將`.ai/*-bundle.json`加入`.git/info/exclude`。
依用戶目標改draft，唔一次選implementation全部工具；需求未明先read-only discovery + grilling。
4. Philip批准後把`approved`置true，validate會顯示digest。原樣引用其批准證據，approve：

```text
python workflow.py approve <bundle> --by Philip --consent-evidence "原批准訊息／紀錄位置" --confirm <digest首12字>
```

receipt落`.ai/local/approvals/<digest>.json`；非單一approved布林就有寫入權。
5. 已觀察surface bindings在global availability.json。依批准bundle promotion：

```text
python workflow.py promote <bundle> --receipt <receipt> --availability <home>/.ai-dev-workflow/availability.json
```

Promotion只啟用當前phase；移除上一個bundle的managed project skills但拒絕刪用戶改過的檔案。Reload平台後才認定生效。
tool-profile記錄（tier `project-tool-profile`）只可以用operation `tool-profile`，其他記錄唔可以用呢個operation；validate會block錯配。promote唔會為profile生成任何skill，只會將佢記入`not_materialised`；實際檢查要綁入bundle acceptance並用`acceptance --execute`執行。
promote會印出`{"status":"PROMOTED","records":[...],"not_materialised":[...],"reload_required":true}`並寫入`<repo>/.ai/local/PROMOTED.json`（schema 1：bundle_digest、原樣批准bundle、phase、mode、base_sha、write_owner、active_ids、records、not_materialised、reload_required、promoted_at；git-ignored，每個checkout各自一份）。`not_materialised`入面嘅項目（tool profiles、platform capabilities、global skills）係configuration status，唔係skill：promote唔會為佢哋配置任何嘢。tool profile嘅命令綁喺bundle acceptance list，用`acceptance --execute`執行；NOT_MATERIALISED永遠唔算通過嘅check。

## Workflow

大型公司網站（cross mode，兩個方向）：brain（Claude或Codex，按project嘅primary platform同已批准bundle）收斂brief/content/claims/architecture/design；已批准spec綁SHA交Cursor（Auto）實作；另一個平台新session只讀review；accepted fixes交writer。新phase重新綁SHA和批准scope，不要求每條tool再問。

Single-primary：同一parent整合，外部worker可由CLI dispatch。Runner預設preview；`--execute`才真正啟動，拒絕API-key環境、未測native權限、unknown model、untrusted repo或有secret檔案。拒絕訊息會列出觸發嘅環境變數名（永遠唔印值）。Claude Code desktop app會喺自己個session shell注入`ANTHROPIC_BASE_URL`（唔係你喺user／machine env設嘅）：呢個情況下用`env -u ANTHROPIC_BASE_URL <kit.interpreter> workflow.py dispatch …`派工，唔好為咗過gate而export任何API key（3.2.1，首次真實派工發現）。`--timeout`上限3600秒，dispatch同acceptance入口先檢查，超出會喺任何worktree、branch、lock或log目錄建立之前拒絕。`doctor`／`init`見到home或repo喺OneDrive之下會回報`onedrive_warning`：cloud sync曾經鎖住projection目錄並無聲刪走`.agents/skills`入面嘅檔案，kit阻止唔到，只可以提醒你暫停該folder嘅sync或者將repo／kit home放喺OneDrive以外。

```text
python workflow.py dispatch <bundle> --worker <id> --receipt <receipt> --availability <availability>
python workflow.py dispatch <bundle> --worker <id> --receipt <receipt> --availability <availability> --execute
python workflow.py acceptance <bundle> --worker <id> --receipt <receipt> --availability <availability> --execute
```

程式不merge/push。Current CLI runner保守地序列化同一repo外部launch；bundle/native平台可以規劃最多2個獨立writers，但不要稱CLI runner已有任意parallel scheduler。取消：建立`.ai/local/worker-runs/<id>.cancel`。Windows process-tree cancellation及native平台仍需本機tests。
dispatch／prepare會將當前phase已promote嘅skills（hash核實嘅真實副本，永遠唔係link）投射入worker worktree嘅`.claude/skills/<id>`同`.agents/skills/<id>`，記錄喺`.ai/local/worker-runs/<worker>.projection.json`。同一份批准bundle必須先promote：否則preview同`--execute`都會拒絕（`promote the approved bundle before dispatch`），而且preview而家同樣要求primary checkout乾淨，所以preview通過唔代表可以執行。Worker必須將projected inputs當read-only：dispatch同acceptance會重新hash，報`PROJECTION_TAMPERED`即BLOCKED。Run後嘅inspection同時會列舉protected pattern（`.ai/**`、`.claude/**`、`.agents/**`、`.codex/**`等）之下嘅git-ignored路徑，所以worker寫入kit ignore嘅位置一樣係SCOPE_VIOLATION。

同一repo新session/branch唔重init。`.ai/SETUP-STATE.json`存在會ALREADY_INITIALIZED，不盲目覆蓋。舊版repo要explicit semantic migration，唔假裝自動upgrade。
新session先讀`.ai/SETUP-STATE.json`（一次性紀錄；入面嘅phase／write_owner係初始值），再讀`.ai/local/PROMOTED.json`（如果存在：對已promote嘅phase、write owner、baseline SHA同bundle有最終話事權；核對digest(bundle)==bundle_digest，並確認`.ai/local/approvals/<digest>.json`存在），最後讀`.ai/CURRENT-STATE.json`（progress log，唔可以提升phase）。PROMOTED.json係每個checkout各自一份：新clone或worktree冇呢個檔案，喺嗰度跑promote之前只可以discovery。HEAD一旦越過base_sha，就冇任何worker dispatch有效，直至重新綁定SHA嘅bundle獲批准。init而家寫入CURRENT-STATE嘅next係`propose and approve a phase bundle; an active promotion is recorded in .ai/local/PROMOTED.json`。
