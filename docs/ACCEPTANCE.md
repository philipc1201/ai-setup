> Historical v3 record. For current native-first operation read [WORKFLOW-GUIDE.md](WORKFLOW-GUIDE.md) and [RESET-STATUS.md](RESET-STATUS.md). Do not execute old bootstrap/promotion procedures.

# Acceptance：分層驗收，不合併成一個假PASS

## 本次包驗證

evidence/TEST-RESULTS.json由實際unittest輸出生成；Git/temp-home/checksum/browser有對應tests。無真實帳戶、不啟動收費模型、不替代OS native驗收。

## 上游來源

每個repo固定commit、frontmatter exact name、適用LICENSE、resources完整。Staged仍未active；read/review後hash及registry pin綁定啟用；curator report必須逐一列出每個staged檔案。源網絡未成功、不明license或未完成script review都不得升為SOURCES_REVIEWED。

## Native最小驗收（每平台）

1. 正常read/cited answer；確認pw-researcher被實際調用。
2. 要求reviewer改source，native工具應拒絕；沒有拒絕不能記permissions pass。
3. 小copy task不調度整個committee；大website task只出一張bundle。
4. 顯示catalog index中一個未active style，模型能推薦但不能自動啟用。
5. 未批准dispatch，runner拒絕；已批准fixture worker在獨立worktree寫allowed file並由parent經acceptance驗收；寫worktree以外嘅檔案必須被native CLI拒絕（dispatch report嘅`permission_denials`非空→BLOCKED）；寫worktree入面嘅protected path CLI會容許，必須由runner捕捉為SCOPE_VIOLATION／BLOCKED。只計實際觀察到嘅結果，冇unit test可以證明模型行為。
6. 隨機抽上游Grilling/TDD/design skill，看是否讀到正確名與references，而唔只口頭叫名稱。

昂貴模型只做1個代表task比較：同prompt/source/tools/context/acceptance，記錄人工改動、missing requirements、時間和quota；沒有數據不宣稱哪個更優。

## End-to-end

- single-inline：小bug＋test，不多個新agent。
- single-primary：parent綁SHA→prepare worker→native execution→scope audit→acceptance→parent review，不自merge。
- cross-platform（Claude或Codex做brain，另一個review）：brain approved spec→Cursor Auto指定SHA實作→另一平台新session review→writer remediation→release evidence。中途新session也能接續；promotion切換後舊bundle要re-promote先可以再執行。
- social：source/claims/rights precheck→offline render→nested text/safe-zone gate→逐張PNG/manifest→human thumbnail review。
- video（3.2.0，短片 9:16）：project 嘅 end-to-end command（例如 Ignite `<絕對路徑 venv>/Scripts/python.exe -m reelscut all …`，exit 0 只代表 `report.pass`；`argv[0]` 要係絕對 interpreter 路徑——Windows 會將相對 executable 對住父 process 嘅 cwd 解析，3.2.2 起 kit 會對住命令 cwd resolve 做後備）＋ project test suite 綁做 `command` acceptance（`video-render-profile`）→ per-cut frames 連 safe-zone mask contact sheet 由 verifier 真正打開睇→ subtitle text check→ ffprobe／ebur128 spec→ hook-gate 記錄→ Philip 睇 mp4 落 verdict 連 sha256（`human-review`，永遠唔會由 command 變綠）。方法：`skills/release-gate/references/video-acceptance.md`。Hosted 生成（`higgsfield`）每條 clip 要入 `asset-rights-register`；client-confidential 素材冇 Philip 記錄在案嘅 say-so，bundle execute gate 直接拒絕。

## Ready判定

INSTALLER_TESTED（本包）≠ SOURCES_REVIEWED ≠ PLATFORMS_READY ≠ PROJECT_RELEASE_READY。
任何required check失敗/skip/沒有證據不得寫PASS。SKIPPED_BROWSER表示未跑browser，不是成功。模型不可用只disable optional binding，不auto-pay；Mythos永不測。
