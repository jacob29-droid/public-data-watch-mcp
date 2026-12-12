# FDA Device Clearance Watch: new 510(k), De Novo and PMA decisions

Get a clean feed of **new FDA medical device clearances and approvals** straight from the official **openFDA API**: **510(k) clearances, De Novo grants and PMA approvals** with the **applicant company, contact name, address and country, device name, FDA product code, device class, regulation number, review panel, submission type, decision date and review time in days**, plus links to the FDA record and the 510(k) summary PDF. Filter by product code, company, keyword, device class, specialty panel and country, and **watch mode** returns only decisions you have not seen yet. Official public API, no API key, no scraping.

## What does it do?

- Reads the openFDA 510(k) and PMA device endpoints for decisions dated in your window, newest first, with every filter applied on the FDA side.
- Returns one flat record per decision with the same fields for 510(k), De Novo and PMA, so one table or one agent prompt covers all three.
- Cuts PMA noise: by default only original PMAs and the supplements that matter (panel-track and 180-day: new indications and major design changes), not the 30-day manufacturing notices.
- Watch mode remembers what it returned. openFDA publishes decisions weekly and often 1-2 weeks after the decision date, so each run re-reads the last 45 days and still returns only what is new: nothing published late is missed.

## Who uses it?

- Medtech sales and business development teams looking for companies that just cleared a device (new product launches need suppliers, distributors, contract manufacturers and consultants).
- Regulatory affairs consultants and CROs prospecting for clients and tracking clearances in their product codes.
- Competitive intelligence teams watching competitors' clearances and review times.
- Investors and analysts following medtech approvals by company or specialty.
- AI agents that answer "what did FDA clear this week in cardiology?" or enrich medtech leads.

## Why this Actor

| | This Actor | Typical scraper |
|---|---|---|
| Source | Official openFDA API (510(k) + PMA) | Scraped FDA search pages |
| Coverage | 510(k), De Novo and PMA in one feed | Usually 510(k) only |
| Late data | Re-reads 45 days, returns only new | Misses decisions published late |
| PMA noise | Skips 30-day notices by default | Every supplement |
| Cost | Pay per decision | Monthly subscriptions |

## How to use it

1. Pick decision types, and optionally product codes, companies, keywords, device classes, panels or countries (or leave them empty for every new decision).
2. Run it once to get the last 30 days.
3. Add a daily or weekly schedule: each run returns only decisions not returned before.
4. Send new clearances to email, Slack, Google Sheets, your CRM or an AI agent.

### Example input

```json
{
  "sources": [
    "510k",
    "denovo",
    "pma"
  ],
  "panels": [
    "RA",
    "CV"
  ],
  "deviceClasses": [
    "2",
    "3"
  ],
  "pmaScope": "major",
  "lookbackDays": 30,
  "watchMode": true
}
```

### Input fields

- **sources**: 510k, denovo, pma (default all three).
- **productCodes**: Three-letter FDA product codes, e.g. QIH, DQY, LLZ.
- **applicants / keywords**: Company names and device name words or phrases, any of them (phrase match).
- **deviceClasses / panels**: FDA risk class (1, 2, 3) and specialty panel codes (RA radiology, CV cardiovascular, OR orthopedic...).
- **countries / clearanceTypes**: Applicant country codes and 510(k) types (Traditional, Special, Abbreviated). 510(k) and De Novo only.
- **pmaScope**: originals, major (default: originals plus panel-track and 180-day supplements) or all.
- **lookbackDays**: Days covered by the first run (default 30).
- **maxItems**: Hard cap on results (and cost) per run.
- **openFdaApiKey**: Optional free openFDA key for higher rate limits. Not needed.

## Output

Each dataset item is one FDA decision. `source` is 510(k), De Novo, PMA or PMA supplement; `reviewDays` is the days from FDA receipt to decision; `documentUrl` links the 510(k) summary or De Novo decision summary PDF when FDA publishes one. Example (a real 510(k) clearance):

