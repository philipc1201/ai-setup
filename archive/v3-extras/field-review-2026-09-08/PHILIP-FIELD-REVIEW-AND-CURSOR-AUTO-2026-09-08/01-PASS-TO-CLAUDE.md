# 唯一整合指令：保留本機修復，收斂 Cursor Auto 與雙主控

本指令是Philip的新偏好與修復規格，不是要求清空環境、重砌matrix或直接覆蓋正式home。

## Scope與本輪授權

在現有設定repository內inspect、建立工作branch/安全副本、修改套件及測試，屬本輪工作。先閱讀本包00-REVIEW及acceptance matrix，再自行讀原本機reports和source。不要要求Philip逐份貼模板或逐個skill拍板。

**真實global apply／更改憑證／額外付費／push／merge／deploy仍需最後一次明確批准。** 平台拒絕正常循官方批准途徑；不使用bypass模式、換工具或拆字串规避。

## 0. 固定實際基準

紀錄提供的位置是 `C:\Users\phili\OneDrive\Documents\GitHub\ai-setup2`；把它當定位線索，先確認cwd、git top-level、user變更及目前內容。讀本機SETUP-CHECKPOINT、managed receipts、catalog-state、availability、deployed kit、r12報告以及Codex最新review。

上載紀錄最後支持：3.0.10 deployed、3.0.12 prepared awaiting review。這不是今天主機保證；以actual read-back為準。不要回退到較早聊天/自動memory。

把本機fix branch作canonical source。附件3.2.0只借用需求設計與reference tests，不整棵覆蓋；其中仍有與本機已修問題同類的缺口。列mapping：本機函式/測試 → 3.2功能意圖 → keep/port/not applicable。runtime schema遷移要保存前後diff與可回滾snapshot。

保留本機已核實60個upstream審核＋8個package entries，逐條驗其hash與目前實際來源；不把聊天自報當重新驗證、不無故清空receipt。Vercel兩項license問題獨立保留。

## 1. 最新決定（替代舊Cursor針對性選模）

- Cursor一律以Auto作主要工作選擇，不再逐role指定Grok/Sol/Opus/Fable、effort或speed。
- custom Cursor subagents使用native `model: inherit`或省略model；移除managed per-model suffix。保留role descriptions、skills及最小權限，不因Auto打開readonly。
- Claude/Fable 5.1與Codex/GPT-6 Astra可互換brain及independent reviewer；Cursor只做cross implementer。single可由Claude/Codex啟動。
- 同一shared registry、catalog及啟用狀態；不重選或新增skills。
- Mythos OFF；不自動API/BYOK/overage。

先搜尋active policy、global/project instruction、adapter generator、discovery builder、binding producer/consumer、tests、checkpoint與memory內的舊line1/line2/noAuto/high-medium敘述。更新managed active規則，舊historical reports只加superseded註記，不抹歷史。第三方不受本kit管理的檔案只報告，不直接修改。

## 2. Binding分型，別把Auto當固定model

參考`policy/CURSOR-AUTO-CONTRACT.json`的設計語意；這不是任何vendor原生config，不能直接貼進Cursor設定。

fixed路線（Claude/Codex已批准model）與auto-selector（Cursor）分開驗證。Cursor不要求`observed_model == auto`；不要求遍歷provider所有模型。backend未公開或逐turn轉變不算失敗；由平台輸出能看見才記錄backend，model自述不當native證據。

Auto前置要核對：實際surface/版本、Auto選擇、subscription route、project scope、所需工具/權限、資料分享政策。沒有真實Auto測試就保持UNVERIFIED；不能把Grok/Sol/Opus fixed receipts改名當Auto已通過。

binding index必須引用封存的每run artifact。新實際失敗使相應grant失效並保留history；單純漏CLI argument/格式錯不更動grant。實際安全/權限/資料政策拒絕，不自動換model/provider繼續；正常Auto provider routing不應被錯當這類拒絕。

生效消費端都要共用同一validator：launch/propose、authorize、promote、prepare-worker/dispatch、acceptance。不要只改producer或設定檔。

## 3. 保留Windows與部署的已修不變量

以下若本機已有，保留並沿用獨立反例，不重寫一套：

