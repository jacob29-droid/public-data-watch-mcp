"""Shared helpers: watch-mode state, charging-aware output, and a polite HTTP client.

Watch mode keeps a fingerprint of every item it has already returned in a *named*
key-value store (named stores outlive individual runs), so a scheduled run only
returns items that are new or whose tracked fields changed since the last run.
"""

from __future__ import annotations

import asyncio
import hashlib
import json
from datetime import datetime, timezone
from typing import Any

import httpx
from apify import Actor

DEFAULT_EVENT = 'apify-default-dataset-item'
USER_AGENT = 'Mozilla/5.0 (compatible; ApifyActor/1.0; +https://apify.com)'


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace('+00:00', 'Z')


def fingerprint(data: Any) -> str:
    raw = json.dumps(data, sort_keys=True, ensure_ascii=False, default=str)
    return hashlib.sha1(raw.encode('utf-8')).hexdigest()[:16]


def watch_key(watch_id: str | None, filters: dict[str, Any]) -> str:
    """Key-value store keys allow a-zA-Z0-9!-_.'() and up to 256 chars."""
    if watch_id:
        safe = ''.join(ch if ch.isalnum() or ch in '-_.' else '-' for ch in watch_id)[:200]
        return f'watch-{safe}'
    return f'watch-{fingerprint(filters)}'


class WatchState:
    """Remembers which items were already returned, and in what version."""

    def __init__(self, store: Any, key: str, data: dict[str, Any], enabled: bool, max_entries: int) -> None:
        self._store = store
        self._key = key
        self._enabled = enabled
        self._max_entries = max_entries
        self.seen: dict[str, dict[str, str]] = data.get('seen', {})
        self.last_run_at: str | None = data.get('lastRunAt')
        self.extra: dict[str, Any] = data.get('extra', {})

    @classmethod
    async def open(cls, store_name: str, key: str, *, enabled: bool, reset: bool = False,
                   max_entries: int = 50_000) -> WatchState:
        store = await Actor.open_key_value_store(name=store_name)
        data: dict[str, Any] = {}
        if enabled and not reset:
            data = await store.get_value(key) or {}
        Actor.log.info(
            f'Watch mode {"ON" if enabled else "OFF"}; state "{store_name}/{key}" '
            f'holds {len(data.get("seen", {}))} known items; last run {data.get("lastRunAt") or "never"}.'
        )
        return cls(store, key, data, enabled, max_entries)

    @property
    def is_first_run(self) -> bool:
        return self.last_run_at is None

    def classify(self, item_id: str, fp: str) -> str | None:
        """Return 'new', 'updated' or None (unchanged, skip)."""
        if not self._enabled:
            return 'new'
        prev = self.seen.get(item_id)
        if prev is None:
            return 'new'
        if prev.get('fp') != fp:
            return 'updated'
        return None

    def first_seen(self, item_id: str) -> str | None:
        prev = self.seen.get(item_id)
        return prev.get('first') if prev else None

    def mark(self, item_id: str, fp: str) -> None:
        prev = self.seen.pop(item_id, None)
        self.seen[item_id] = {'fp': fp, 'first': (prev or {}).get('first') or utc_now_iso()}

    async def save(self, advance: bool = True) -> None:
        """Persist the watch state.

        With advance=False (the run stopped early, or the source had more data than was read), the
        previous lastRunAt is kept, so the next run reads the same time window again and returns
        whatever was not delivered this time. Delivered items are remembered either way.
        """
        if not self._enabled:
            return
        # Keep the most recently touched entries (dicts keep insertion order).
        if len(self.seen) > self._max_entries:
            keys = list(self.seen)[-self._max_entries:]
            self.seen = {k: self.seen[k] for k in keys}
        await self._store.set_value(self._key, {
            'lastRunAt': utc_now_iso() if advance else self.last_run_at,
            'seen': self.seen,
            'extra': self.extra,
        })


