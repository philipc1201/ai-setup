# 唯一安裝directive（Claude Code）

## 2026-09-10 接續設定

以最新 Philip 授權為準：本機已到位的部分只驗證。兩個 launch 共用同一 matrix；高階 Codex 使用 Astra，Sol 不納入任何 Codex 派工／fallback，Claude 主控／獨立 reviewer 優先 Fable。具體政策見 `docs/ACCOUNT-ROUTING.md`。只對變動及風險做有限測試；下列完整 test 指令不是每次文件修改的強制儀式。

## 先讀
`00-開始.md`、`docs/ARCHITECTURE.md`、`docs/ACCOUNT-ROUTING.md`、`docs/SOURCE-COVERAGE.md`、`docs/ACCEPTANCE.md`。
這次是安裝已編寫的程式，不是叫你從零build八個skills。不得修改registry來迎合測試，不得把NOT_RUN改為PASS。

## A. 環境與本機tests

1. 確認目前OS、shell、Python3.11+、Git；Windows及WSL是不同環境，使用者目錄必須先顯示。不得替使用者刪舊profile。
2. 使用本包獨立venv；獲授權在setup folder安裝`requirements.txt`。不安裝任何API客戶計費key。
3. 執行：

```text
python workflow.py verify-package
python workflow.py test
python workflow.py doctor
python workflow.py bootstrap
```

`bootstrap`未加`--apply`只preview。如果用`py`或`python3`，後面所有指令保持相同interpreter。
本包自己嘅文字I/O固定UTF-8，預設Windows Python（cp1252 locale）唔需要任何環境變數；如果kit出現`'charmap' codec`錯誤，係安裝包缺陷，請回報，唔好用環境變數繞過。
Browser regression需要Playwright Chromium；在已批准本機開發依賴範圍內執行`python -m playwright install chromium`。若瀏覽器位於系統路徑，設定`PW_BROWSER`；跳過browser tests只能報SKIPPED，不可報全部驗收成功。

4. 顯示preview路徑，檢查現有global檔案。`python workflow.py bootstrap`（preview）會列出`will_write`（路徑數按當前 preview 計，不能沿用舊版固定數字）、`unchanged`數量、`conflicts`（每條被block嘅路徑一行，附status同hint：`unmanaged-exists`、`user-modified`、`symlink`、`symlink-parent`、`unexpected-link`、`mirror-drift`、`custom-catalog-drift`、`missing-checksum-manifest`、`unattested-skill-file`、`checksum-mismatch`、`unmanaged-extra`、`file-in-path`）、`requires`（本包嘅SHA256SUMS）同`unlisted`（kit範圍內但SHA256SUMS冇attest嘅檔案：只會被點名，永遠唔會部署）同`will_remove`（上一版本遺留、journal記錄且未改過嘅舊skill檔案，apply會移除）。任何`skills/**`檔案未列入SHA256SUMS，或任何將會部署嘅檔案bytes同checksum行不符，整個apply都會拒絕：skills會去到`~/.claude/skills`、`~/.agents/skills`同catalog，唔只kit副本。未知/用戶改動會被程式拒絕，需提出semantic merge diff；唔刪或覆蓋。只要仲有任何conflict，`bootstrap --apply`會拒絕而且乜都唔寫（`bootstrap preflight found N conflict(s); nothing written. First: ...`）。`unmanaged-exists`（例如已存在嘅`~/.codex/AGENTS.md`）：先備份／將檔案移開，跑`bootstrap --apply`，再將你原有內容merge返入去；merge後嘅檔案變成user-modified：永遠唔會被覆蓋、rollback會保留、doctor嘅`managed_drift`會列出，而之後re-apply會被block直至merge好或者還原。手動將kit文字抄入unmanaged檔案唔會令佢變成managed。`~/.agents/skills/<id>` mirror入面嘅外來檔案、staged package catalog同link（symlink／junction）parent folder嘅conflict都會一併報出。

## B. 安裝（governance先於上游流程）

```text
python workflow.py bootstrap --apply
```

