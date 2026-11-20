# Workflow reset — 目前狀態

更新：2026-10-02。唯一設定來源：**ai-setup2**。現行模型路線見 [本次更新](MODEL-ROUTING-2026-10-01.md)。舊原生／協作證據仍有效於當時版本，不能代替新模型驗收。Cursor 已[退出受管理 workflow](CURSOR-RETIREMENT-2026-10-01.md)，不再安排安裝／派工／驗收；日常睇 [短版指引](WORKFLOW-GUIDE.md)。

## 2026-10-02 文案標點偏好

撰寫或潤飾中英文文案時不使用破折號，亦不用雙連字號代替；改用逗號、冒號、括號或分句。英文單字、程式碼、指令、網址及必須逐字保留的引用不受影響。偏好加入共用 AGENTS.md，同步 Codex 及 Antigravity；Claude 沿用既有 CLAUDE.md 引用。Skills 原文保留。本次確認檔案同步及來源清單一致，未另外執行新 session 或模型遵循測試。

## 2026-10-01 Cursor 退出

Philip 已明確選擇今次直接退出。日常以 Codex／Claude 為主、Antigravity 按需；Codex／Claude 模型、effort、skills catalog、MCP 及專案資料不因退出而重設。Cursor 管理規則、兩個 agents 同 runtime 貼用文字共四份已備份封存；同步程式不再重建。現行操作文件已更新，歷史原生記錄及原始貼用文字保留。

46 項 native tests：45 PASS／1 host symlink SKIP；包括新安裝不產生 Cursor、舊檔精確備份／回復、不同或未受管理檔案拒絕處理、重跑不復活。退出範圍與驗收詳見 [本次紀錄](CURSOR-RETIREMENT-2026-10-01.md)。Philip 已於 2026-10-01 確認清除 Cursor User Rules，記為 USER_REPORTED_COMPLETE；未由工具獨立查看 UI。Cursor 退出設定已收尾，不再要求重複操作。

實際套用：36 個指定變更、31 份 exact-byte backup、101 份受保護檔案及五份不變角色核對通過；103 份 source package PASS。Doctor 檢查 23 份 managed files，保留原有三份差異，無新增錯誤或退役檔案復活。準備期間 `.claude.json` 外部變動已保留，無寫入該檔。詳細 receipt／界限見退出紀錄。

## 2026-10-01 模型更新驗收（當日較早紀錄，Cursor 隨後退出）

已同步 GPT-6.1 Sol/medium 複雜 worker、Sonnet5.5/medium Claude worker、允許清單及共用指引；主 picker 保留，Luna/high、reviewer 同 Cursor Auto 不變。40 項 native tests：39 PASS／1 host symlink SKIP；獨立唯讀 reviewer 無發現。GPT-6.1 Sol requested-route 合成派工原始產物通過主線 10 項驗收；Claude 原生 pw-worker（stream 回報 Sonnet5.5）原有 9 項通過，一項新增嚴格日期檢查失敗，主線修正後 10 項全過。後者為工具關閉測試，effort 係設定值，唔聲稱完整 backend attestation。

23 個初次指定更新目標及 22 份 exact-byte backup 核對；98 份 source package PASS。Doctor 維持更新前同樣三份 drift：Codex config、Claude settings、catalog index；無覆寫或重新認領其舊基準。`.claude.json` 另有外部變動亦保留。詳見 [本次報告](MODEL-ROUTING-2026-10-01.md)。新開 session 載入新角色；歷史實測不改寫成新模型結果。

## 2026-09-23 模型更新核對（歷史）

已套用新版角色及共用規則；97份 source package PASS，28個指定更新目標吻合。38項 focused tests：37 PASS、1 host symlink SKIP；Luna/high requested-route 合成 coding 任務由主線重驗2 PASS。新 session 角色 discovery、Sol／Opus5.5 及新跨平台路線執行仍按實際任務再驗。

本輪期間 Claude `.claude/settings.json` 另有變動，今次冇寫入或覆蓋該檔；完整 doctor 為 NEEDS_ATTENTION（27份 managed 檔案中只有此檔不同）。未核實差異原因，保留舊基準，唔聲稱整體無差異。`.claude.json` 同時有外部變動，亦保留。詳見 [更新報告](MODEL-ROUTING-2026-09-23.md)。

## 2026-09-20 基礎驗收紀錄（保留當時數字）

- **檔案一致**：78 份 source package 核對通過；26 份 managed runtime 核對 PASS；重跑預覽 0 改動。Philip 確認加咗 data viz plugin 後，核對現行設定符合 workflow projection，只更新 manifest 內 Codex config SHA；26 份設定檔原文完全不變。舊 config 全文未找回，唔聲稱 plugin 解釋所有歷史差異。
- **原生手動叫用**：Philip 貼回 Cursor／Antigravity 實際 grilling 首輪。Cursor 回報用 Read 讀 `.claude/skills/grilling/SKILL.md`；Antigravity 回報用 view_file 讀 `.gemini/config/skills/grilling/SKILL.md`。兩者有用途通知、附建議提問、實際使用及限制回報，均報無權限阻擋。兩個檔案同 audited catalog 原文 SHA 完全相同。記為用戶提供嘅原生執行證據，唔係 Codex 獨立擷取嘅工具 trace。
- **真實協作**：ai-setup2 維護程式完成兩 writer 隔離分工、主線整合及 Claude Fable 5.1／high 只讀覆核；無阻擋性發現。32 項測試：31 PASS、1 host symlink SKIP。修正空清單誤報 PASS／錯誤 exit 0，補回 Antigravity grilling 原版 3 檔。詳見 [今輪驗收](WORKFLOW-FOLLOWUP-20260920.md)。
- **Cursor memory**：Philip 確認 Command Palette 冇 Export memories；載入內容亦冇相關 inventory／管理工具。此查證路線已收尾，記為無法核實歷史清理。未 export、未刪除，亦唔要求重複同一測試。

