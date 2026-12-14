"""Zero-dependency Rider-Waite-Smith 78-card tarot library and CLI (https://tarostarot.com/)."""

from .deck import (
    API_BASE,
    daily_card,
    deck,
    draw_spread,
    fetch_card,
    fetch_daily_card,
    lookup,
    normalize_slug,
)

__all__ = [
    "API_BASE",
    "deck",
    "lookup",
    "normalize_slug",
    "daily_card",
    "draw_spread",
    "fetch_daily_card",
    "fetch_card",
]
__version__ = "1.0.0"
