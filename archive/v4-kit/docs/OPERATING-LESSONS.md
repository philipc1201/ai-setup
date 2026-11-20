# 保留嘅操作經驗
呢啲係由舊 workflow 抽出嘅通用經驗；舊 session／額度／bundle 狀態唔係永久規則。

- Windows 子程序用清楚 cwd，同絕對 interpreter 路徑；唔假設相對 argv[0] 按 child cwd 解讀。
- OneDrive 可以短暫鎖檔。替換要可回復，journal 寫唔到亦唔可以宣稱成功；唔為咗重試覆蓋用戶新改動。
- Worktree 只隔離 Git 狀態，唔代表 OS sandbox。
- Native config、實際選擇、工具權限、模型 response 同驗收結果要分開記。
- 中文 shell／JSON 使用 UTF-8；模型提示由 stdin 或確定嘅檔案傳入，避免 shell interpolation。
- Review 前先綁定 exact revision／working diff。指派 skill 要給收件者真正開得到嘅路徑。
- 網頁要實際操作同睇 render；source review、程序說 PASS、full-page screenshot 都唔等於真實使用體驗。
- 一次集中處理有根據嘅 findings；檢查強度跟變更风险，唔為每次改字重跑整套長測試。
- Native Codex 可為新工作資料夾加入 project 紀錄，令整份 config hash 改變。先對照已驗證基準及語義差異；只屬原生項目紀錄時保留原檔，再更新受管理清單。不要用舊 config 覆蓋個人選擇，也不要忽略真正政策差異。
