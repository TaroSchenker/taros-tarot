import io
import json
import unittest
from contextlib import redirect_stdout

import taros_tarot
from taros_tarot.cli import main


class TestTarosTarot(unittest.TestCase):
    def test_deck_counts(self) -> None:
        all_cards = taros_tarot.deck()
        self.assertEqual(len(all_cards), 78)
        self.assertEqual(len({c["slug"] for c in all_cards}), 78)
        self.assertEqual(len(taros_tarot.deck(arcana="major")), 22)
        self.assertEqual(len(taros_tarot.deck(arcana="minor")), 56)
        self.assertEqual(len(taros_tarot.deck(suit="cups")), 14)

    def test_lookup_and_allowlist(self) -> None:
        self.assertEqual(taros_tarot.lookup("The Fool")["slug"], "the-fool")
        self.assertEqual(taros_tarot.lookup("3 of cups")["slug"], "three-of-cups")
        self.assertIsNone(taros_tarot.lookup("../etc/passwd"))
        with self.assertRaises(ValueError):
            taros_tarot.fetch_card("../etc/passwd")

    def test_daily_card_deterministic(self) -> None:
        a = taros_tarot.daily_card("2026-12-14")
        b = taros_tarot.daily_card("2026-12-14")
        self.assertEqual(a, b)
        self.assertEqual(taros_tarot.daily_card("2026-12-14", allow_reversed=False)["orientation"], "upright")

    def test_spread_unique(self) -> None:
        spread = taros_tarot.draw_spread(count=5, seed="unit-seed")
        self.assertEqual(len(spread), 5)
        self.assertEqual(len({d["card"]["slug"] for d in spread}), 5)

    def test_cli_json_outputs(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = main(["lookup", "The Star", "--json"])
        self.assertEqual(code, 0)
        parsed = json.loads(buf.getvalue())
        self.assertEqual(parsed["slug"], "the-star")


if __name__ == "__main__":
    unittest.main()
