"""FDA Device Clearance Watch: new FDA medical device decisions from openFDA.

Sources (public openFDA API, no key needed; an optional key raises the rate limits):
- /device/510k.json  510(k) clearances and De Novo grants (De Novo numbers start with DEN).
- /device/pma.json   PMA approvals: original PMAs and PMA supplements.

Each source is queried with the user's filters applied server-side (openFDA search syntax), for
decisions dated inside the watch window, newest first, paged with skip/limit. openFDA reloads its
device data about weekly and decisions can appear a week or two after their decision date, so
later watch runs re-read OVERLAP_DAYS before the last complete run; watch mode drops what was
already delivered.
"""

from __future__ import annotations

import os
import re
from datetime import date, datetime, timedelta, timezone
from typing import Any
from urllib.parse import quote

from apify import Actor

from .watch import Emitter, Http, WatchState, finish, watch_key

BASE = 'https://api.fda.gov/device'
PAGE_SIZE = int(os.environ.get('FDA_PAGE_SIZE') or 1000)   # openFDA maximum per request
MAX_SKIP = 25000          # openFDA rejects skip above 25,000
MAX_PAGES = int(os.environ.get('FDA_MAX_PAGES') or 26)
MIN_INTERVAL = 0.3        # openFDA allows 240 requests/minute without a key
OVERLAP_DAYS = 45         # decisions show up in openFDA late; re-read this far back on later runs
STATEMENT_LIMIT = 2000

SOURCES = {'510k', 'denovo', 'pma'}
DEVICE_CLASSES = {'1', '2', '3', 'U', 'N', 'F'}
MAJOR_PMA_TYPES = {'', 'panel track', 'normal 180 day track', 'normal 180 day track no user fee'}

PANELS = {
    'AN': 'Anesthesiology', 'CV': 'Cardiovascular', 'CH': 'Clinical Chemistry', 'DE': 'Dental',
    'EN': 'Ear, Nose, Throat', 'GU': 'Gastroenterology, Urology', 'HO': 'General Hospital', 'HE': 'Hematology',
    'IM': 'Immunology', 'MI': 'Microbiology', 'NE': 'Neurology', 'OB': 'Obstetrics/Gynecology',
    'OP': 'Ophthalmic', 'OR': 'Orthopedic', 'PA': 'Pathology', 'PM': 'Physical Medicine', 'RA': 'Radiology',
    'SU': 'General, Plastic Surgery', 'TX': 'Clinical Toxicology', 'MG': 'Medical Genetics',
}
DECISIONS = {
    'SESE': 'Substantially equivalent (cleared)', 'SESD': 'Substantially equivalent with drug',
    'SESK': 'Substantially equivalent (kit)', 'SESP': 'Substantially equivalent (postmarket surveillance required)',
    'SESU': 'Substantially equivalent (with limitations)', 'SEKD': 'Substantially equivalent (kit with drug)',
    'SN': 'Substantially equivalent (for some indications)', 'DENG': 'De Novo granted',
    'APPR': 'Approved', 'OK30': '30-day notice accepted', 'APWD': 'Approved (with conditions)',
}


def clean(value: Any) -> str | None:
    s = re.sub(r'\s+', ' ', str(value or '')).strip()
    return None if not s or s.lower() == 'unknown' else s


def cap(value: Any, limit: int) -> str | None:
    s = clean(value)
    return s if s is None or len(s) <= limit else s[: limit - 1].rstrip() + '…'


def listing(inp: dict[str, Any], key: str) -> list[str]:
    raw = inp.get(key) or []
    if isinstance(raw, str):
        raw = raw.split(',')
    return [str(v).strip() for v in raw if str(v).strip()]


def term(value: str) -> str:
    """User text made safe for an openFDA search phrase."""
    return re.sub(r'\s+', ' ', re.sub(r'[^0-9A-Za-z .&\'/-]', ' ', value)).strip()


def any_of(field: str, values: list[str], phrase: bool = False) -> str:
    vals = [f'"{v}"' if phrase or ' ' in v else v for v in values]
    return f'{field}:{vals[0]}' if len(vals) == 1 else f'{field}:(' + ' OR '.join(vals) + ')'


def ymd(d: date) -> str:
    return d.strftime('%Y%m%d')


