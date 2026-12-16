import unittest

from data_cleaning import clean_events


class PriceClassificationTests(unittest.TestCase):
    def test_prices_with_links_and_admission_options(self):
        examples = [
            ("https://tickets.example/15eur", "unknown"),
            ("www.tickets.example/checkout?amount=15€", "unknown"),
            ("Tickets at //tickets.example/15eur", "unknown"),
            ("See https://tickets.example/15eur for details", "unknown"),
            ("€15, tickets at https://tickets.example/checkout", "paid"),
            ("https://tickets.example/checkout 15", "paid"),
            ("Adults €8, under-18s free", "paid"),
            ("20/12/0", "paid"),
            ("0 €", "unknown"),
            (None, "unknown"),
        ]
        events = [
            {"id": f"test:{i}", "offers": [{"is_free": False, "price": {"en": price}}]}
            for i, (price, _) in enumerate(examples)
        ]
        cleaned = clean_events(events).set_index("id")

        for i, (price, expected) in enumerate(examples):
            with self.subTest(price=price):
                row = cleaned.loc[f"test:{i}"]
                self.assertEqual(row["price_type"], expected)
                self.assertEqual(row["offers"][0]["price"], {"en": price})
