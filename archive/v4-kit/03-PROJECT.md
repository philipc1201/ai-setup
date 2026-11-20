# 項目設定
唔使為咗用 Codex 重開一個 code repo。同一個 project folder 可由 Codex／Claude 打開，Antigravity 按需使用；同一個 checkout 只容許一個 writer。

新項目由原生 agent 先讀真實資料，再按需要補 AGENTS.md、PROJECT.md 同 .ai/CURRENT.md。一次性小工作毋須先建立整套文件；CLAUDE.md import 或 Antigravity adapter 只在該平台需要時加。保留既有事實及文件，不走 init 命令。

- AGENTS.md：項目操作方法、驗收、寫入界線。
- PROJECT.md：受眾、產品目的、stack、語言／品牌、事實及素材來源。
- .ai/CURRENT.md：唯一現況、owner、revision/diff、已跑檢查、下一步。
- .agents/skills：Codex repo skills；Google 原生 surface 按需要用已審核適配。
- .claude/skills：Claude 相同來源投影；唔好兩邊獨立修改。

按需直接讀 CATALOG-INDEX.md，先比較現有工具及方法，再將有用且已審核的能力加入 repo。來源維護工具的 activate 可作安全複製選項；不要求每個項目經過此工具。
若手動揀好嘅 skill 有 scripts、網絡或收費功能，要檢查實際操作；reviewed 不等於可任意執行。
