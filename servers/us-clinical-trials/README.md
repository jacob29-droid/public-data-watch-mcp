# Clinical Trials Watch MCP: ClinicalTrials.gov

An MCP tool for AI agents that tracks **new and updated clinical trials** from the official [ClinicalTrials.gov](https://clinicaltrials.gov) API (v2).

- Tool: `jacob-droid--clinical-trials-watch`
- Filters: keyword, condition, intervention or drug, sponsor, location, recruitment status, phase, study type, sponsor class (industry, NIH, other), minimum enrollment, include study sites.
- Watch mode (same `watchId` each time) returns only studies that are new or changed since the last call.
- No API key needed.

**MCP URL:** `https://mcp.apify.com?tools=jacob-droid/clinical-trials-watch`

**Output fields** include `nctId`, `title`, `overallStatus`, `phases`, `leadSponsor`, `sponsorClass`, `conditions`, `enrollment`, `startDate`, `firstPostedDate`, `locationCount`, `countries`, `changeType` and `url`.

**Try asking:** "Show new industry-sponsored phase 2 or 3 trials for obesity posted in the last 14 days."

**Price:** $0.004 per study returned, on your own Apify account. Store page: [Clinical Trials Watch](https://apify.com/jacob-droid/clinical-trials-watch).

Setup for Claude, Claude Code, Cursor and VS Code: see the [main README](../../README.md#connect).