會建立global contract、八個平台native agent adapters、catalog index、六個global control skills，並把社交及zh-HK兩項放dormant catalog。這不是已通過模型behaviour eval嘅聲稱。
不會改完整Codex config.toml。`~/.ai-dev-workflow/CODEX-CONFIG-SNIPPET.toml`只有四個override：`model = "gpt-6-astra"`、`model_reasoning_effort = "high"`、`approval_policy = "on-request"`、`sandbox_mode = "read-only"`。本機Codex CLI 0.153.3載入config時會拒絕`approval_policy = "untrusted"`（`no longer supported; remove this setting`），所以snippet唔再輸出untrusted；on-request係佢仍接受嘅互動審批policy，唔係承諾同舊untrusted逐命令行為相同。建議將snippet原樣複製成`~/.codex/pw.config.toml`，用`codex --profile pw`先會疊加（載入實測命令係`codex --profile pw mcp list`，見`02-NATIVE-VERIFY.md`；Codex profile v2：`$CODEX_HOME/<name>.config.toml`疊喺config.toml之上，只放override；config.toml唔可以同時有`[profiles.pw]`或`profile = "pw"`，否則Codex會報錯）。呢個檔案只影響明確用`--profile pw`嘅CLI session：Desktop app新任務同本包dispatch runner（runner自己傳`-a never --sandbox read-only|workspace-write -m <model> -c model_reasoning_effort=...`）都唔會經佢，唔可以將「檔案已建立」寫成「所有入口已切換」。snippet冇寫嘅key（例如`service_tier`）由config.toml繼承，實際生效值要按`02-NATIVE-VERIFY.md`記錄。有問題報明，不編造欄位。
`bootstrap --apply`之後：`~/.ai-dev-workflow/bootstrap.json`記錄`kit`（source_root、version、interpreter、python、files、checksums_listed、unlisted），部署副本附有`~/.ai-dev-workflow/kit/SHA256SUMS`（本包自己嘅checksum行，只含實際部署嘅檔案）。用`<kit.interpreter> ~/.ai-dev-workflow/kit/workflow.py verify-package`同`python workflow.py doctor`核對部署副本：doctor嘅`kit_verification`必須係`PACKAGE_BYTES_VERIFIED`，並顯示`kit.interpreter`；任何失敗原文報`BLOCKED: ...`，永遠唔會變成pass。之後執行部署嘅workflow.py一律用`kit.interpreter`記錄嘅interpreter（即bootstrap用嘅同一個venv）。來源tree冇SHA256SUMS時bootstrap會拒絕（乜都唔寫）；先喺來源tree跑verify-package。
Native adapter每個role嘅model同effort來自`config/roles.json`（`claude`、`codex`、`cursor`三個model欄同`effort.{claude,codex,cursor}`），bootstrap preflight會對照`config/account-plan.json`嘅`models[]`同`efforts`驗證（錯值或缺欄喺任何寫入之前block）。政策（3.1.5，Philip 2026-09-09決定）：四個判斷型role用`gpt-6-astra` —— independent-reviewer同architecture-advisor high，design-director同release-verifier medium；四個執行型role維持`gpt-5.6-terra` medium。`gpt-5.6-sol`已經唔再係任何role嘅Codex route。Cursor（3.1.0起，Philip 2026-09-08決定）一律用Auto：主session嘅picker揀Auto，八個pw-* Cursor adapter寫native `model: inherit`（Cursor文件：省略或`inherit`即跟parent agent），唔逐role釘model、effort或speed，readonly保留。`config/roles.json`嘅cursor欄全部係account-plan嘅auto-selector條目`cursor-auto`（effort `default`）；呢套政策喺`config/account-plan.json`嘅`cursor_policy`機讀，adapter preflight、bundle validate同fallback proposal都會拒絕固定Cursor backend（grok／sol／opus／sonnet／composer都唔係kit route；`claude-fable-5-1`繼續列blocked，但Auto之下平台會唔會自己route去Fable，kit睇唔到亦阻止唔到，已記為Philip接受嘅風險）。Binding分兩型：Claude／Codex固定route照舊要`record-binding --observed-model`並且requested等於observed；Cursor Auto係selector，要`record-binding --platform cursor --model cursor-auto --efforts default --selector auto`，唔要求亦唔可以聲稱固定backend，backend未公開就記unknown；舊嘅grok／sol／opus Cursor binding留喺history，唔算Auto證據。3.0.7至3.0.12嘅兩條usage line政策已被取代（歷史見CHANGELOG）。Auto唔係無限額：唔開on-demand、唔加購、唔加API key。Claude reviewer 目前保留已允許 Opus medium（Fable 偏好保留，實測額度受限）；Codex 四個普通 role 維持 Terra medium。呢啲係候選路由，唔係可用性聲稱：實際值仍要按`02-NATIVE-VERIFY.md`原生核實。已bootstrap過嘅home再跑`bootstrap --apply`只會更新仍然未改過嘅managed adapters；手改過嘅pw-*.toml／.md會報user-modified，要手動merge。`bootstrap --apply`係交易（3.1.1；3.1.2加staging同還原後驗證）：套件內置skill先copy入journaled staging folder再原子搬入catalog，任何中途失敗（包括copy一半）都會還原全部已寫檔案同managed狀態並逐項驗證，唔會留低混合版本或半份catalog；還原驗證唔過先會留`.txn-failed.json`並報`rollback INCOMPLETE`；3.1.3再加：staging folder帶今次apply嘅token，已存在嘅`.txn-staging`路徑由preflight報`stale-staging`並拒絕（installer唔會刪），驗證讀唔到檔案記`UNKNOWN`但一樣有journal。Binding嘅權限逐capability記錄（`record-binding --capability … --outcome …`），每個grant同CLI驗收各自保留frozen證據檔同probe時間，逐項核對7日期限（3.1.2）；3.1.1嘅布林grant要追溯到自己嗰次probe（record或history）先遷移，追溯唔到就要重新probe（3.1.3），writer要有write grant先可以promote／dispatch；promote會切換active execution grant，舊bundle要re-promote先執行得（3.1.1，Codex R13-01／R13-02）。

