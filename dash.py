#!/usr/bin/env python3
"""
QUADRANT DASH (terminal edition) — live crypto momentum atlas.

Fetches the top-30 crypto market snapshot (CoinGecko public API), then
classifies each asset into a momentum quadrant — the distinction desks
care about: fresh moves vs persistent trends — and writes quadrant.csv.

    python quadrant_dash.py
"""
import csv, json, time, urllib.request

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())

def fetch():
    return get("https://api.coingecko.com/api/v3/coins/markets"
               "?vs_currency=usd&order=market_cap_desc&per_page=30&page=1"
               "&price_change_percentage=24h,7d")

def quadrant(c24, c7):
    if c24 >= 0 and c7 >= 0:  return "SUSTAINED PUMP"
    if c24 >= 0:              return "FRESH PUMP"
    if c7 >= 0:               return "COOLING OFF"
    return                          "SUSTAINED BLEED"

if __name__ == "__main__":
    coins = fetch()
    rows = []
    for c in coins:
        c24 = c.get("price_change_percentage_24h_in_currency") or 0
        c7  = c.get("price_change_percentage_7d_in_currency") or 0
        rows.append(dict(sym=c["symbol"].upper(), name=c["name"], rank=c["market_cap_rank"],
                         price=c["current_price"], chg24=c24, chg7=c7, quad=quadrant(c24, c7)))
    quads = ["SUSTAINED PUMP", "FRESH PUMP", "COOLING OFF", "SUSTAINED BLEED"]
    print(f"{'ASSET':<10}{'24H %':>9}{'7D %':>9}  QUADRANT")
    for q in quads:
        print(f"\n--- {q} ---")
        for r in sorted([x for x in rows if x["quad"] == q], key=lambda x: -x["chg24"]):
            print(f"{r['sym']:<10}{r['chg24']:>+9.1f}{r['chg7']:>+9.1f}  {r['name'][:24]}")
    with open("quadrant.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    print(f"\n-> quadrant.csv written ({len(rows)} assets). Not financial advice.")
