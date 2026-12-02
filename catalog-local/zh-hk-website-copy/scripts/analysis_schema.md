# Site analysis instructions

You are classifying Hong Kong Traditional Chinese websites for a study of copywriting and site structure. Input: a batch file of site digests (nav, home-page sections in order, key pages, footer, sitemap). Ignore cookie-banner text, carousel controls ("上一頁", "暫停播放"), and accessibility links.

For each site output exactly one JSON object per line (JSONL), fields:

- `domain`, `industry`: copy from the digest.
- `register`: one of `formal` (書面語), `cantonese` (口語, 嘅/係/唔), `mixed`, `neutral`.
- `english_mix`: `none`, `light` (brand/product terms only), `heavy` (English phrases in headlines or nav).
- `nav`: top-level nav labels, normalised to short Chinese labels in their original wording (max 10).
- `home_sections`: home-page sections in order, each from this vocabulary: `hero`, `value_props`, `services`, `products`, `featured_offer`, `about_snippet`, `stats`, `awards`, `testimonials`, `clients_logos`, `cases`, `team`, `process`, `pricing`, `faq`, `news`, `blog`, `locations`, `booking_cta`, `app_download`, `csr`, `media_coverage`, `newsletter`, `contact_form`, `social_links`, `other`.
- `hero`: `{"pattern": "...", "cta": ["..."]}`. `pattern` is the hero headline rewritten as a template with placeholders in braces, e.g. `{年數}年{專業領域}經驗，{承諾}` or `{品牌}：{一句價值主張}`. Never copy the full sentence verbatim; keep only structure and at most 6 original characters of fixed wording.
- `cta_labels`: distinct CTA button wordings seen (verbatim is fine, they are short), max 8.
- `trust_devices`: from `years`, `awards`, `certification`, `numbers`, `media`, `client_logos`, `testimonials`, `doctor_or_expert_credentials`, `guarantee`, `branches_count`, `government_or_association`, `none`.
- `headline_patterns`: up to 4 section-heading or selling-point templates in the same placeholder style.
- `recurring_phrases`: up to 6 short stock phrases (each at most 8 characters) this site uses, e.g. `立即預約`, `專業團隊`, `一站式`.
- `page_types`: which key pages exist: `about`, `service`, `pricing`, `contact`, `faq`, plus anything distinctive seen in nav/sitemap (e.g. `careers`, `branches`, `menu`, `courses`, `doctors`, `cases`, `promotions`, `blog`).
- `copy_quality`: 1 to 5 (5 = specific, concrete, natural HK wording; 1 = vague, translated-sounding, buzzword-heavy).
- `strengths`, `weaknesses`: one short English phrase each, about the copy.

If a digest is too thin to judge (under ~3 meaningful sections), still output the line with `"thin": true` and fill what you can.

Output only JSONL lines, nothing else.
