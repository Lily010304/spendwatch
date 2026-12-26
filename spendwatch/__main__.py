import random
from datetime import datetime, timedelta
from .categorise import Categoriser
from .alerts import check
cat = Categoriser()
for m in ["TALABAT*ORDER 8821 KWT", "Uber Trip Dubai", "ADNOC 1442", "NETFLIX.COM", "صيدلية النور", "Lulu Hypermarket Abu Dhabi", "Zain KW bill", "booking.com hotel"]:
    print(f"{m:32} -> {cat.predict(m)}")
rnd = random.Random(5); hist = []; t = datetime(2026, 11, 1, 12)
for i in range(60):
    t += timedelta(hours=rnd.randint(5, 30)); t = t.replace(hour=rnd.randint(8, 22))
    hist.append({"ts": t, "amount": round(rnd.uniform(3, 12), 2), "category": "restaurants", "country": "KW", "merchant": "cafe"})
print("\nalerts on a customer who normally spends 3-12 on restaurants:")
for tx in [{"ts": t + timedelta(days=1), "amount": 9.0, "category": "restaurants", "country": "KW"},
           {"ts": t + timedelta(days=2), "amount": 480.0, "category": "restaurants", "country": "KW"},
           {"ts": t + timedelta(days=3, hours=-9), "amount": 14.0, "category": "restaurants", "country": "TR"}]:
    print(tx["amount"], tx["country"], "->", check(hist, tx) or "ok")
