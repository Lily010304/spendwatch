"""Merchant text -> spending category, with a small naive Bayes model (no libraries).

Features are words and 3-letter pieces of words, so `TALABAT*ORDER 4412 KWT` and `talabat order`
look alike and a misspelling still shares most pieces. Works for Arabic and Latin text.
"""
import math, re
from collections import Counter, defaultdict

SEED = {
 "groceries": ["carrefour", "lulu hypermarket", "sultan center", "spinneys", "union coop", "al meera", "بقالة", "سوبرماركت", "تعاونية", "supermarket", "grocery"],
 "food_delivery": ["talabat", "deliveroo", "noon food", "keeta", "jahez", "zomato", "طلبات", "toters", "careem food"],
 "restaurants": ["starbucks", "mcdonalds", "kfc", "burger king", "cafe", "restaurant", "مطعم", "مقهى", "shawarma", "pizza hut"],
 "transport": ["uber", "careem", "bolt", "salik", "taxi", "metro", "ماكسي", "تاكسي", "parking", "rta"],
 "fuel": ["adnoc", "enoc", "emarat petrol", "knpc", "kuwait oil", "shell", "petrol station", "محطة وقود", "اوريكس"],
 "shopping": ["amazon", "noon", "shein", "ikea", "h&m", "zara", "centrepoint", "extra", "اكسترا", "namshi", "aliexpress"],
 "entertainment": ["netflix", "spotify", "shahid", "cinema", "vox", "playstation", "steam", "apple music", "سينما", "anghami"],
 "bills": ["dewa", "etisalat", "du telecom", "zain", "ooredoo", "stc", "ministry of electricity", "وزارة الكهرباء", "mobile bill", "internet bill", "addc"],
 "travel": ["emirates", "kuwait airways", "flydubai", "air arabia", "jazeera airways", "booking.com", "airbnb", "hotel", "فندق", "etihad", "agoda"],
 "health": ["pharmacy", "صيدلية", "clinic", "hospital", "aster", "life pharmacy", "dental", "مستشفى", "medcare", "kims"],
}
SUFFIXES = ["", " dubai", " kwt", " kuwait city", " abu dhabi", " online", " branch 2", " llc", " w.l.l", "*order", " #1234"]

def tokens(text):
    out = []
    for w in re.findall(r"[^\W\d_]+", text.lower()):
        out.append("w:" + w)
        padded = f"^{w}$"
        out += ["t:" + padded[i:i + 3] for i in range(len(padded) - 2)]
    return out

class Categoriser:
    def __init__(self, seed=SEED):
        self.counts = defaultdict(Counter); self.docs = Counter(); self.vocab = set()
        for cat, names in seed.items():
            for n in names:
                for s in SUFFIXES[:6]:
                    self.add(n + s, cat)
    def add(self, text, cat):
        t = tokens(text); self.counts[cat].update(t); self.vocab.update(t); self.docs[cat] += 1
    def scores(self, text):
        t = tokens(text); n = sum(self.docs.values()); v = len(self.vocab); res = {}
        for cat, c in self.counts.items():
            total = sum(c.values()); lp = math.log(self.docs[cat] / n)
            res[cat] = lp + sum(math.log((c[x] + 1) / (total + v)) for x in t)
        return res
    def predict(self, text, min_conf=0.5):
        s = self.scores(text); m = max(s.values())
        exp = {k: math.exp(x - m) for k, x in s.items()}; z = sum(exp.values())
        best = max(exp, key=exp.get); conf = exp[best] / z
        return (best if conf >= min_conf else "other"), round(conf, 3)