## 目前實際係點

| 範圍 | 現況 |
|---|---|
| 工作方式 | 原生平台為主；主 agent 按需要派工，負責重要決策、整合及交付。普通工作不需 kit、bundle、promotion 或第二平台 |
| 共用規則 | Codex AGENTS.md、Claude CLAUDE.md import、Antigravity GEMINI.md 已同步；Cursor managed rule 已封存 |
| Skills 透明度 | 使用前講名稱、用途與原因；普通授權工作繼續；交付回報實際使用及限制。唔聲稱追蹤晒平台隱藏行為 |
| Global | 個人方法層一個 grilling，只限明確叫用；數量不是永久上限，亦未證明一個最優。系統及 plugin 能力另計 |
| Catalog／repo | 364 項：1 global、353 按需／參考、6 legacy、4 禁止記錄；完整禁止清單 7 名。九個舊程序原文保留、未常駐；兩份短版試驗候選未入正式 catalog。品牌、stack、中文排版、SEO、媒體、數據方法按項目放 repo |
| Models／effort | 尊重 Philip 起手選擇：Claude Fable5.1／Opus5.5 → Sonnet5.5/medium；Codex Astra／GPT-6.1 Sol → Luna/high 為主、GPT-6.1 Sol/medium 做較複雜子任務；重要 review high；新派工不用 GPT-5.6；Cursor 已退出 |
| Agents | Codex 有 pw-worker、pw-worker-sol、pw-reviewer；Claude 有 pw-worker、pw-reviewer；Cursor 角色已封存；Antigravity 使用原生角色。寫入者隔離，reviewer 只讀 |
| Kit | 舊 runtime executor／helper 已退役；source 只保留按需設定維護工具。日常工作無 kit 指令 |
| Memory | Codex 舊生成 recall／generation 關閉；28 份過時 Claude workflow notes 封存、24 份其他 notes 保留。Cursor 歷史 memory 清理未知 |
| 帳戶／TypeSafe | 沿用現有訂閱；無模型 API billing／付費後備。TypeSafe 之前只做 read-only auth，無 inference、無保存 key |

## 驗收邊界

| 項目 | 已知限制 |
|---|---|
| 原生 explicit-only enforcement | Codex metadata／Claude visibility 有平台設定；Antigravity 現時靠共用約定；Cursor 已退出。兩次明確叫用成功唔證明平台永遠禁止自動選用 |
| 技能建議質素 | 首輪有正確使用格式，唔等於建議全部可靠。兩份回覆均過早偏向省略登入；Antigravity 亦無根據地推斷 CSV 小。真實項目要先核實資料敏感度、部署及資料規模，呢啲建議未獲採納 |
| Cursor 歷史 memory | 無可用清單／管理工具／Export memories，無法聲稱全部清除。此限制唔構成再叫 Philip 重跑 setup 嘅理由；現行規則仍禁止舊記憶推翻新約定 |
| 專案及領域成效 | GED 已有本機雙語初版、7 功能檢查及 1440／390 真瀏覽器操作；未做跨平台客戶素材覆核。媒體／SEO／交易、自動選 skill、長期續作及比較效益，喺實際交付再驗 |

呢啲係證據界線，唔係日常開工前置閘。唔用「所有 memory 清光／所有用途 100%」描述今次結果。

## 詳情與回復

[平台原生紀錄](PLATFORM-NATIVE-CHECKS.md)、[真實協作跟進](WORKFLOW-FOLLOWUP-20260920.md)、[較早合成協作](WORKFLOW-COLLAB-ACCEPTANCE.md)、[方法比較](SKILL-METHOD-TRIALS-2026-09-20.md)分別保留各自證據範圍。

舊數字保留於 [歷史紀錄](reviews/RESET-STATUS-HISTORY-20260920.md)及當輪 receipts；唔再當現況。今次用戶回報摘要及基準更新證據位於 ignored `.ai/local/native-replies-20260920/`。Exact-byte 備份在 source／runtime 各自 `.local-backups/`，無 commit、push、publish 或 credentials 寫入。


## Cursor Auto 補充 — 2026-09-23（歷史，2026-10-01 已退出）

以下保留當時修改及驗證紀錄，唔係現行安裝或 UI 操作要求；現況以本頁最上方 Cursor 退出段落為準。

Philip 明確指定 Cursor 全 Auto，唔需模型 routing。移除 Cursor 全文內其他平台型號／effort／禁用清單；Cursor managed rule 保留共用工作、skills、設計、權限及驗證約定，只將 model／跨平台 routing 改成原生 Auto。worker/reviewer 保留職責及 readonly 分別，均 inherit，無固定型號／effort；正常同平台派工繼續由主 agent 自主安排。跨平台只按 Philip 明確要求。

同步程式現在產生 Cursor 專用投影，唔再將其他平台模型清單複製過去；User Rules 唔再要求讀共用 global/AGENTS.md 重新引入嗰段清單。Codex／Claude 路線及角色、MCP、skills 保留。完整 User Rules 檔已更新，Settings UI 若有舊版仍需替換；冇聲稱已操作 UI 或核實 Auto 後端。

本次 Cursor 投影回歸：38項測試，37 PASS、1 host symlink SKIP；先重現舊同步仍帶入模型清單，再驗修正後不再帶入。未做新 Cursor UI／backend 執行測試，既有 Claude settings 差異保持原狀。
