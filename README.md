# Public Data Watch MCP

MCP tools that let AI agents watch official government data: new **EU, UK and US public tenders**, new **SEC Form D funding rounds**, new **US federal grants and contract awards**, new **FDA and CPSC product recalls**, **newly registered US healthcare providers**, **new UK companies** and **new clinical trials**.

Every tool reads an official source (TED, Find a Tender, Contracts Finder, SAM.gov, SEC EDGAR, Grants.gov, USAspending, openFDA, CPSC, CMS NPPES, Companies House, ClinicalTrials.gov), returns flat JSON with stable field names, and has a **watch mode** that returns only items that are new or changed since the last call. The tools run as [Apify Actors](https://apify.com/jacob-droid) behind Apify's hosted MCP server, so there is nothing to install or host.

| MCP server | Tools | What you get | Official source |
| --- | --- | --- | --- |
| [Public Tender Watch](servers/public-tenders) | `jacob-droid--ted-tender-watch`, `jacob-droid--uk-tender-watch`, `jacob-droid--sam-gov-contract-watch` | New tenders and awards: buyer, title, CPV or NAICS codes, value, set-aside, deadline, links | [TED](https://ted.europa.eu), [Find a Tender](https://www.find-tender.service.gov.uk), [Contracts Finder](https://www.contractsfinder.service.gov.uk), [SAM.gov](https://sam.gov) |
| [SEC Form D Watch](servers/sec-form-d-funding-rounds) | `jacob-droid--sec-form-d-watch` | Companies that just raised money: amount sold, industry, address, phone, executives | [SEC EDGAR](https://www.sec.gov/edgar) |
| [Grants.gov Watch](servers/us-federal-grants) | `jacob-droid--grants-gov-watch` | New and forecast federal grants: award ceiling, total funding, deadline, eligibility, contacts | [Grants.gov](https://www.grants.gov) |
| [US Recall Watch](servers/us-product-recalls) | `jacob-droid--us-recall-watch` | New recalls of food, drugs, medical devices and consumer products: product, reason, class, firm, UPCs | [openFDA](https://open.fda.gov), [CPSC](https://www.cpsc.gov/Recalls) |
| [Federal Contract Awards Watch](servers/us-federal-contract-awards) | `jacob-droid--federal-contract-awards-watch` | New federal contract awards: winner, amount, agency, NAICS, PSC, set-aside | [USAspending.gov](https://www.usaspending.gov) |
| [NPI New Provider Watch](servers/us-new-healthcare-providers) | `jacob-droid--npi-new-provider-watch` | Newly registered clinics, practices and clinicians: specialty, location, NPI Registry link | [CMS NPPES](https://download.cms.gov/nppes/NPI_Files.html) |
| [UK Companies House Watch](servers/uk-companies-house) | `jacob-droid--companies-house-watch` | New UK companies by SIC code and area, and officer, PSC and filing changes | [Companies House](https://developer.company-information.service.gov.uk) |
| [Clinical Trials Watch](servers/us-clinical-trials) | `jacob-droid--clinical-trials-watch` | New and updated trials: sponsor, phase, status, conditions, enrollment, sites | [ClinicalTrials.gov](https://clinicaltrials.gov) |

## Connect

Each server is a plain remote MCP URL (Streamable HTTP). On first use your client opens a browser window to sign in to Apify with OAuth. A free Apify account works.

| Server | URL |
| --- | --- |
| Public Tender Watch | `https://mcp.apify.com?tools=jacob-droid/ted-tender-watch,jacob-droid/uk-tender-watch,jacob-droid/sam-gov-contract-watch` |
| SEC Form D Watch | `https://mcp.apify.com?tools=jacob-droid/sec-form-d-watch` |
| Grants.gov Watch | `https://mcp.apify.com?tools=jacob-droid/grants-gov-watch` |
| US Recall Watch | `https://mcp.apify.com?tools=jacob-droid/us-recall-watch` |
| Federal Contract Awards Watch | `https://mcp.apify.com?tools=jacob-droid/federal-contract-awards-watch` |
| NPI New Provider Watch | `https://mcp.apify.com?tools=jacob-droid/npi-new-provider-watch` |
| UK Companies House Watch | `https://mcp.apify.com?tools=jacob-droid/companies-house-watch` |
| Clinical Trials Watch | `https://mcp.apify.com?tools=jacob-droid/clinical-trials-watch` |

The SAM.gov and Companies House tools need your own free API key from those services, passed as the tool's `apiKey` input. The other tools need no key.

Want several at once? Join the Actor names with commas in one URL:

```text
https://mcp.apify.com?tools=jacob-droid/ted-tender-watch,jacob-droid/uk-tender-watch,jacob-droid/sec-form-d-watch,jacob-droid/grants-gov-watch,jacob-droid/us-recall-watch,jacob-droid/federal-contract-awards-watch,jacob-droid/npi-new-provider-watch,jacob-droid/clinical-trials-watch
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
- "Who won federal IT services contracts (NAICS 541512) over $1M in Virginia in the last 30 days?"
- "Which new physical therapy clinics got an NPI in Texas in the last 2 weeks?"
- "List companies incorporated in Manchester this week with SIC code 62012."
- "Show new industry-sponsored phase 2 or 3 obesity trials posted in the last 14 days."

**Watch mode tip:** ask the agent to pass the same `watchId` (for example `"my-uk-cyber-tenders"`) each time. The tool then returns only items that are new or changed since the previous call with that ID, which makes daily check-ins cheap and noise-free.

## Pricing

The tools are pay per result on Apify: **$0.004 per result** ($4 per 1,000) plus $0.00005 per run, charged to your own Apify account (Companies House: $0.005 per company returned plus $0.001 per company checked). Every tool has a `maxItems` input to cap the cost of a call, and runs stop at your Apify spending limit. Apify's free plan includes monthly platform credit, enough to try every tool.

## Listings

These servers are published to the [official MCP Registry](https://registry.modelcontextprotocol.io) as:

- `io.github.jacob29-droid/public-tenders`
- `io.github.jacob29-droid/sec-form-d-funding-rounds`
- `io.github.jacob29-droid/us-federal-grants`
- `io.github.jacob29-droid/us-product-recalls`
- `io.github.jacob29-droid/us-federal-contract-awards`
- `io.github.jacob29-droid/us-new-healthcare-providers`
- `io.github.jacob29-droid/uk-companies-house`
- `io.github.jacob29-droid/us-clinical-trials`

The `server.json` files in [`servers/`](servers) are the registry entries, written by [`scripts/generate_servers.py`](scripts/generate_servers.py). A GitHub Actions workflow publishes them when they change.

## Notes

- Data comes from public, official sources and is returned as published. Check the original notice or filing before you act on it.
- Not affiliated with or endorsed by the European Union, the UK government, Companies House, the SEC, GSA (SAM.gov), Grants.gov, USAspending.gov, the FDA, the CPSC, CMS or ClinicalTrials.gov.
- Questions or ideas for new data sources: [open an issue](https://github.com/jacob29-droid/public-data-watch-mcp/issues).