def search_for(kind: str, inp: dict[str, Any], since: date, until: date) -> str:
    """openFDA search expression for one endpoint ('510k' covers De Novo too)."""
    parts = [f'decision_date:[{ymd(since)} TO {ymd(until)}]']
    if kind == 'denovo':
        parts.append('k_number:DEN*')
    if codes := [c.upper() for c in listing(inp, 'productCodes') if re.fullmatch(r'[A-Za-z0-9]{3}', c)]:
        parts.append(any_of('product_code', codes))
    if classes := [c for c in (str(x).strip().upper() for x in listing(inp, 'deviceClasses')) if c in DEVICE_CLASSES]:
        parts.append(any_of('openfda.device_class', classes))
    if panels := [p.upper() for p in listing(inp, 'panels') if p.upper() in PANELS]:
        if kind == 'pma':
            parts.append(any_of('advisory_committee', panels))
        else:
            parts.append(f'({any_of("advisory_committee", panels)} OR {any_of("review_advisory_committee", panels)})')
    if applicants := [t for t in (term(a) for a in listing(inp, 'applicants')) if t]:
        parts.append(any_of('applicant', applicants, phrase=True))
    if keywords := [t for t in (term(k) for k in listing(inp, 'keywords')) if t]:
        name_fields = ['trade_name', 'generic_name'] if kind == 'pma' else ['device_name']
        ors = [any_of(f, keywords, phrase=True) for f in [*name_fields, 'openfda.device_name']]
        parts.append('(' + ' OR '.join(ors) + ')')
    if kind != 'pma':
        if countries := [c.upper() for c in listing(inp, 'countries') if re.fullmatch(r'[A-Za-z]{2}', c)]:
            parts.append(any_of('country_code', countries))
        if types := [t for t in (term(x) for x in listing(inp, 'clearanceTypes')) if t]:
            parts.append(any_of('clearance_type', types, phrase=True))
    return ' AND '.join(parts)


def url_for(kind: str, search: str, skip: int, api_key: str | None) -> str:
    endpoint = 'pma' if kind == 'pma' else '510k'
    q = quote(search, safe=':[]()*"/\'-.').replace('%20', '+')
    url = f'{BASE}/{endpoint}.json?search={q}&sort=decision_date:desc&limit={PAGE_SIZE}&skip={skip}'
    return f'{url}&api_key={quote(api_key)}' if api_key else url


def iso(d: Any) -> str | None:
    s = str(d or '')
    if re.fullmatch(r'\d{8}', s):
        return f'{s[:4]}-{s[4:6]}-{s[6:]}'
    return s or None


def days_between(a: str | None, b: str | None) -> int | None:
    try:
        return (date.fromisoformat(b) - date.fromisoformat(a)).days  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return None


def join(*parts: Any) -> str | None:
    return clean(', '.join(p.rstrip(', ') for p in (clean(x) for x in parts) if p))


def pdf_folder(number: str) -> str | None:
    """K263887 -> pdf26, K051234 -> pdf5 (FDA's own folder naming); older numbers get no link."""
    m = re.fullmatch(r'K(\d{2})\d{4}', number)
    if not m:
        return None
    yy = int(m.group(1))
    return f'pdf{yy}' if 2 <= yy <= 50 else None


def build_510k(r: dict[str, Any]) -> dict[str, Any]:
    num = str(r.get('k_number') or '').strip().upper()
    ofda = r.get('openfda') or {}
    denovo = num.startswith('DEN')
    code = r.get('decision_code')
    received, decided = iso(r.get('date_received')), iso(r.get('decision_date'))
    panel_code = r.get('advisory_committee') or r.get('review_advisory_committee')
    summary = clean(r.get('statement_or_summary'))
    if denovo:
        url = f'https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfpmn/denovo.cfm?id={num}'
        doc = f'https://www.accessdata.fda.gov/cdrh_docs/reviews/{num}.pdf'
    else:
        url = f'https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfpmn/pmn.cfm?ID={num}'
        folder = pdf_folder(num)
        doc = f'https://www.accessdata.fda.gov/cdrh_docs/{folder}/{num}.pdf' if folder and summary else None
    return {
        'source': 'De Novo' if denovo else '510(k)',
        'submissionNumber': num,
        'deviceName': clean(r.get('device_name')),
        'genericName': clean(ofda.get('device_name')),
        'applicant': clean(r.get('applicant')),
        'contact': clean(r.get('contact')),
        'street': join(r.get('address_1'), r.get('address_2')),
        'city': clean(r.get('city')),
        'state': clean(r.get('state')),
        'postalCode': clean(r.get('zip_code') or r.get('postal_code')),
        'country': clean(r.get('country_code')),
        'productCode': clean(r.get('product_code')),
        'deviceClass': clean(ofda.get('device_class')),
        'regulationNumber': clean(ofda.get('regulation_number')),
        'medicalSpecialty': clean(ofda.get('medical_specialty_description')),
        'panel': PANELS.get(str(panel_code or '').upper()) or clean(r.get('advisory_committee_description')),
        'reviewPanel': PANELS.get(str(r.get('review_advisory_committee') or '').upper()),
        'submissionType': clean(r.get('clearance_type')),
        'supplementReason': None,
        'decisionCode': code,
        'decision': DECISIONS.get(str(code)) or clean(r.get('decision_description')),
        'decisionDate': decided,
        'dateReceived': received,
        'reviewDays': days_between(received, decided),
        'thirdPartyReview': r.get('third_party_flag') == 'Y',
        'expeditedReview': r.get('expedited_review_flag') == 'Y',
        'summaryType': summary,
        'approvalStatement': None,
        'pmaNumber': None,
        'supplementNumber': None,
        'url': url,
        'documentUrl': doc,
    }


