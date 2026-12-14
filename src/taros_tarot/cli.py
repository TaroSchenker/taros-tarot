"""Command-line interface for taros-tarot."""

from __future__ import annotations

import argparse
import json
import sys
from typing import List, Optional

from . import __version__
from .deck import daily_card, deck, draw_spread, fetch_card, fetch_daily_card, lookup


def _print_draw(draw: dict) -> None:
    if "card" in draw:
        card = draw["card"]
        name = card["name"]
        url = card["url"]
    else:
        name = draw["name"]
        url = draw.get("url", "")
    orient = draw.get("orientation", "upright").upper()
    pos = draw.get("position", "Card")
    kws = draw.get("keywords", [])
    if isinstance(kws, dict):
        kws = kws.get(draw.get("orientation", "upright"), [])
    print(f"[{pos}] {name} ({orient})")
    if kws:
        print(f"  Keywords: {', '.join(kws)}")
    if draw.get("meaning"):
        print(f"  Meaning:  {draw['meaning']}")
    if url:
        print(f"  Guide:    {url}")


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="taros-tarot",
        description="Rider-Waite-Smith 78-card tarot deck library and CLI (https://tarostarot.com/).",
    )
    parser.add_argument("--version", action="version", version=f"taros-tarot {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_daily = sub.add_parser("daily", help="Draw the deterministic UTC daily tarot card.")
    p_daily.add_argument("--date", help="UTC date in YYYY-MM-DD format")
    p_daily.add_argument("--no-reversed", action="store_true", help="Draw upright cards only")
    p_daily.add_argument("--live", action="store_true", help="Fetch from https://tarostarot.com/api/v1/daily-card")
    p_daily.add_argument("--json", action="store_true", dest="as_json", help="Output raw JSON")

    p_spread = sub.add_parser("spread", help="Draw a multi-card tarot spread (1-10 cards).")
    p_spread.add_argument("--count", type=int, default=3, help="Number of cards to draw (1-10, default 3)")
    p_spread.add_argument("--seed", help="Optional deterministic seed string")
    p_spread.add_argument("--no-reversed", action="store_true", help="Draw upright cards only")
    p_spread.add_argument("--json", action="store_true", dest="as_json", help="Output raw JSON")

    p_lookup = sub.add_parser("lookup", help="Look up upright and reversed meanings for any of the 78 cards.")
    p_lookup.add_argument("card", help="Card name, shorthand (e.g. '3 of cups'), or slug ('the-fool')")
    p_lookup.add_argument("--live", action="store_true", help="Fetch from https://tarostarot.com/api/v1/cards/<slug>")
    p_lookup.add_argument("--json", action="store_true", dest="as_json", help="Output raw JSON")

    p_list = sub.add_parser("list", help="List cards in the 78-card Rider-Waite-Smith deck.")
    p_list.add_argument("--arcana", choices=["major", "minor"])
    p_list.add_argument("--suit", choices=["wands", "cups", "swords", "pentacles"])
    p_list.add_argument("--json", action="store_true", dest="as_json", help="Output raw JSON")

    args = parser.parse_args(argv)

    if args.command == "daily":
        res = (
            fetch_daily_card(date=args.date, allow_reversed=not args.no_reversed)
            if args.live
            else daily_card(date=args.date, allow_reversed=not args.no_reversed)
        )
        if args.as_json:
            print(json.dumps(res, indent=2, ensure_ascii=False))
        else:
            _print_draw(res)
        return 0

    if args.command == "spread":
        res = draw_spread(count=args.count, allow_reversed=not args.no_reversed, seed=args.seed)
        if args.as_json:
            print(json.dumps(res, indent=2, ensure_ascii=False))
        else:
            for item in res:
                _print_draw(item)
                print()
        return 0

    if args.command == "lookup":
        res = fetch_card(args.card) if args.live else lookup(args.card)
        if not res:
            print(f"Unknown tarot card: {args.card}", file=sys.stderr)
            return 1
        if args.as_json:
            print(json.dumps(res, indent=2, ensure_ascii=False))
        else:
            print(f"{res['name']} ({res['arcana'].title()} Arcana)")
            print(f"  Upright:  {res['upright']}")
            print(f"  Reversed: {res['reversed']}")
            print(f"  Guide:    {res.get('url', '')}")
        return 0

    if args.command == "list":
        items = deck(arcana=args.arcana, suit=args.suit)
        if args.as_json:
            print(json.dumps(items, indent=2, ensure_ascii=False))
        else:
            for c in items:
                print(f"{c['slug']:22}  {c['name']} ({c['suit']})")
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
