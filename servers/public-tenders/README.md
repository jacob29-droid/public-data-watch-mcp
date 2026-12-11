# Public Tender Watch MCP (EU TED + UK)

Two MCP tools for AI agents that track **new public procurement notices**:

- `jacob-droid--ted-tender-watch`: EU tenders from the official [TED API](https://ted.europa.eu). Filter by CPV code (with sub-codes), buyer country, keyword, notice type, minimum value in EUR, and "still open for bids".
- `jacob-droid--uk-tender-watch`: UK tenders and awards from the official [Find a Tender](https://www.find-tender.service.gov.uk) and [Contracts Finder](https://www.contractsfinder.service.gov.uk) APIs. Filter by CPV code, keyword, region, postcode, buyer name, value in GBP and SME suitability.

Watch mode (pass the same `watchId` each time) returns only notices that are new or changed since the last call.

**MCP URL:** `https://mcp.apify.com?tools=jacob-droid/ted-tender-watch,jacob-droid/uk-tender-watch`

**Output fields** include `title`, `buyerName`, `cpvCodes`, `estimatedValue` / `value`, `tenderDeadline`, `publicationDate` / `publishedAt`, `url`, `winnerName` / `awardedSuppliers` and `changeType` (`new` or `updated`).

**Try asking:** "Find new EU tenders for IT services (CPV 72000000) in Germany and France from the last 7 days, worth over 100,000 EUR." or "Show UK cyber security tenders suitable for SMEs."

**Price:** $0.004 per notice returned, on your own Apify account. Store pages: [EU Tender Watch](https://apify.com/jacob-droid/ted-tender-watch), [UK Tender Watch](https://apify.com/jacob-droid/uk-tender-watch).

Setup for Claude, Claude Code, Cursor and VS Code: see the [main README](../../README.md#connect).
