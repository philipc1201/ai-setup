# HTML 排字引擎

AI 出一張冇字嘅背景，引擎用電腦已裝嘅真字體排中文字同 logo，再用 headless Edge 截圖。字一定準；改日期、價錢只係改 JSON 再 render，唔使重新出圖。

## 用法

```bash
python -I render.py spec.json out.png [--report] [--keep-html] [--no-qa] [--strict] [--browser PATH] [--budget MS]
```

- 每張大約 30 秒（Edge 啟動同等字體載入）。
- `--report`：印出用咗邊隻字體、標題有冇自動縮細；另外寫一份 `out.qa.json`（字體載入狀態、安全區、有冇字出界）。
- 唔使裝任何 npm 或 pip 套件。要有 Microsoft Edge 或 Chrome，同 `C:/Windows/Fonts` 入面嘅 Noto Serif HK／Noto Sans HK。

## spec 欄位

睇本機 `examples/` 入面嘅 spec JSON。示例係客戶項目，只留喺本機 catalog，唔入 ai-setup repo。

| 欄位 | 意思 |
|---|---|
| `template` | `band-top`、`panel-bottom`、`centered-classic` |
| `width`、`height` | 4:5 用 1080x1350，9:16 用 1080x1920 |
| `safe_area` | `story`：9:16 上 14%、下 20% 唔放字 |
| `background`、`background_position` | 背景圖（相對 spec 檔或者絕對路徑） |
| `logo` | 透明底 PNG |
| `title`、`subtitle` | 標題要分行就用 `\n` |
| `info` | 最多 5 行資料 |
| `cta` | 最尾一行行動呼籲 |
| `font` | `serif`、`sans`、`kai` |
| `colors` | `ink`、`accent`（細字，要夠深）、`accent_large`、`paper`。每個品牌都要由 `brands/<品牌>.md` 抄色板入嚟；唔填就用中性預設色（藍灰），唔係品牌色 |
| `vars` | 直接覆寫模板嘅 CSS 變數，例如 `--bg-offset-y` |

## 模板同背景要配對

| 模板 | 背景要留咩位 |
|---|---|
| `band-top` | 上面約 1/3 平靜、淺色，主體喺中下 |
| `panel-bottom` | 下面約 45% 低細節，主體喺上半 |
| `centered-classic` | 中上同底部都要平靜；主體細，或者喺中間偏側 |

背景同模板唔配，資料就會壓喺主體上面（實測：band-top 用嘅背景套落 centered-classic，資料行壓住主體物件）。出背景時跟 `../references/prompt-skeleton.md` 最尾嘅「引擎路線用嘅背景 prompt」寫。

## 加模板

喺 `templates/` 抄一個 `.html`，用 `_base.css` 嘅變數同 class。字體同中文排版規則（行高 1.3、字距 0、冇斜體、`lang="zh-Hant-HK"`、`line-break: strict`）已經喺 `_base.css`，唔好喺模板入面覆寫。

## 限制

- 只用到電腦已裝嘅字體。要書法標題，就用 AI 出字路線，或者將書法字做成透明 PNG 當 logo 咁疊。
- 只喺呢部 Windows 機、Edge 上測過。
- `examples/` 嘅背景喺 2026-11-28 用 Higgsfield 出（2 張）。