## C. 固定上游來源：一次完成catalog，不再設計新matrix

```text
python workflow.py fetch --group core --network-approved
python workflow.py fetch --group catalogue --network-approved
```

只public GitHub、exact commit；讀frontmatter`name`而非folder名。含scripts/resources全folder保存，保留license。程式不執行來源scripts/hooks。
若單一來源失敗：保留log，逐個`--ids <id>`重試/診斷；不得偷換main。用正確commit需要顯示來源diff、更新lock及本機tests；是來源修正，不是加新能力。
Registry pin一改（升級或安全降級），之前staged嘅copy即刻唔再可用：`activate-core`／`promote`會以`registry pin`錯誤block，`index`會將該row顯示為`PIN_DRIFT`而唔係`VERIFIED`。要重新`fetch --ids <id> --network-approved`（未改過嘅舊stage會自動放到一邊並重設為`PENDING`；本機改過嘅stage會以`existing catalog drift`拒絕，要手動移除），再做`review-source`先可以啟用。

每個staged skill（連純prompt）由skill-curator審查SKILL及dependencies/references，特別包括tools、shell、network、寫入、approval及auto-delegation。讀過先記錄：

```text
python workflow.py review-source <id> --by "curator/actual-model" --evidence "actual review report path"
```

Curator report使用JSON：`id`、`tree_hash`、`decision: approve`、`reviewer`、`dependencies_reviewed: true`、`read_files`（必須用POSIX路徑逐一列出staged folder內每一個檔案，即完整`review_signals`：SKILL.md、references/*.md、scripts、二進制檔全部計；唯獨installer加入嘅`_UPSTREAM_LICENSES/`可略。漏列、捏造檔名或用`\`分隔都會被拒絕，錯誤會列出missing及unknown）、`findings`。程式要求report綁定staged hash，不能只傳一句「睇過」。Row入面嘅`external_references`列出來源文字中嘅`../`路徑提示，只係curator做`dependencies_reviewed`時嘅參考，唔係gate。

**唔可以用loop未讀內容就bulk approve。** Recognised LICENSE只係機械辨識，不是法律結論。Internal/no-license/不明授權不promotion。
Core15全部staged及reviewed後：

```text
python workflow.py activate-core
python workflow.py index
python workflow.py doctor
```

Catalog所有選中普通upstream應staged；高風險threat-modeling及平台能力有獨立adapter，唔把整套OS/內置skill重複安裝。`openai-docs`優先用Codex內置版本；非Codex情況以官方docs工具或經審核來源手動讀取，不靜默新增MCP。

## D. 重開checkpoint

寫`~/.ai-dev-workflow/SETUP-CHECKPOINT.json`：已完成命令、退出碼、sources數量、missing/blocked IDs、hashes、下一步。輸出RESTART_REQUIRED後停。

## E. 重開後model/agent tests

依`02-NATIVE-VERIFY.md`跑Claude部分；其他平台各自跑，不能以Claude自稱代替。記錄實際可用model IDs、efforts、訂閱登入，未有Mythos亦唔需要。Astra/Fable看不到就AVAILABLE=false，唔偽造。
`record-binding`只係保存觀察證據，唔係provider entitlement API。只有實際help/model picker/最小模型工作/權限拒絕測試完成後才使用其確認flags。

不得在此安裝階段動客戶repo、push、merge或deploy。不得call模型幾十次只為漂亮的PASS；用docs/ACCEPTANCE.md的最小代表例，昂貴模型最多先一項。

Codex base config 的 child 預設另用 `templates/CODEX-NATIVE-OVERRIDES.toml` 作 semantic merge，備份後只更新兩個 agents key。不要只改 runtime 而漏原稿；pw profile 仍只包含四個 override。