class Emitter:
    """Pushes results, charges the pay-per-event result event, and stops at limits."""

    def __init__(self, state: WatchState, max_items: int, event_name: str = DEFAULT_EVENT) -> None:
        self.state = state
        self.event_name = event_name
        self.max_items = max_items
        self.pushed = 0
        self.new = 0
        self.updated = 0
        self.skipped = 0
        self.stopped_reason: str | None = None
        # Set by the Actor when the source had more matching data than this run read (page caps etc.).
        self.incomplete = False

    @property
    def done(self) -> bool:
        return self.stopped_reason is not None

    async def offer(self, item_id: str, item: dict[str, Any], tracked: Any) -> None:
        """Push the item if it's new or changed. `tracked` is what counts as a change."""
        if self.done:
            return
        fp = fingerprint(tracked)
        change = self.state.classify(item_id, fp)
        if change is None:
            self.skipped += 1
            return
        # Limits are checked only when there is something left to deliver, so a run that ends exactly
        # at a limit still counts as complete.
        if self.pushed >= self.max_items:
            self._stop(f'maxItems ({self.max_items}) reached.')
            return
        left = Actor.get_charging_manager().calculate_max_event_charge_count_within_limit(self.event_name)
        if left is not None and left <= 0:
            self._stop('Spending limit for this run reached.')
            return
        now = utc_now_iso()
        record = {
            'changeType': change,
            **item,
            'firstSeenAt': self.state.first_seen(item_id) or now,
            'scrapedAt': now,
        }
        # With the default event, the SDK charges the synthetic `apify-default-dataset-item`
        # event on push by itself; a custom event name is charged explicitly instead.
        if self.event_name == DEFAULT_EVENT:
            result = await Actor.push_data(record)
        else:
            result = await Actor.push_data(record, charged_event_name=self.event_name)
        # Only remember the item once it was actually delivered, so nothing is lost
        # if the run stops early; it will come back on the next run instead.
        self.state.mark(item_id, fp)
        self.pushed += 1
        if change == 'new':
            self.new += 1
        else:
            self.updated += 1
        if result is not None and result.event_charge_limit_reached:
            self._stop('Spending limit for this run reached.')

    def _stop(self, reason: str) -> None:
        self.stopped_reason = reason
        Actor.log.info(f'Stopping: {reason} Anything not delivered will be returned by the next run.')

    def summary(self) -> dict[str, Any]:
        return {
            'itemsReturned': self.pushed,
            'newItems': self.new,
            'updatedItems': self.updated,
            'unchangedSkipped': self.skipped,
            'stoppedEarly': self.stopped_reason,
            'finishedAt': utc_now_iso(),
        }


async def finish(state: WatchState, emitter: Emitter, extra: dict[str, Any] | None = None) -> None:
    complete = emitter.stopped_reason is None and not emitter.incomplete
    await state.save(advance=complete)
    summary = {**emitter.summary(), 'complete': complete, **(extra or {})}
    await Actor.set_value('OUTPUT', summary)
    Actor.log.info(f'Done: {json.dumps(summary)}')
    if emitter.pushed == 0:
        await Actor.set_status_message('No new or changed items since the last run.', is_terminal=True)
    else:
        await Actor.set_status_message(
            f'{emitter.pushed} items ({emitter.new} new, {emitter.updated} updated).', is_terminal=True)


class Http:
    """httpx wrapper with retries for 429 and 5xx responses."""

    def __init__(self, headers: dict[str, str] | None = None, auth: Any = None, timeout: float = 60.0,
                 min_interval: float = 0.0) -> None:
        self._client = httpx.AsyncClient(
            headers={'User-Agent': USER_AGENT, 'Accept': 'application/json', **(headers or {})},
            auth=auth, timeout=timeout, follow_redirects=True)
        self._min_interval = min_interval
        self._last = 0.0

    async def __aenter__(self) -> Http:
        return self

    async def __aexit__(self, *exc: Any) -> None:
        await self._client.aclose()

    async def request(self, method: str, url: str, *, retries: int = 5, **kwargs: Any) -> httpx.Response:
        delay = 2.0
        for attempt in range(1, retries + 1):
            if self._min_interval:
                wait = self._last + self._min_interval - asyncio.get_running_loop().time()
                if wait > 0:
                    await asyncio.sleep(wait)
                self._last = asyncio.get_running_loop().time()
            try:
                resp = await self._client.request(method, url, **kwargs)
            except httpx.TransportError as err:
                if attempt == retries:
                    raise
                Actor.log.warning(f'{method} {url} failed ({err!r}); retry {attempt}/{retries - 1} in {delay:.0f}s')
                await asyncio.sleep(delay)
                delay *= 2
                continue
            if resp.status_code == 429 or resp.status_code >= 500:
                if attempt == retries:
                    resp.raise_for_status()
                retry_after = resp.headers.get('Retry-After', '')
                wait_s = float(retry_after) if retry_after.isdigit() else delay
                Actor.log.warning(f'{method} {url} -> {resp.status_code}; retry {attempt}/{retries - 1} in {wait_s:.0f}s')
                await asyncio.sleep(min(wait_s, 120))
                delay *= 2
                continue
            return resp
        raise RuntimeError('unreachable')

    async def get_json(self, url: str, **kwargs: Any) -> Any:
        resp = await self.request('GET', url, **kwargs)
        resp.raise_for_status()
        return resp.json()

    async def post_json(self, url: str, body: Any, **kwargs: Any) -> Any:
        resp = await self.request('POST', url, json=body, **kwargs)
        if resp.status_code >= 400:
            raise RuntimeError(f'POST {url} -> {resp.status_code}: {resp.text[:500]}')
        return resp.json()
