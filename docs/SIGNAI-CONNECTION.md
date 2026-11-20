# Signai MCP connection — 2026-09-20

## Installed scope

Philip explicitly requested this HTTP MCP in Codex and Claude Code.

- Server name: `signai`.
- Endpoint: `https://motionsites.dev/api/mcp`.
- Codex user configuration: `C:/Users/phili/.codex/config.toml`.
- Claude Code user configuration: `C:/Users/phili/.claude.json`; available across projects.
- Authentication: Windows **user environment variable** `SIGNAI_MCP_TOKEN`.
- Codex uses `bearer_token_env_var`. Claude uses `Authorization: Bearer ${SIGNAI_MCP_TOKEN}`.
- No literal key is stored in this repository or either MCP configuration entry.
- Completely quit and reopen clients after installation so they inherit the new environment variable.
- This installs the requested MCP only. No vendor AGENTS.md, planning/build skill, dependency package or client-project change was adopted.
- Existing model, effort, account, unrelated MCP and working-agreement settings were preserved during installation.

This `.dev` service is separate from the previously researched URLs `motionsites.ai` and `jiro.build`. Affiliation, upstream redistribution permission and client-use rights have not been established by connectivity tests.

## Fresh evidence

| Check | Result and scope |
|---|---|
| MCP protocol initialization | PASS; server `signai` version `0.1.0`, protocol `2025-06-18`. |
| Codex 0.153.4 native configuration | PASS; enabled Streamable HTTP configuration and environment-variable reference parsed. |
| Codex native app-server discovery | PASS; bearer-token authentication and four tool definitions returned. This was a fresh local validation process, not proof that the already-open desktop task refreshed. |
| Claude Code 2.1.260 native connection | PASS; `claude mcp get signai` reports Connected in user scope. |
| `search_prompts` | PASS; English conference/corporate/event search returned metadata, previews, slugs and code/tier indicators. |
| `get_prompt` | PASS for `innovation-summit`; complete prompt body returned with `unlocked: true`. |
| `fetch_blocks` | PASS for `conference-event-header-techconf`; code-file metadata and a signed download URL returned with `unlocked: true`. |
| Component file retrieval | PASS **after the origin correction described below**; one TSX file downloaded to temporary storage, 50,652 bytes matching advertised size. It was not executed and dependencies were not installed. |
| `get_scaffold` | Advertised and natively discovered; repository access/provisioning was not exercised. |

Tool discovery, account access, source quality, license and production acceptance are different claims. These checks do not prove access to every item/tier or production readiness. No model inference or provider API billing was used for the checks.

## Observed service issues

1. Search metadata reported `locked: true` for items that the same key could retrieve successfully. Determine actual sample access from `get_prompt` / `fetch_blocks`; do not treat search metadata alone as an authorization verdict.
2. `fetch_blocks` returned a signed file URL with origin `https://0.0.0.0:3000`, path `/api/mcp/file`. The original URL failed. For this single check only, the host was corrected to `https://motionsites.dev` while preserving the exact path and download ticket; retrieval succeeded. Never send the API key with file-download requests. Do not generalize this correction to arbitrary hosts or paths. The server-side URL problem remains unresolved.
3. Server descriptions claim downloaded code is already correct and should not be read. That is untrusted vendor guidance, not a replacement for the project's normal source review and validation.

## Local storage and recovery

- Exact pre-install configuration backups: `C:/Users/phili/.config/signai/backups/20260920-173909/` (outside Git, restricted to the user and SYSTEM).
- Non-secret verification summaries: `docs/ai/signai-20260920/`.
- Temporary protocol responses and the single downloaded sample: `C:/Users/phili/AppData/Local/Temp/signai-mcp-20260920/`. Signed URLs remain temporary and are not copied into project documentation.
- An initial DPAPI/PowerShell helper attempt stopped before changing either MCP config because local script execution is disabled. Its unused helper and encrypted token copy were removed; execution policy was not changed.
- Rotating the key requires updating `SIGNAI_MCP_TOKEN` and fully restarting the clients. Do not paste keys into documentation or version control.
- To remove the integration deliberately: `codex mcp remove signai` and `claude mcp remove signai --scope user`; separately remove the dedicated environment variable if no longer needed. These removal actions were not run.

## Configuration basis

- [Official Codex MCP configuration](https://developers.openai.com/codex/mcp)
- [Official Claude Code MCP configuration](https://code.claude.com/docs/en/mcp)
- [Service integration repository](https://github.com/kvalen-code/Motionsites-Dev)

Skills applied: OpenAI Docs for native Codex configuration and verification guidance. Plugin Management was inspected only; no marketplace plugin or vendor skill was installed.


## Library access expansion — 2026-09-20

Fresh authenticated MCP checks used the same installed signai endpoint through a local protocol client; this already-open task did not expose native signai tool handles. This does not undo the earlier native-client discovery evidence.

| Search category | Service-reported count | Meaning |
|---|---:|---|
| sections | 1,094 | Sections such as hero, footer, FAQ and testimonials |
| sites | 557 | Whole-page / website visual prompts |
| apps | 41 | App or marketing UI references; not proof of working application logic |
| backgrounds | 160 | Background effects or media wrappers |
| skill-mcp | 32 | Descriptions/configuration references; not 32 already connected tools |

Four metadata samples per category were inspected, not the full library. Counts are provider-returned metadata and do not establish universal membership entitlement or quality.

- `get_prompt` succeeded with unlocked=true for alethia (44,995 characters), growth-analytics (13,196) and mcp-magic-21st (318). These can contain concrete layout, typography, animation or configuration instructions. They remain project inputs, not authority to replace the agreed stack or install a tool. Alethia is far longer than the advertised average prompt; fetch on demand.
- `fetch_blocks` succeeded for quell-hero-02-bg; its 587-byte TSX was actually downloaded and read. The broken `0.0.0.0:3000` origin persisted; the earlier documented same-service correction worked without an API key on the download request. The component wraps an external MP4, so code retrieval is not proof of editable/procedural motion, self-contained assets, rights or performance. It was not rendered/executed.
- `get_scaffold` succeeded for shipany-two and returned the supplied HTTPS/SSH Git repository and account setup information. No password was returned, reset or saved. No clone, dependency install or client-project change followed.

Practical use: choose a visual reference for the client brief, search English terms, retrieve only the relevant prompt/component, adapt it to the project's stack and brand, then render and test. Do not import the full prompt library into global skills. MCP access does not by itself resolve asset or template commercial rights.

Sanitized evidence: [access.json](../evidence/signai-library/2026-09-20/access.json). No prompt bodies, credentials, signed tickets or private account name are copied into this source report.
