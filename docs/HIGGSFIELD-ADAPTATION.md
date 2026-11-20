# Higgsfield 改寫與實測 — 2026-09-20

**行得通，而且已跑通圖片 → 短片。** 已建立 `generative-media-higgsfield`，保留原版MuAPI上游，改寫實際供應商接駁。Catalog可按需選用；沒有加global skill或把官方九份skills整套裝入。

| 實測 | 結果 | Credits |
|---|---|---:|
| Nano Banana 2：原創紙雕測試圖 | 完成，1376×768 PNG | 1.5 |
| Seedance 2.5：沿用圖片job生成推鏡短片 | 完成，1280×720、24fps、121frames、5.041667秒，無音軌 | 35 |
| 合計 | 100-credit批准範圍內；無重試 | **36.5** |

Cost quote與同模型、相隔不足兩秒的spend記錄吻合；整個帳戶餘額差亦是36.5。交易介面不回傳job ID，所以不是逐job帳務ID對帳；沒有把全戶餘額單獨當作歸因證據。未增值或開新API帳戶，沿用原有Higgsfield CLI 1.1.20及已登入Plus帳戶。

測試素材完全原創，沒有讀取或上傳客戶檔。已檢視圖片、完整解碼121frames、抽看五個時間點、在瀏覽器實際重播至結束，無播放錯誤。紙雕、光線和連續推鏡基本保留；微細陰影／材質有變化，不聲稱逐像素一致。這不是MuAPI與Higgsfield品質A/B比較，也未驗廣東話、中文字、長片精華或全功能剪片。

## 改了甚麼

- 供應商執行改用官方CLI與現有credits；不沿用MuAPI金鑰、tier、模型ID、上傳／polling腳本。
- 先查實際模型參數和精確成本；本機Nano Banana 2回傳 `nano_banana_flash`，不能盲抄上游舊範例。
- `generate cost`帶本地檔案亦會上傳；超時繼續追原job，未明扣數不重送；模型／素材／預算按本次任務決定。
- `clipify`、`clip_transcriber`、`speech2text`、`reframe`只確認列在服務中，未證明可替換完整MuAPI ai-clipping。

## 入口與證據

- [可用改寫版](../skills/generative-media-higgsfield/SKILL.md)
- [provider mapping](../skills/generative-media-higgsfield/references/provider-map.md)
- [實測記錄](../evidence/higgsfield/2026-09-20/trial.json)
- [圖片](../.ai/local/higgsfield-20260920/trial-still.png)
- [短片](../.ai/local/higgsfield-20260920/trial-motion.mp4)

Skill Creator格式檢查通過；同平台reviewer實際套用新skill做兩題純文字dry-run，檢查未知舊job、20-credit上限、指定素材及廣東話長片移植。已補充create未回ID時的恢復方式。此處CLI實測由Codex lead執行，未聲稱Claude／Cursor亦已原生驗收。

官方依據：[CLI／帳戶credits](https://higgsfield.ai/creator-hub/help-center/integrations/how-do-i-access-higgsfield-via-cli)、[固定skills來源](https://github.com/higgsfield-ai/skills/tree/d071406147a37b835bed09543d85ab3e9bd85c7d)。網站Unlimited不等於CLI用量；本次100-credit批准不延伸到日後任務。
