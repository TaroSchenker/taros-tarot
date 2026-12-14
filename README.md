# taros-tarot

A zero-dependency Python library and CLI for the 78-card Rider-Waite-Smith tarot deck, maintained by [Taro's Tarot](https://tarostarot.com/).

## Features

- **100% Offline 78-Card Deck:** All 22 Major Arcana and 56 Minor Arcana cards with upright/reversed keywords, meanings, suit, and elemental correspondences bundled locally.
- **Deterministic Daily Draws & Seeded Spreads:** Reproducible UTC daily card draws (`daily_card`) and multi-card spreads (`draw_spread`) without replacement.
- **Optional Live API Client:** Fetch live daily draws and card metadata from the keyless public REST API documented at [tarostarot.com/developers](https://tarostarot.com/developers) with strict 78-card allowlist validation.
- **Clean CLI (`taros-tarot`):** Human-readable and `--json` output for scripting, terminal dashboards, and bots.

## Installation

```bash
pip install git+https://github.com/TaroSchenker/taros-tarot.git
```

## CLI Quick Start

```bash
taros-tarot daily
taros-tarot spread --count 3 --seed morning
taros-tarot lookup "3 of cups"
taros-tarot list --arcana major --json
```

## Python Quick Start

```python
import taros_tarot

today = taros_tarot.daily_card("2026-12-14")
print(today["card"]["name"], today["orientation"], today["meaning"])

spread = taros_tarot.draw_spread(count=3, seed="demo")
for draw in spread:
    print(draw["position"], "->", draw["card"]["name"])
```

## Links & License

- Website: https://tarostarot.com/
- Public API & MCP Documentation: https://tarostarot.com/developers
- 78-Card Meanings Library: https://tarostarot.com/tarot-card-meanings
- License: MIT
