# Federal Contract Awards Watch MCP: USAspending

An MCP tool for AI agents that finds **new US federal contract awards and who won them**, from the official [USAspending.gov](https://www.usaspending.gov) API.

- Tool: `jacob-droid--federal-contract-awards-watch`
- Filters: keyword, NAICS code, PSC code, awarding agency, recipient name, place of performance state, set-aside type, minimum and maximum amount, include IDVs.
- Watch mode (same `watchId` each time) returns only awards that are new since the last call.
- No API key needed. Defense awards appear in USAspending about 90 days after award.

**MCP URL:** `https://mcp.apify.com?tools=jacob-droid/federal-contract-awards-watch`

**Output fields** include `recipientName`, `awardAmount`, `totalPotentialValue`, `awardingAgency`, `awardingSubAgency`, `naicsCode`, `pscCode`, `setAside`, `actionDate`, `description`, `changeType` and `url`.

**Try asking:** "Who won federal IT services contracts (NAICS 541512) over $1M in Virginia in the last 30 days?"

**Price:** $0.004 per award returned, on your own Apify account. Store page: [Federal Contract Awards Watch](https://apify.com/jacob-droid/federal-contract-awards-watch).

Setup for Claude, Claude Code, Cursor and VS Code: see the [main README](../../README.md#connect).
