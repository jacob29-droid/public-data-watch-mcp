# SEC Form D Watch MCP: new funding rounds

An MCP tool for AI agents that finds **companies that just raised money**, from official [SEC EDGAR](https://www.sec.gov/edgar) Form D filings (Regulation D private offerings).

- Tool: `jacob-droid--sec-form-d-watch`
- Filters: state, companies vs. investment funds, industry group, minimum amount raised, minimum offering size, incorporated in the last 5 years, company name keywords, include amendments.
- Watch mode (same `watchId` each time) returns only filings that are new since the last call.

**MCP URL:** `https://mcp.apify.com?tools=jacob-droid/sec-form-d-watch`

**Output fields** include `companyName`, `totalAmountSold`, `totalOfferingAmount`, `industryGroup`, `street`, `city`, `state`, `phone`, `executives`, `yearOfIncorporation`, `filedDate` and `filingUrl`.

**Try asking:** "Which companies in California or New York raised at least $2M in the last 3 days? Skip investment funds."

**Price:** $0.004 per filing returned, on your own Apify account. Store page: [SEC Form D Watch](https://apify.com/jacob-droid/sec-form-d-watch).

Setup for Claude, Claude Code, Cursor and VS Code: see the [main README](../../README.md#connect).
