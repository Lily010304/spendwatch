import unittest, sys, os
from datetime import datetime, timedelta
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from spendwatch import Categoriser, check

HELD_OUT = [("TALABAT*ORDER 99120 KWT", "food_delivery"), ("طلبات الكويت", "food_delivery"), ("UBER *TRIP help.uber.com", "transport"),
            ("ADNOC DISTRIBUTION 0312", "fuel"), ("NETFLIX.COM LOS GATOS", "entertainment"), ("LULU HYPERMARKET AL BARSHA", "groceries"),
            ("ZAIN KUWAIT BILL PAY", "bills"), ("EMIRATES AIRLINE DXB", "travel"), ("STARBUCKS STORE 1180", "restaurants"),
            ("AMAZON.AE MKTPLACE", "shopping"), ("AL NOOR PHARMACY", "health"), ("سوبرماركت الرحاب", "groceries"), ("Careem Ride Dubai", "transport")]

def hist(n=30, cat="groceries", amt=20.0, hour=14):
    t = datetime(2026, 11, 1, hour)
    return [{"ts": t + timedelta(days=i, minutes=i % 7), "amount": amt + (i % 5), "category": cat, "country": "KW"} for i in range(n)]

class Categorise(unittest.TestCase):
    def test_held_out_accuracy(self):
        c = Categoriser(); ok = sum(c.predict(m)[0] == want for m, want in HELD_OUT)
        self.assertGreaterEqual(ok / len(HELD_OUT), 0.9, [(m, c.predict(m)) for m, w in HELD_OUT if c.predict(m)[0] != w])
    def test_unknown_goes_to_other(self): self.assertEqual(Categoriser().predict("zzqx 9981 qwv")[0], "other")
    def test_arabic_supported(self): self.assertEqual(Categoriser().predict("مطعم الشام")[0], "restaurants")

class Alerts(unittest.TestCase):
    def test_normal_spend_not_flagged(self):
        h = hist(); tx = {"ts": h[-1]["ts"] + timedelta(days=1), "amount": 22.0, "category": "groceries", "country": "KW"}
        self.assertEqual(check(h, tx), [])
    def test_big_amount_flagged(self):
        h = hist(); tx = {"ts": h[-1]["ts"] + timedelta(days=1), "amount": 500.0, "category": "groceries", "country": "KW"}
        self.assertTrue(any("far above" in w for w in check(h, tx)))
    def test_new_country(self):
        h = hist(); tx = {"ts": h[-1]["ts"] + timedelta(days=1), "amount": 21.0, "category": "groceries", "country": "TR"}
        self.assertTrue(any("first transaction ever in TR" in w for w in check(h, tx)))
    def test_burst(self):
        h = hist(); t = h[-1]["ts"] + timedelta(days=1)
        h += [{"ts": t + timedelta(minutes=i), "amount": 20.0, "category": "groceries", "country": "KW"} for i in range(3)]
        tx = {"ts": t + timedelta(minutes=4), "amount": 20.0, "category": "groceries", "country": "KW"}
        self.assertTrue(any("within 10 minutes" in w for w in check(h, tx)))
    def test_night_spend_when_never_before(self):
        h = hist(); tx = {"ts": h[-1]["ts"].replace(hour=3) + timedelta(days=1), "amount": 20.0, "category": "groceries", "country": "KW"}
        self.assertTrue(any("night" in w for w in check(h, tx)))
    def test_short_history_gives_no_amount_alert(self):
        h = hist(3); tx = {"ts": h[-1]["ts"] + timedelta(days=1), "amount": 900.0, "category": "groceries", "country": "KW"}
        self.assertFalse(any("far above" in w for w in check(h, tx)))
if __name__ == "__main__": unittest.main()
