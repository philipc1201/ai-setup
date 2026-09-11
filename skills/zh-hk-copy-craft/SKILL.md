---
name: zh-hk-copy-craft
description: "Edit Hong Kong written Traditional Chinese or natural Cantonese while preserving explicit factual tokens."
---

# zh-hk-copy-craft

Read VOICE and select zh-HK-written, zh-Hant-formal or yue-HK-natural. User language requirements override generic humanizer style. Store protected names/product codes/dates/values and uncertainty qualifiers in a copy contract. workflow.py copy-check checks numeric multisets plus explicit entities/qualifiers; it must block 47折→99折 and Philip→Natalie when Philip is protected, and never flag 皇后大道中 solely for 后. Mechanical pass still requires semantic/locale review. Do not claim a wordlist proves absence of all Simplified Chinese or all hidden factual changes.

Use the installed workflow.py or the current kit absolute path. Do not guess missing tools. Runtime behaviour is verified by native acceptance, not by this file existing.
