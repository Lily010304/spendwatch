# spendwatch

Two things a money app needs on every card payment: **what category is this?** and **is this normal for
this customer?** Both explain themselves.

```bash
python -m spendwatch                       # categorises sample merchants, shows alerts for one customer
python -m unittest discover -s tests       # 9 tests, no dependencies
```

## Categoriser (`categorise.py`)
Naive Bayes over words and 3-letter pieces of words, written by hand (about 40 lines). It reads
`TALABAT*ORDER 8821 KWT`, `طلبات الكويت` and `Uber Trip Dubai` alike, and answers `other` when it is not
sure instead of guessing. Held-out merchant strings reach at least 90% in the tests.
Trained on a small built-in list of well-known Gulf merchants (`SEED`); the model improves by calling
`add(text, category)` with a customer's confirmed corrections.

## Alerts (`alerts.py`)
`check(history, tx)` returns plain-language reasons, so support staff can tell the customer why:
- amount far above that customer's usual spend in the category (median + 6 robust deviations, needs 8 past payments)
- first payment ever in a country
- 4 or more payments within 10 minutes
- night-time spend (01:00-05:00) from a customer who never spends then

Limits: the seed data is small and synthetic, and the rules are a first layer, not a fraud model.
The next step would be to train on real confirmed-fraud labels and compare against these rules.
