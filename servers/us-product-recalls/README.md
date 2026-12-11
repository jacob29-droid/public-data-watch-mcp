# US Recall Watch MCP: FDA and CPSC recalls

An MCP tool for AI agents that tracks **new US product recalls** in one flat feed, from official [openFDA](https://open.fda.gov) enforcement data (food, drugs, medical devices) and [CPSC](https://www.cpsc.gov/Recalls) consumer product recalls.

- Tool: `jacob-droid--us-recall-watch`
- Filters: sources, keywords, exclude keywords, company or brand, FDA recall class (I, II, III), recalling firm's state, ongoing recalls only.
- Watch mode (same `watchId` each time) returns only recalls that are new since the last call.

**MCP URL:** `https://mcp.apify.com?tools=jacob-droid/us-recall-watch`

**Output fields** include `title`, `productDescription`, `reason`, `hazard`, `classification`, `recallingFirm`, `brandNames`, `distribution`, `upcs`, `productNdc`, `recallInitiationDate`, `status` and `url`.

**Try asking:** "Any new Class I food recalls this week? Look for allergen problems."

**Price:** $0.004 per recall returned, on your own Apify account. Store page: [US Recall Watch](https://apify.com/jacob-droid/us-recall-watch).

Setup for Claude, Claude Code, Cursor and VS Code: see the [main README](../../README.md#connect).