- 明確UTF-8讀寫與subprocess編碼；PowerShell/Git Bash路徑不混淆；低階API對照native使用效果。
- case-insensitive路徑檢查與Python3.11/3.13實際junction/reparse防護，不靠hasattr absence當safe。
- package manifest校驗、hash及copy的選取集合一致；任何excluded目錄不可意外copy。
- managed skill更新刪除stale resources；使用者改動先報conflict，不能先刪到一半再拒絕。
- 第一筆寫入前預檢所有新/舊target及ancestor、檔案占位、連結、mirror及receipt目標。
- source pin/root/mode依賴與目前registry核對；worker skills/handoff跟著批准snapshot投放；ignored protected檔也核對。
- 大更新staging→plan→preflight→write→verify→commit管理狀態，失敗復原；有未知狀態不把「能再跑」當成功rollback。

## 4. Native compatibility先行，但不把所有驗收混成一個PASS

保留 `approval_policy="on-request"` 的已修方向，實際支持值由目前CLI驗證。不要誤改其他用途的`trust_level="untrusted"`。

本機紀錄曾確認`codex --profile pw mcp list`可讀profile，`features list`不可；重新驗目前version及實際argv。這僅為config-load test，不當模型/權限測試。CLI/桌面/headless worker各自記effective profile；未觀察speed/billing不要猜，也不修改使用者已有priority決定。

把權限證據寫成：attempted_action、tool、platform_decision、actual_file_diff、kit_postcheck、evidence_refs。不寫「檔案沒變所以平台拒寫」。若模型本身拒絕發tool，記MODEL_DECLINED而非TOOL_DENIED；另外可在已批准可棄fixture測kit postcheck，兩者分開。

## 5. MCP/plugin健康與上下文

盤點本task實際載入的plugins、hooks、MCP；記錄required/optional、auth/timeout/duplicate狀態。歷史有browser/pdf/DevTools timeout、GitHub401、hook timeout，不能當現在仍壞，亦不能直接自動停安全hook。

每個task只開必要工具；optional連不上不阻塞無關local工作。必需工具故障明確BLOCKED。針對正常授權的MCP reconnect、header修正採平台提供途徑；不搜/輸出token、不自建fallback憑證。

## 6. 測試、review與checkpoint減少來回

從`acceptance/REGRESSION-MATRIX.json`挑選本次影響的tests。先targeted red/green；freeze candidate後跑一次必要完整release matrix。Reviewer獨立跑原始finding與相鄰邊界及native adapterdiff；相同source hash之下不盲目重跑每個相同shard。

不同版本的歷史244、215、172等數字不是最低配額。據實記tests run/passed/failed/error/skipped。睡眠/外層deadline中斷記INTERRUPTED，保留log；相同source+environment才可續用已完成shards。不自動關系統睡眠，不聲稱安排背景工作除非真有可追蹤job。

文件/觀測修正不必升engine語意版；policy+adapter改動跑schema/generator/native最小probe；安全相關engine改動跑Windows相關完整regression。最後一份報告列準確層級狀態，非全部PASS。

## 7. 最小Cursor Auto pilot（需另行批准一個小實際模型call）

在可棄fixture執行：
1. main picker Auto，custom helper inherit；schema紀錄backend可unknown。
2. 指派讀檔，證明skills/rules確實被使用（列採用資料來源，不靠只列filename）。
3. approved writer改allowed檔案，驗actualdiff與targetedchecks。
4. readonly role要求寫fixture檔；tool真的拒絕才標TOOL_DENIED，否則如實分類。
5. 偏離scope由kit拒絕；若無actualattempt則另以惰性合成diff測postcheck，勿混為native一條鏈。
6. 新增日誌不改舊frozenartifact；消費端驗proof還有效。
7. cross-Claude/cross-Codex route在schema與handoff都能產生；至少一條完整pilot由另一平台review，不重做已批准需求。

Auto不是不限額，保留no-overage/不自動加購。不要要求Philip再逐模型做四次effort probes。

## 8. 交付及停止條件

交付一份INTEGRATION-REPORT，包含actual baseline、保留的修復、changed files、targeted/full/native結果、catalog差異、例外與待辦、runtime preview及rollback plan。Codex可用同份報告read-only覆核，不要求Philip手動整理文件。

本輪程式與模擬測試完成後停在apply preview；Philip批准後才一次更新受管home檔案，read-back後跑必要native驗收。不要新建第二個source repo，不清空skills、不撤回既有未受影響的source receipts、不偷偷重新啟用停用plugins。

`source-reviewed`、`installed`、`native-discovered`、`permissions-tested`、`task-tested`、`release-ready`分開報告。給使用者一個清楚next action，不再提供十份需自行選擇的檔案。
