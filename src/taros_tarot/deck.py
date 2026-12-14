"""Core 78-card Rider-Waite-Smith deck engine and optional keyless API client."""

from __future__ import annotations

import datetime
import hashlib
import json
import random
import re
import urllib.parse
import urllib.request
from importlib import resources
from typing import Any, Dict, List, Optional

API_BASE = "https://tarostarot.com/api/v1"
USER_AGENT = "taros-tarot/1.0.0 (+https://tarostarot.com/developers)"

_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_NUM_WORDS = {
    "0": "fool",
    "1": "ace",
    "2": "two",
    "3": "three",
    "4": "four",
    "5": "five",
    "6": "six",
    "7": "seven",
    "8": "eight",
    "9": "nine",
    "10": "ten",
}
_ELEMENTS = {
    None: "archetype",
    "wands": "fire",
    "cups": "water",
    "swords": "air",
    "pentacles": "earth",
}


def _load_cards() -> List[Dict[str, Any]]:
    raw = resources.files("taros_tarot.data").joinpath("cards.json").read_text(encoding="utf-8")
    return json.loads(raw)


_RAW_DECK: List[Dict[str, Any]] = _load_cards()
_BY_SLUG: Dict[str, Dict[str, Any]] = {c["slug"]: c for c in _RAW_DECK}


def _format_card(card: Dict[str, Any]) -> Dict[str, Any]:
    suit = card.get("suit")
    return {
        "slug": card["slug"],
        "name": card["name"],
        "arcana": card["arcana"],
        "suit": suit or "major",
        "element": _ELEMENTS.get(suit, "archetype"),
        "number": card["number"],
        "upright_keywords": list(card["uprightKeywords"]),
        "reversed_keywords": list(card["reversedKeywords"]),
        "upright": card["upright"],
        "reversed": card["reversed"],
        "url": f"https://tarostarot.com/tarot-cards/{card['slug']}",
    }


def deck(arcana: Optional[str] = None, suit: Optional[str] = None) -> List[Dict[str, Any]]:
    """Return all 78 cards, optionally filtered by arcana ('major'|'minor') or suit."""
    if arcana is not None and arcana not in ("major", "minor"):
        raise ValueError("arcana must be 'major', 'minor', or None")
    if suit is not None and suit not in ("wands", "cups", "swords", "pentacles"):
        raise ValueError("suit must be 'wands', 'cups', 'swords', 'pentacles', or None")
    out: List[Dict[str, Any]] = []
    for c in _RAW_DECK:
        if arcana and c["arcana"] != arcana:
            continue
        if suit and c.get("suit") != suit:
            continue
        out.append(_format_card(c))
    return out


def normalize_slug(query: str) -> Optional[str]:
    """Resolve a card name, shorthand ('3 of cups'), or slug against the 78-card allowlist."""
    if not isinstance(query, str) or not query.strip():
        return None
    cleaned = re.sub(r"['\u2019]", "", query.strip().lower())
    tokens = [t for t in re.split(r"[^a-z0-9]+", cleaned) if t]
    if not tokens:
        return None
    slug = "-".join(_NUM_WORDS.get(t, t) for t in tokens)
    if slug in _BY_SLUG:
        return slug
    if f"the-{slug}" in _BY_SLUG:
        return f"the-{slug}"
    return None


def lookup(query: str) -> Optional[Dict[str, Any]]:
    """Look up a card locally by name, shorthand, or slug."""
    slug = normalize_slug(query)
    return _format_card(_BY_SLUG[slug]) if slug else None


def daily_card(date: Optional[str] = None, allow_reversed: bool = True) -> Dict[str, Any]:
    """Return a deterministic offline daily card draw for a UTC YYYY-MM-DD date."""
    if date is None:
        utc_date = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")
    else:
        if not _DATE_RE.match(date):
            raise ValueError("date must be formatted as YYYY-MM-DD")
        utc_date = date
    digest = int.from_bytes(hashlib.sha256(f"taros-tarot-daily:{utc_date}".encode()).digest()[:8], "big")
    card = _format_card(_RAW_DECK[digest % len(_RAW_DECK)])
    orientation = "reversed" if (allow_reversed and ((digest >> 8) % 3 == 0)) else "upright"
    return {
        "card": card,
        "date": utc_date,
        "position": "Daily Card",
        "orientation": orientation,
        "keywords": card["reversed_keywords"] if orientation == "reversed" else card["upright_keywords"],
        "meaning": card["reversed"] if orientation == "reversed" else card["upright"],
    }


def draw_spread(
    count: int = 3,
    allow_reversed: bool = True,
    seed: Optional[Any] = None,
) -> List[Dict[str, Any]]:
    """Draw 1-10 unique cards without replacement."""
    if not isinstance(count, int) or count < 1 or count > 10:
        raise ValueError("count must be an integer between 1 and 10")
    rng = random.Random(seed) if seed is not None else random.SystemRandom()
    picked = rng.sample(_RAW_DECK, count)
    labels = ["Past", "Present", "Future"] if count == 3 else [f"Card {i + 1}" for i in range(count)]
    draws: List[Dict[str, Any]] = []
    for pos, raw in zip(labels, picked):
        card = _format_card(raw)
        orientation = "reversed" if (allow_reversed and rng.random() < 0.33) else "upright"
        draws.append(
            {
                "card": card,
                "position": pos,
                "orientation": orientation,
                "keywords": card["reversed_keywords"] if orientation == "reversed" else card["upright_keywords"],
                "meaning": card["reversed"] if orientation == "reversed" else card["upright"],
            }
        )
    return draws


def _get_json(url: str, timeout: float = 10.0) -> Dict[str, Any]:
    req = urllib.request.Request(
        url,
        headers={"Accept": "application/json", "User-Agent": USER_AGENT},
        method="GET",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_daily_card(
    date: Optional[str] = None,
    allow_reversed: bool = True,
    timeout: float = 10.0,
) -> Dict[str, Any]:
    """Fetch today's (or a specific UTC date's) daily draw from https://tarostarot.com/api/v1/daily-card."""
    params: Dict[str, str] = {}
    if date is not None:
        if not _DATE_RE.match(date):
            raise ValueError("date must be formatted as YYYY-MM-DD")
        params["date"] = date
    if not allow_reversed:
        params["allowReversed"] = "false"
    qs = urllib.parse.urlencode(params)
    url = f"{API_BASE}/daily-card" + (f"?{qs}" if qs else "")
    return _get_json(url, timeout=timeout)


def fetch_card(query: str, timeout: float = 10.0) -> Dict[str, Any]:
    """Fetch a card from https://tarostarot.com/api/v1/cards/<slug> after strict 78-card allowlist validation."""
    slug = normalize_slug(query)
    if not slug:
        raise ValueError(f"Unknown tarot card: {query!r}")
    return _get_json(f"{API_BASE}/cards/{urllib.parse.quote(slug, safe='')}", timeout=timeout)
