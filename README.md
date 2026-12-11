# Public Data Watch MCP

MCP tools that let AI agents watch official government data: new **EU and UK public tenders**, new **SEC Form D funding rounds**, new **US federal grants** and new **FDA and CPSC product recalls**.

Every tool reads an official API (TED, Find a Tender, Contracts Finder, SEC EDGAR, Grants.gov, openFDA, CPSC), returns flat JSON with stable field names, and has a **watch mode** that returns only items that are new or changed since the last call. The tools run as [Apify Actors](https://apify.com/jacob-droid) behind Apify's hosted MCP server, so there is nothing to install or host.

| MCP server | Tools | What you get | Official source |
| --- | --- | --- | --- |
| [Public Tender Watch](servers/public-tenders) | `jacob-droid--ted-tender-watch`, `jacob-droid--uk-tender-watch` | New tenders and awards: buyer, title, CPV codes, value, deadline, links | [TED](https://ted.europa.eu), [Find a Tender](https://www.find-tender.service.gov.uk), [Contracts Finder](https://www.contractsfinder.service.gov.uk) |
| [SEC Form D Watch](servers/sec-form-d-funding-rounds) | `jacob-droid--sec-form-d-watch` | Companies that just raised money: amount sold, industry, address, phone, executives | [SEC EDGAR](https://www.sec.gov/edgar) |
| [Grants.gov Watch](servers/us-federal-grants) | `jacob-droid--grants-gov-watch` | New and forecast federal grants: award ceiling, total funding, deadline, eligibility, contacts | [Grants.gov](https://www.grants.gov) |
| [US Recall Watch](servers/us-product-recalls) | `jacob-droid--us-recall-watch` | New recalls of food, drugs, medical devices and consumer products: product, reason, class, firm, UPCs | [openFDA](https://open.fda.gov), [CPSC](https://www.cpsc.gov/Recalls) |

## Connect

Each server is a plain remote MCP URL (Streamable HTTP). On first use your client opens a browser window to sign in to Apify with OAuth. A free Apify account works.

| Server | URL |
| --- | --- |
| Public Tender Watch | `https://mcp.apify.com?tools=jacob-droid/ted-tender-watch,jacob-droid/uk-tender-watch` |
| SEC Form D Watch | `https://mcp.apify.com?tools=jacob-droid/sec-form-d-watch` |
| Grants.gov Watch | `https://mcp.apify.com?tools=jacob-droid/grants-gov-watch` |
| US Recall Watch | `https://mcp.apify.com?tools=jacob-droid/us-recall-watch` |

Want several at once? Join the Actor names with commas in one URL:

```text
https://mcp.apify.com?tools=jacob-droid/ted-tender-watch,jacob-droid/uk-tender-watch,jacob-droid/sec-form-d-watch,jacob-droid/grants-gov-watch,jacob-droid/us-recall-watch
```

### Claude (claude.ai and Claude Desktop)

Settings, then Connectors, then **Add custom connector**. Paste one of the URLs above.

### Claude Code

```bash
claude mcp add --transport http public-tenders "https://mcp.apify.com?tools=jacob-droid/ted-tender-watch,jacob-droid/uk-tender-watch"
```

### Cursor (`~/.cursor/mcp.json`)

```json
{
  "mcpServers": {
    "public-tenders": {
      "url": "https://mcp.apify.com?tools=jacob-droid/ted-tender-watch,jacob-droid/uk-tender-watch"
    }
  }
}
```

### VS Code (`.vscode/mcp.json`)

```json
{
  "servers": {
    "public-tenders": {
      "type": "http",
      "url": "https://mcp.apify.com?tools=jacob-droid/ted-tender-watch,jacob-droid/uk-tender-watch"
    }
  }
}
```

### With an API token instead of OAuth

If your client can't do OAuth, send your [Apify API token](https://console.apify.com/settings/integrations) as a header:

```json
{
  "mcpServers": {
    "public-tenders": {
      "url": "https://mcp.apify.com?tools=jacob-droid/ted-tender-watch,jacob-droid/uk-tender-watch",
      "headers": { "Authorization": "Bearer YOUR_APIFY_TOKEN" }
    }
  }
}
```

## Things to ask your agent

- "Find new EU tenders for software development (CPV 72000000) in Germany and France from the last 7 days, worth over 100,000 EUR."
- "Show UK tenders for cyber security that are suitable for SMEs."
- "Which companies in California or New York raised at least $2M in the last 3 days? Skip investment funds."
- "Find posted federal grants about community health that nonprofits can apply for, with an award ceiling over $250,000."
- "Any new Class I food recalls this week? Check for peanut or allergen problems."

**Watch mode tip:** ask the agent to pass the same `watchId` (for example `"my-uk-cyber-tenders"`) each time. The tool then returns only items that are new or changed since the previous call with that ID, which makes daily check-ins cheap and noise-free.

## Pricing

The tools are pay per result on Apify: **$0.004 per result** ($4 per 1,000) plus $0.00005 per run, charged to your own Apify account. Every tool has a `maxItems` input to cap the cost of a call, and runs stop at your Apify spending limit. Apify's free plan includes monthly platform credit, enough to try every tool.

## Listings

These servers are published to the [official MCP Registry](https://registry.modelcontextprotocol.io) as:

- `io.github.jacob29-droid/public-tenders`
- `io.github.jacob29-droid/sec-form-d-funding-rounds`
- `io.github.jacob29-droid/us-federal-grants`
- `io.github.jacob29-droid/us-product-recalls`

The `server.json` files in [`servers/`](servers) are the registry entries. A GitHub Actions workflow publishes them when they change.

## Notes

- Data comes from public, official sources and is returned as published. Check the original notice or filing before you act on it.
- Not affiliated with or endorsed by the European Union, the UK government, the SEC, Grants.gov, the FDA or the CPSC.
- Questions or ideas for new data sources: [open an issue](https://github.com/jacob29-droid/public-data-watch-mcp/issues).
