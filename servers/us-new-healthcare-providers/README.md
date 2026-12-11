# NPI New Provider Watch MCP: new US healthcare providers

An MCP tool for AI agents that finds **newly registered US healthcare providers**: new clinics, group practices, pharmacies, agencies and clinicians, from the official [CMS NPPES](https://download.cms.gov/nppes/NPI_Files.html) weekly NPI files.

- Tool: `jacob-droid--npi-new-provider-watch`
- Filters: individuals or organizations, state, city, ZIP prefix, specialty keyword or NUCC taxonomy code, primary taxonomy only, name keywords, skip organization subparts, new or updated records, how many weeks back.
- Watch mode (same `watchId` each time) returns only NPIs that are new since the last call.
- No API key needed.

**MCP URL:** `https://mcp.apify.com?tools=jacob-droid/npi-new-provider-watch`

**Output fields** include `npi`, `name`, `entityType`, `primaryTaxonomy`, `enumerationDate`, `practiceCity`, `practiceState`, `practicePhone`, `authorizedOfficialName`, `authorizedOfficialTitle` and `url` (NPI Registry page).

**Try asking:** "Which new physical therapy clinics got an NPI in Texas in the last 2 weeks?"

**Price:** $0.004 per provider returned, on your own Apify account. Store page: [NPI New Provider Watch](https://apify.com/jacob-droid/npi-new-provider-watch).

Setup for Claude, Claude Code, Cursor and VS Code: see the [main README](../../README.md#connect).
