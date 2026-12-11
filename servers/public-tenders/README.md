# Public Tender Watch MCP (EU TED, UK, US SAM.gov)

Three MCP tools for AI agents that track **new public procurement notices**:

- `jacob-droid--ted-tender-watch`: EU tenders from the official [TED API](https://ted.europa.eu). Filter by CPV code (with sub-codes), buyer country, keyword, notice type, minimum value in EUR, and "still open for bids".
- `jacob-droid--uk-tender-watch`: UK tenders and awards from the official [Find a Tender](https://www.find-tender.service.gov.uk) and [Contracts Finder](https://www.contractsfinder.service.gov.uk) APIs. Filter by CPV code, keyword, region, postcode, buyer name, value in GBP and SME suitability.
- `jacob-droid--sam-gov-contract-watch`: new and amended US federal contract opportunities from the official [SAM.gov](https://sam.gov) Opportunities API. Filter by notice type, NAICS, PSC, set-aside, state, agency and keyword. Needs your own free SAM.gov API key, passed as the `apiKey` input.

Watch mode (pass the same `watchId` each time) returns only notices that are new or changed since the last call.

**MCP URL:** `https://mcp.apify.com?tools=jacob-droid/ted-tender-watch,jacob-droid/uk-tender-watch,jacob-droid/sam-gov-contract-watch`

**Output fields** include `title`, `buyerName`, `cpvCodes`, `estimatedValue` / `value`, `tenderDeadline`, `publicationDate` / `publishedAt`, `url`, `winnerName` / `awardedSuppliers`, `naicsCode` and `setAside` (SAM.gov), and `changeType` (`new` or `updated`).

**Try asking:** "Find new EU tenders for IT services (CPV 72000000) in Germany and France from the last 7 days, worth over 100,000 EUR." or "Show UK cyber security tenders suitable for SMEs." or "Find new small-business set-aside SAM.gov solicitations for NAICS 541512."

**Price:** $0.004 per notice returned, on your own Apify account. Store pages: [EU Tender Watch](https://apify.com/jacob-droid/ted-tender-watch), [UK Tender Watch](https://apify.com/jacob-droid/uk-tender-watch), [SAM.gov Contract Watch](https://apify.com/jacob-droid/sam-gov-contract-watch).

Setup for Claude, Claude Code, Cursor and VS Code: see the [main README](../../README.md#connect).
