# 設定維護

只在需要修改全局設定、回復或安裝已審核 repo skill 時使用。日常工作直接用原生平台。維護程式只保留在 ai-setup2；runtime 不再放第二份程式或相容入口。Python 3.11+，標準函式庫。

在 ai-setup2 資料夾執行一次新的預覽：

```powershell
Set-Location 'C:\Users\phili\OneDrive\Documents\GitHub\ai-setup2'
& "$env:USERPROFILE/.ai-dev-workflow/venv/Scripts/python.exe" -B -X utf8 workflow.py preview --out "$env:TEMP/workflow-preview.json"
```

每次用未存在的預覽檔名，先看清列出的路徑及改動，再用該次 digest 套用：

```text
workflow.py apply <preview.json> --digest <exact digest>
workflow.py doctor
workflow.py verify-package
workflow.py rollback <receipt.json>
```

保留 `activate --repo <path> --id <reviewed-id> --out <new-preview.json>`，因為它核查已有 catalog 的完整來源審查、pin、license 及 hash，並保留既有不同內容；它不會下載新來源，也不是日常任務的必經入口。

預覽檔可能包含完整本機設定，留在私有本機位置。替換／封存非空檔案前保留 exact-byte 備份；預覽後有新改動就拒絕套用。Rollback 由這份 source 執行，亦拒絕覆蓋之後的新修改。

同步只投影原生規則、角色及 catalog 資料；受管理舊 kit／helper 檔案只在 hash 未變時封存，未知檔案保留。重跑不能重新生成程式副本。

角色或插件清單要在新 session 驗證。檔案一致不等於模型行為／真實工作已通過。