def build_pma(r: dict[str, Any]) -> dict[str, Any]:
    pma = str(r.get('pma_number') or '').strip().upper()
    supp = str(r.get('supplement_number') or '').strip().upper()
    num = pma + supp
    ofda = r.get('openfda') or {}
    code = r.get('decision_code')
    received, decided = iso(r.get('date_received')), iso(r.get('decision_date'))
    zip_code = '-'.join(z for z in (clean(r.get('zip')), clean(r.get('zip_ext'))) if z) or None
    return {
        'source': 'PMA supplement' if supp else 'PMA',
        'submissionNumber': num,
        'deviceName': clean(r.get('trade_name')),
        'genericName': clean(r.get('generic_name')) or clean(ofda.get('device_name')),
        'applicant': clean(r.get('applicant')),
        'contact': None,
        'street': join(r.get('street_1'), r.get('street_2')),
        'city': clean(r.get('city')),
        'state': clean(r.get('state')),
        'postalCode': zip_code,
        'country': 'US' if clean(r.get('state')) else None,
        'productCode': clean(r.get('product_code')),
        'deviceClass': clean(ofda.get('device_class')) or '3',
        'regulationNumber': clean(ofda.get('regulation_number')),
        'medicalSpecialty': clean(ofda.get('medical_specialty_description')),
        'panel': PANELS.get(str(r.get('advisory_committee') or '').upper()) or clean(r.get('advisory_committee_description')),
        'reviewPanel': None,
        'submissionType': clean(r.get('supplement_type')) or ('Supplement' if supp else 'Original PMA'),
        'supplementReason': clean(r.get('supplement_reason')),
        'decisionCode': code,
        'decision': DECISIONS.get(str(code)) or clean(code),
        'decisionDate': decided,
        'dateReceived': received,
        'reviewDays': days_between(received, decided),
        'thirdPartyReview': False,
        'expeditedReview': r.get('expedited_review_flag') == 'Y',
        'summaryType': None,
        'approvalStatement': cap(r.get('ao_statement'), STATEMENT_LIMIT),
        'pmaNumber': pma,
        'supplementNumber': supp or None,
        'url': f'https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfpma/pma.cfm?id={num}',
        'documentUrl': None,
    }


def keep_pma(r: dict[str, Any], scope: str) -> bool:
    if scope == 'all':
        return True
    if not str(r.get('supplement_number') or '').strip():
        return True
    return scope == 'major' and str(r.get('supplement_type') or '').strip().lower() in MAJOR_PMA_TYPES


def tracked(item: dict[str, Any]) -> dict[str, Any]:
    return {k: item.get(k) for k in ('decisionCode', 'decisionDate', 'deviceName', 'applicant', 'productCode',
                                     'deviceClass')}


async def fetch(http: Http, url: str) -> dict[str, Any]:
    resp = await http.request('GET', url)
    if resp.status_code == 404:  # openFDA answers 404 NOT_FOUND when nothing matches
        return {'results': [], 'meta': {'results': {'total': 0}}}
    if resp.status_code >= 400:
        raise RuntimeError(f'openFDA -> {resp.status_code}: {resp.text[:500]}')
    return resp.json()


