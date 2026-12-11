# Grants.gov Watch MCP: US federal grants

An MCP tool for AI agents that tracks **new and forecast US federal grant opportunities** from the official [Grants.gov](https://www.grants.gov) API.

- Tool: `jacob-droid--grants-gov-watch`
- Filters: keyword, status (posted, forecasted), agency, funding category, eligible applicant type, funding instrument, Assistance Listing (CFDA) number, minimum award ceiling, minimum total funding, skip cost sharing, exclude keywords.
- Watch mode (same `watchId` each time) returns only grants that are new or changed since the last call.

**MCP URL:** `https://mcp.apify.com?tools=jacob-droid/grants-gov-watch`

**Output fields** include `title`, `agencyName`, `awardCeiling`, `awardFloor`, `estimatedTotalFunding`, `closeDate`, `eligibleApplicants`, `costSharingRequired`, `contactEmail`, `description` and `url`.

**Try asking:** "Find posted federal grants about community health that nonprofits can apply for, with an award ceiling over $250,000."

**Price:** $0.004 per grant returned, on your own Apify account. Store page: [Grants.gov Watch](https://apify.com/jacob-droid/grants-gov-watch).

Setup for Claude, Claude Code, Cursor and VS Code: see the [main README](../../README.md#connect).
