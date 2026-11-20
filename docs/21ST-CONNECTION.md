# 21st MCP connection

Verified on 2026-09-20. Philip explicitly authorized installation in Codex and Claude Code with a 21st-issued API key. This connection is separate from the already-installed Signai / motionsites.dev connection.

## Installed configuration

- Server name: `21st`.
- Official endpoint: `https://21st.dev/api/mcp` (Streamable HTTP).
- Codex: user-scope `C:/Users/phili/.codex/config.toml`, `env_http_headers` maps `x-api-key` to `API_KEY_21ST`.
- Claude Code: user-scope `C:/Users/phili/.claude.json`, header `x-api-key` references `${API_KEY_21ST}`.
- Credential location: Windows user environment variable `API_KEY_21ST`. It is not an encrypted secret store. No literal key was added to either MCP entry, this repository, or the evidence files.
- Direct HTTP connection; no 21st CLI package, compatibility proxy, plugin or design skill was installed. The key grants access according to the account's existing entitlements.
- Existing MCP entries, model/effort settings and workflow rules were preserved. Exact pre-install configuration backups are outside Git under the private folder recorded in `docs/ai/21st-20260920/install-evidence.json`.

## Verification and limits

1. Authenticated MCP initialization and tool discovery succeeded against 21st; server identified itself as `21st`, version `0.1.1`, with 34 tools for this account.
2. A fresh Codex native app-server process discovered those 34 tools using the installed configuration and a fresh environment. Its `authStatus` field returned `notLoggedIn` even though the authenticated tool catalog was returned. Record that field as-is: this installation supplies `x-api-key`, not an OAuth login. The field alone is not evidence of API-key authentication failure.
3. Claude Code's native `mcp get 21st` returned exit 0 and `Connected`, with user scope and the environment reference intact.
4. A direct MCP `search` for a generic pricing card returned three public results. One `get_component` call for demo ID `5115` returned component source (3,756 UTF-8 bytes) and demo source (4,797 bytes); the source SHA-256 is in the evidence. The downloaded source was not executed or installed in any project.
5. `get_usage` reported `tier=free` and `aiGenerationEnabled=false`. Before the sample retrieval, 2/2 daily code retrievals remained; afterward, 1/2 remained. The server reported reset at `2026-09-21T00:00:00Z`. This is a point-in-time quota observation.

Native configuration/discovery, native Claude connection, and direct MCP tool behavior were tested separately. No new model conversation, hosted AI generation, purchase, publishing, profile edit, bookmark mutation, client-data transfer, or project UI integration was performed. Broader tool capabilities and account entitlements remain untested.

The native verification helper initially failed only while printing a Unicode status symbol to a Windows console; both checks and their JSON receipt had already completed. The receipt was read successfully and the helper output encoding was corrected without repeating successful network checks.

## Use after restarting

Fully exit and reopen Codex. Also exit and reopen the terminal application used for Claude Code so it inherits the new Windows user environment variable; merely opening a new Claude conversation in an old terminal may retain the old environment. In a fresh session, ask the agent to search 21st for a component and compare candidates before fetching their code. Search returns metadata; code retrieval uses the account's applicable quota.

Use 21st as a component/reference source under the project's chosen art direction. This connection does not install a global design method or change the agreed skill-selection policy. Continue using the existing Codex/Claude subscription to adapt retrieved source. Hosted 21st AI and its credits are a separate feature and were not enabled.

## Sources

- 21st setup: https://21st.dev/mcp
- Official migration/setup and account-access notes: https://github.com/21st-dev/magic-mcp
- Official transport declaration: https://github.com/21st-dev/magic-mcp/blob/main/server.json
- Codex MCP configuration: https://developers.openai.com/codex/mcp
- Claude Code MCP configuration: https://code.claude.com/docs/en/mcp
