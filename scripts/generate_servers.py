"""Writes servers/<slug>/server.json for every MCP server in this repo.

Run from the repo root: python scripts/generate_servers.py
Registry versions are immutable: bump "version" whenever a server's entry changes.
"""
import json
import os

OWNER = "jacob29-droid"
APIFY_USER = "jacob-droid"
REPO = f"https://github.com/{OWNER}/public-data-watch-mcp"
SCHEMA = "https://static.modelcontextprotocol.io/schemas/2025-12-11/server.schema.json"

SERVERS = [
    {
        "slug": "public-tenders",
        "version": "1.1.0",
        "title": "Public Tender Watch (EU TED, UK, US SAM.gov)",
        "description": "New EU (TED), UK and US federal (SAM.gov) public tenders, filtered by CPV or NAICS code and value",
        "actors": ["ted-tender-watch", "uk-tender-watch", "sam-gov-contract-watch"],
    },
    {
        "slug": "sec-form-d-funding-rounds",
        "version": "1.0.0",
        "title": "SEC Form D Watch - New Funding Rounds",
        "description": "Companies that just raised money, from official SEC Form D filings: amount, industry, executives",
        "actors": ["sec-form-d-watch"],
    },
    {
        "slug": "us-federal-grants",
        "version": "1.0.0",
        "title": "Grants.gov Watch - US Federal Grants",
        "description": "New and forecast US federal grants from the official Grants.gov API, filtered by agency and amount",
        "actors": ["grants-gov-watch"],
    },
    {
        "slug": "us-product-recalls",
        "version": "1.0.0",
        "title": "US Recall Watch - FDA and CPSC Recalls",
        "description": "New US recalls of food, drugs, devices and consumer products, from official FDA and CPSC data",
        "actors": ["us-recall-watch"],
    },
    {
        "slug": "us-new-healthcare-providers",
        "version": "1.0.0",
        "title": "NPI New Provider Watch - New US Healthcare Providers",
        "description": "Newly registered US clinics, practices and clinicians from official CMS NPPES files, by specialty",
        "actors": ["npi-new-provider-watch"],
    },
    {
        "slug": "uk-companies-house",
        "version": "1.0.0",
        "title": "UK Companies House Watch - New Companies and Changes",
        "description": "New UK companies by SIC code and area, plus officer, PSC and filing changes, from Companies House",
        "actors": ["companies-house-watch"],
    },
    {
        "slug": "us-clinical-trials",
        "version": "1.0.0",
        "title": "Clinical Trials Watch - ClinicalTrials.gov",
        "description": "New and updated clinical trials from the official ClinicalTrials.gov API, by condition and sponsor",
        "actors": ["clinical-trials-watch"],
    },
    {
        "slug": "us-federal-contract-awards",
        "version": "1.0.0",
        "title": "Federal Contract Awards Watch - USAspending",
        "description": "New US federal contract awards and who won them, from the official USAspending.gov API",
        "actors": ["federal-contract-awards-watch"],
    },
]


def main() -> None:
    seen = set()
    for s in SERVERS:
        assert len(s["description"]) <= 100, (s["slug"], len(s["description"]))
        assert len(s["title"]) <= 100, (s["slug"], len(s["title"]))
        for a in s["actors"]:  # the registry treats one server under two names as spam
            assert a not in seen, f"{a} is in two servers"
            seen.add(a)
        url = "https://mcp.apify.com?tools=" + ",".join(f"{APIFY_USER}/{a}" for a in s["actors"])
        doc = {
            "$schema": SCHEMA,
            "name": f"io.github.{OWNER}/{s['slug']}",
            "title": s["title"],
            "description": s["description"],
            "version": s["version"],
            "websiteUrl": f"{REPO}/tree/main/servers/{s['slug']}",
            "repository": {"url": REPO, "source": "github", "subfolder": f"servers/{s['slug']}"},
            "remotes": [
                {
                    "type": "streamable-http",
                    "url": url,
                    "headers": [
                        {
                            "name": "Authorization",
                            "description": "Optional. 'Bearer <your Apify API token>'. Leave it out to sign in to Apify with OAuth instead.",
                            "isRequired": False,
                            "isSecret": True,
                        }
                    ],
                }
            ],
        }
        d = os.path.join("servers", s["slug"])
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "server.json"), "w") as f:
            json.dump(doc, f, indent=2)
            f.write("\n")
        print(f'{s["slug"]} {s["version"]} ({len(s["description"])} chars) {url}')


if __name__ == "__main__":
    main()
