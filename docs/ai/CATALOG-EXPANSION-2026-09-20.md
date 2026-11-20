# Catalog expansion — 2026-09-20

Added 14 dormant discovery records: 107 → 121. Global methods remain 10. All 14 have observed fixed upstream identities, but complete packages, referenced scripts and licenses have not been audited or installed. NOT_FETCHED means the full package is not in the managed catalog cache; a temporary SKILL.md preview is not a full fetch. Metadata does not grant execution permission.

Discovery started with [SkillsLLM](https://skillsllm.com/), then checked primary GitHub sources. Popularity was not an acceptance criterion. Existing marketing/design entries were reused rather than duplicated.

| Candidate | Intended repo use | Fixed source | Review condition |
|---|---|---|---|
| typesafe-ai | structured classification and scoring after data collection | [source](https://github.com/typesafe-ai/skills/blob/65a39f393687675ce170e6094757de20370365b9/skills/typesafe-ai/SKILL.md) | TypeSafe account/API; current connection only; never include the key in source |
| ml4t-data-leakage | time-series data leakage checks | [source](https://github.com/ml4t/skills/blob/5213a9a8dbfb3da5caab3104c304f259e62c4f26/concepts/data-leakage/SKILL.md) | Review lookahead-bias and referenced research; no live trading |
| ml4t-lookahead-bias | point-in-time feature and evaluation checks | [source](https://github.com/ml4t/skills/blob/5213a9a8dbfb3da5caab3104c304f259e62c4f26/concepts/lookahead-bias/SKILL.md) | Research method, not a profitability guarantee |
| ml4t-backtest-overfitting | multiple-testing and backtest overfitting checks | [source](https://github.com/ml4t/skills/blob/5213a9a8dbfb3da5caab3104c304f259e62c4f26/concepts/backtest-overfitting/SKILL.md) | Review references and assumptions; no live trading |
| context-compression | durable summaries and resumption evaluation | [source](https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering/blob/6dbe1a1d868eab51a3bc9011b0f55e2891513e40/skills/context-compression/SKILL.md) | Compare with existing CURRENT; do not add a second controller |
| filesystem-context | on-demand file context and bounded handoffs | [source](https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering/blob/6dbe1a1d868eab51a3bc9011b0f55e2891513e40/skills/filesystem-context/SKILL.md) | Do not activate upstream self-modifying-memory suggestions by default |
| last30days | recent public discussion research with dated sources | [source](https://github.com/mvanhorn/last30days-skill/blob/349ca444b4fda466e74d471dffa2aff36bb997f1/skills/last30days/SKILL.md) | Large skill; full scripts/source/cost/Windows review needed; no API fallback authorized |
| supabase-postgres-best-practices | Postgres queries, schemas and RLS | [source](https://github.com/supabase/agent-skills/blob/8331f910845103c08d51f6ca1d86ebb7d1f745e3/skills/supabase-postgres-best-practices/SKILL.md) | Only relevant Postgres repos; audit references and broad trigger |
| playwright-cli | real browser flow and regression checks | [source](https://github.com/microsoft/playwright/blob/07f1a6154795f055f341b8972086533e8e48b36f/packages/playwright-core/src/tools/skills/playwright-cli/SKILL.md) | Compare with existing browser tools; installed CLI/Node required |
| next-cache-components-adoption | Next.js Cache Components adoption | [source](https://github.com/vercel/next.js/blob/59ad3de65441f7ee360bb5fd0707d69aee386fde/skills/next-cache-components-adoption/SKILL.md) | Version-specific App Router workflow; never auto-upgrade unrelated projects |
| next-cache-components-optimizer | Next.js instant-navigation checks | [source](https://github.com/vercel/next.js/blob/59ad3de65441f7ee360bb5fd0707d69aee386fde/skills/next-cache-components-optimizer/SKILL.md) | Requires compatible Next.js version and testing tools |
| constraint-driven-development | explicit project quality criteria | [source](https://github.com/addyosmani/agent-skills/blob/c004a74784a08295d52749b04cda634125b9a581/skills/constraint-driven-development/SKILL.md) | Optional project method; inspect tool installation and gate instructions |
| source-driven-development | version-matched implementation references | [source](https://github.com/addyosmani/agent-skills/blob/c004a74784a08295d52749b04cda634125b9a581/skills/source-driven-development/SKILL.md) | Broad trigger overlaps native research; use for a specific migration or API task |
| remotion-best-practices | Remotion composition/render/caption method router | [source](https://github.com/remotion-dev/skills/blob/bbb139d5ba3709b1ffeb27184e9579c681230a08/skills/remotion-best-practices/SKILL.md) | Complete references and package license unresolved; no install before review |

Next.js source changed: [the old next-skills repository](https://github.com/vercel-labs/next-skills) directs users to version-matched framework docs and current workflow skills. Do not add the retired next-best-practices as another stale global copy.

Remotion is now a router with referenced workflow content. Its repository API did not return a recognized license identifier; this is unresolved, not permission to install.

Catalog totals: 10 global + 101 catalog/repo candidates + 6 legacy controllers + 4 prohibited records. The broader prohibition policy remains unchanged.
