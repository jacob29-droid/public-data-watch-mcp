# UK Companies House Watch MCP: new companies and changes

An MCP tool for AI agents that reads the official [Companies House API](https://developer.company-information.service.gov.uk):

- Tool: `jacob-droid--companies-house-watch`
- **New companies** mode: newly incorporated UK companies by SIC code, location, name and company type, optionally with their officers.
- **Monitor** mode: watch a list of company numbers for officer, PSC (people with significant control), charge, filing and address changes.
- Watch mode (same `watchId` each time) returns only what is new or changed since the last call.
- Needs your own free Companies House API key, passed as the tool's `apiKey` input (Apify stores it as a secret input). Get one at [developer.company-information.service.gov.uk](https://developer.company-information.service.gov.uk).

**MCP URL:** `https://mcp.apify.com?tools=jacob-droid/companies-house-watch`

**Output fields** include `companyNumber`, `companyName`, `incorporatedOn`, `sicCodes`, `locality`, `postcode`, `companyType` and `url`, plus officers and change details in monitor mode.

**Try asking:** "List companies incorporated in Manchester in the last 7 days with SIC code 62012 (software development)."

**Price:** $0.005 per company returned plus $0.001 per company checked, on your own Apify account. Store page: [UK Companies House Watch](https://apify.com/jacob-droid/companies-house-watch).

Setup for Claude, Claude Code, Cursor and VS Code: see the [main README](../../README.md#connect).
