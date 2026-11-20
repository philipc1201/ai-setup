> Historical v3 record. For current native-first operation read [WORKFLOW-GUIDE.md](WORKFLOW-GUIDE.md) and [RESET-STATUS.md](RESET-STATUS.md). Do not execute old bootstrap/promotion procedures.

# 架構與範圍

這不是另一套大型autonomous agency。只保留6個global controllers +15個upstream process methods；2個custom domain skills及47項普通上游catalog保持dormant。94項registry另含平台能力、project profiles、L Concept presets及已拒絕候選，並非94項全部安裝進context。

## 關鍵修正

- Matrix保留registry ID、frontmatter name、source path、fixed commit及source status分欄；Vercel prefix恢復。
- Catalog有可搜索index，不靠模型記憶未載入skills。
- validate分draft與execute；execute要求批准receipt、HEAD及observed availability。
- 衝突按phase/surface判斷，notes不被當作active skills。
- Global contract先於上游methods生效；共同規則覆蓋程序性細節，不修改上游SKILL.md。
- Native `.claude` Markdown、`.codex` TOML、`.cursor` Markdown由8個shared roles生成。主agent的control-tower/integration-owner係session職責，不再派自己做子agent。
- Bootstrap不盲寫整份config.toml，唔動user的unknown files；rollback只刪自己未被改過的檔案。
- Source fetch不執行install scripts、hooks、submodules；固定commit失敗就停，不轉main。

## 邊界

批准receipt係tamper-evidence，不係對同一OS使用者嘅防偽認證。Worktree、allowlist及post-diff檢查唔係OS/container sandbox；有廣泛shell權限的惡意程式仍可能越界。本runner只支援trusted owned/client repositories，codex native sandbox／Claude工具限制係第一層，postcheck係第二層。Untrusted repo要外部隔離環境，此包不假裝提供。Post-diff檢查同時會以directory粒度列舉protected list之下嘅git-ignored路徑（唔會遍歷collapsed directory、symlink或junction）；parent投射入worktree嘅phase-skill inputs豁免呢項檢查，改由hash核實；`.git/**`唔會被列舉，仍然喺postcheck以外。

整合agent維持source唯一writer。Reviewer source read-only；外部runner由parent保存報告至machine-local scratch。Global顧問不用Bash，測試與build由已批准parent acceptance執行。

## 語言及媒體

Renderer用靜態HTML/inline SVG，approved local圖片/字體轉嵌入資料，由Chromium離線排版，不訪問網絡/用戶profile。Source禁止script/iframe/import，所有resource需rights inventory。圖片模型只提供素材；最終文字/logo不由圖像模型生成。

Copy gate檢查明確protected entities/qualifiers和所有數字（包括中文字相鄰），不是中文語意oracle。未知人名、隱含claim、反諷/語境仍需human/model semantic reviewer，機械pass不可取代。