```json
{
  "changeType": "new",
  "source": "510(k)",
  "submissionNumber": "K262499",
  "deviceName": "B-Right Views (v2)",
  "genericName": "Automated Radiological Image Processing Software",
  "applicant": "Brightheart",
  "contact": "Christophe Gardella",
  "street": "7-11 Blvd. Haussmann",
  "city": "Paris",
  "state": null,
  "postalCode": "75009",
  "country": "FR",
  "productCode": "QIH",
  "deviceClass": "2",
  "regulationNumber": "892.2050",
  "medicalSpecialty": "Radiology",
  "panel": "Radiology",
  "reviewPanel": "Radiology",
  "submissionType": "Traditional",
  "supplementReason": null,
  "decisionCode": "SESE",
  "decision": "Substantially equivalent (cleared)",
  "decisionDate": "2026-11-27",
  "dateReceived": "2026-07-20",
  "reviewDays": 130,
  "thirdPartyReview": false,
  "expeditedReview": false,
  "summaryType": "Summary",
  "approvalStatement": null,
  "pmaNumber": null,
  "supplementNumber": null,
  "url": "https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfpmn/pmn.cfm?ID=K262499",
  "documentUrl": "https://www.accessdata.fda.gov/cdrh_docs/pdf26/K262499.pdf",
  "firstSeenAt": "2026-12-12T09:00:00Z",
  "scrapedAt": "2026-12-12T09:00:00Z"
}
```

You can download results as JSON, CSV, Excel, XML or HTML, or read them from the API. A run summary (counts of new, updated and skipped items) is saved to the key-value store under `OUTPUT`.

## Watch mode: get only what is new

The first run of a watch returns decisions dated in the last `lookbackDays` days. Later runs re-read the 45 days before the previous complete run (openFDA adds decisions weekly, often 1-2 weeks after the decision date) and return only decisions not returned before.

- Each result has `changeType`: `new` (first time seen) or `updated` (a tracked field changed since the last run).
- Memory is kept per set of filters in a named key-value store. Set **Watch ID** to share or name a watch, or **Reset watch memory** to start over.
- Schedule the Actor (for example daily at 7:00) in Apify Console > Schedules, and add a webhook, Slack, email or Google Sheets integration to receive new items automatically.
- If a run stops early (max results or spending limit), the watch does not move forward, so the next run picks up the matching items that were not delivered yet.

## Pricing

Pay per event: **$4 per 1,000 decisions** returned ($0.004 each), plus Apify's small per-run start fee. FDA clears about 250-300 510(k)s a month, so even an unfiltered weekly watch of every 510(k), De Novo and major PMA decision costs roughly $1-1.50 a month, and a watch on a few product codes or competitors a few cents.

You only pay for results that are delivered. Runs with nothing new cost almost nothing, which makes daily scheduled watches cheap. Set a maximum cost per run in the run options and the Actor stops cleanly when it is reached.

## Use it with AI agents (MCP)

This Actor works as a tool for Claude, Cursor, ChatGPT and other MCP clients through the Apify MCP server. Its input fields are documented for agents, and the output is flat JSON with stable field names.

```json
{
  "mcpServers": {
    "apify": {
      "url": "https://mcp.apify.com/?tools=jacob-droid/fda-device-clearance-watch"
    }
  }
}
```

Example prompt: *"List the FDA 510(k) clearances and De Novo grants in radiology from the last 30 days for AI image processing software (product code QIH), with the applicant, country and review time."*

## Use it from code

```python
from apify_client import ApifyClient

client = ApifyClient("<YOUR_APIFY_TOKEN>")
run = client.actor("jacob-droid/fda-device-clearance-watch").call(run_input={"sources": ["510k", "denovo", "pma"], "panels": ["RA", "CV"], "deviceClasses": ["2", "3"], "pmaScope": "major", "lookbackDays": 30, "watchMode": true})
for item in client.dataset(run["defaultDatasetId"]).iterate_items():
    print(item)
```

## FAQ

**Is this the official data?**  
Yes. It uses openFDA, the FDA's public API, which publishes the same 510(k), De Novo and PMA records as FDA's own databases.

**Do I need an API key?**  
No. openFDA works without a key. A free key only raises the daily request limit.

**Why is the newest decision a week or two old?**  
openFDA reloads device decisions about weekly, and FDA posts decisions after they are made. The Actor reports the FDA data date in the run summary (fdaDataLastUpdated) and keeps re-reading recent weeks so late additions are not missed.

**Where are De Novo grants?**  
FDA stores them with 510(k)s (numbers starting with DEN). Pick only De Novo in Decision types to get just those.

**Does it include predicate devices?**  
No. openFDA does not publish predicate device numbers. They are in the 510(k) summary PDF linked in documentUrl.

**Can I run several watches?**  
Yes. Each set of filters has its own memory, or set a Watch ID. Create one task per client, competitor list or product area.

## Data source and terms

Data comes from [openFDA](https://open.fda.gov/apis/device/) (device 510(k) and PMA endpoints) of the US Food and Drug Administration. openFDA data is public domain; FDA notes it should not be relied on for medical decisions.

This Actor is independent and is not affiliated with or endorsed by the data provider. Check the provider's terms before reusing the data.

## Feedback

Found a bug or need a field that is missing? Open an issue on the Actor's Issues tab and it will be looked at quickly.
