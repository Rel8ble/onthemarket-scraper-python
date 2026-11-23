"""OnTheMarket scraper example: UK homes for sale or to rent as JSON via the Apify API.

Usage:
    pip install -r requirements.txt
    set APIFY_TOKEN=<YOUR_APIFY_TOKEN>      (Windows)   or   export APIFY_TOKEN=...   (macOS/Linux)
    python example.py sw11 e14 --rent
"""
import argparse
import csv
import os
from statistics import median

from apify_client import ApifyClient

ACTOR = "rel8ble/onthemarket-scraper"


def main() -> None:
    ap = argparse.ArgumentParser(description="Pull OnTheMarket listings and summarise them.")
    ap.add_argument("locations", nargs="*", default=["london"], help="OnTheMarket location names, e.g. london sw11 manchester")
    ap.add_argument("--rent", action="store_true", help="search homes to rent instead of for sale")
    ap.add_argument("--max", type=int, default=60, help="max properties per location (0 = all, ~1,000)")
    ap.add_argument("--out", default="onthemarket.csv", help="CSV file to write")
    args = ap.parse_args()

    token = os.environ.get("APIFY_TOKEN", "<YOUR_APIFY_TOKEN>")
    client = ApifyClient(token)

    run = client.actor(ACTOR).call(run_input={
        "locations": args.locations,
        "searchType": "to-rent" if args.rent else "for-sale",
        "maxResultsPerSearch": args.max,
    })
    items = list(client.dataset(run["defaultDatasetId"]).iterate_items())
    print(f"{len(items)} properties")

    # Median price per bedroom count, and the listings reduced recently.
    by_beds: dict[int, list[int]] = {}
    for it in items:
        if it.get("priceValue") and it.get("bedrooms") is not None:
            by_beds.setdefault(it["bedrooms"], []).append(it["priceValue"])
    for beds in sorted(by_beds):
        prices = by_beds[beds]
        print(f"  {beds} bed: n={len(prices):>3}  median £{median(prices):,.0f}")

    reduced = [it for it in items if it.get("isReduced")]
    print(f"\n{len(reduced)} reduced:")
    for it in reduced[:10]:
        print(f"  {it['price']:>12}  {it['address']}  ({it['agentName']}, {it['agentPhone']})")

    cols = ["propertyId", "title", "bedrooms", "bathrooms", "priceValue", "price", "address",
            "latitude", "longitude", "addedOrReduced", "agentName", "agentPhone", "url"]
    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(items)
    print(f"\nwrote {args.out}")


if __name__ == "__main__":
    main()