def day(iso_ts: str | None) -> date | None:
    try:
        return datetime.fromisoformat(str(iso_ts).replace('Z', '+00:00')).date()
    except ValueError:
        return None


async def main() -> None:
    async with Actor:
        inp: dict[str, Any] = await Actor.get_input() or {}
        sources = [s for s in (str(x).strip().lower().replace('(', '').replace(')', '')
                               for x in (inp.get('sources') or ['510k', 'denovo', 'pma'])) if s in SOURCES]
        if not sources:
            raise ValueError('Pick at least one source: 510k, denovo or pma.')
        scope = str(inp.get('pmaScope') or 'major').lower()
        scope = scope if scope in {'originals', 'major', 'all'} else 'major'
        watch = inp.get('watchMode', True)
        max_items = int(inp.get('maxItems') or 500)
        lookback = max(1, int(inp.get('lookbackDays') or 30))
        api_key = (inp.get('openFdaApiKey') or os.environ.get('OPENFDA_API_KEY') or '').strip() or None

        filters = {'sources': sorted(sources), 'pmaScope': scope, **{k: inp.get(k) for k in (
            'productCodes', 'deviceClasses', 'panels', 'applicants', 'keywords', 'countries', 'clearanceTypes')}}
        state = await WatchState.open('fda-device-clearance-watch-state', watch_key(inp.get('watchId'), filters),
                                      enabled=watch, reset=bool(inp.get('resetWatch')))

        today = datetime.now(timezone.utc).date()
        cutoff_s = state.extra.get('cutoff') if watch else None
        if not cutoff_s:
            cutoff_s = (today - timedelta(days=lookback - 1)).isoformat()
            if watch:
                state.extra['cutoff'] = cutoff_s
        cutoff = date.fromisoformat(cutoff_s)
        since = cutoff
        last = day(state.last_run_at) if watch else None
        if last:
            since = max(cutoff, last - timedelta(days=OVERLAP_DAYS))

        # One query on the 510(k) endpoint covers both 510(k) and De Novo.
        queries: list[str] = []
        if '510k' in sources:
            queries.append('510k')
        elif 'denovo' in sources:
            queries.append('denovo')
        if 'pma' in sources:
            queries.append('pma')

        emitter = Emitter(state, max_items)
        stats: dict[str, Any] = {'recordsRead': 0, 'requests': 0, 'filteredOut': 0, 'matching': {}}
        async with Http(min_interval=MIN_INTERVAL) as http:
            for kind in queries:
                search = search_for(kind, inp, since, today)
                Actor.log.info(f'openFDA {kind}: {search}')
                skip = 0
                for _ in range(MAX_PAGES):
                    data = await fetch(http, url_for(kind, search, skip, api_key))
                    stats['requests'] += 1
                    meta = data.get('meta') or {}
                    rows = data.get('results') or []
                    if skip == 0:
                        total = (meta.get('results') or {}).get('total', 0)
                        stats['matching'][kind] = total
                        if meta.get('last_updated'):
                            stats['fdaDataLastUpdated'] = meta['last_updated']
                        Actor.log.info(f'openFDA {kind}: {total} decisions since {since} match the filters '
                                       f'(FDA data last updated {meta.get("last_updated")}).')
                    stats['recordsRead'] += len(rows)
                    for r in rows:
                        if emitter.done:
                            break
                        if kind == 'pma':
                            if not keep_pma(r, scope):
                                stats['filteredOut'] += 1
                                continue
                            item = build_pma(r)
                        else:
                            item = build_510k(r)
                            wanted = 'denovo' if item['source'] == 'De Novo' else '510k'
                            if wanted not in sources:
                                stats['filteredOut'] += 1
                                continue
                        if not item['submissionNumber']:
                            continue
                        await emitter.offer(item['submissionNumber'], item, tracked(item))
                    skip += len(rows)
                    total = (meta.get('results') or {}).get('total', 0)
                    if emitter.done or not rows or skip >= total:
                        break
                    if skip > MAX_SKIP:
                        Actor.log.warning(f'openFDA allows reading at most {MAX_SKIP} records per query; narrow '
                                          'the filters or the window. The next run continues the same window.')
                        emitter.incomplete = True
                        break
                else:
                    emitter.incomplete = True
                if emitter.done:
                    break

        await finish(state, emitter, {**stats, 'sources': sources, 'pmaScope': scope,
                                      'since': since.isoformat(), 'until': today.isoformat()})
