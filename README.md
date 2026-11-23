# OnTheMarket Scraper (Python): UK property for sale and to rent as JSON, CSV or Excel

Get **OnTheMarket.com** listings (UK houses and flats for sale, homes to rent, new homes) into Python by town, city, borough or postcode district: price as a number, bedrooms, bathrooms, address, latitude / longitude, key features, added / reduced status, photos and the estate agent branch with phone. No browser, no login, no OnTheMarket account.

This repo is a small working example that calls the [OnTheMarket Scraper actor on Apify](https://apify.com/rel8ble/onthemarket-scraper) through the Apify API.

> Disclosure: I built this actor; it's a paid tool on Apify ($0.50 per 1,000 properties, details included, no start fee). Apify's free plan ($5 monthly credit) covers about 10,000 properties.

## Quick start

```bash
git clone https://github.com/Rel8ble/onthemarket-scraper-python
cd onthemarket-scraper-python
pip install -r requirements.txt
export APIFY_TOKEN=<YOUR_APIFY_TOKEN>      # Windows: set APIFY_TOKEN=<YOUR_APIFY_TOKEN>
python example.py london                   # homes for sale in London
python example.py sw11 e14 --rent --max 0  # every rental OnTheMarket shows in two postcode districts
```

Your token is in the Apify console under Settings > API & Integrations.

`example.py` runs the actor, prints the median price per bedroom count, lists the reduced properties with the agent's phone, and writes everything to `onthemarket.csv`.

## Minimal Python

```python
from apify_client import ApifyClient

client = ApifyClient("<YOUR_APIFY_TOKEN>")
run = client.actor("rel8ble/onthemarket-scraper").call(run_input={
    "locations": ["london"],
    "searchType": "for-sale",        # or "to-rent", "new-homes"
    "maxResultsPerSearch": 60,
})
for p in client.dataset(run["defaultDatasetId"]).iterate_items():
    print(p["priceValue"], p["bedrooms"], p["address"], p["agentPhone"])
```

## Minimal Node.js

```js
import { ApifyClient } from 'apify-client';

const client = new ApifyClient({ token: '<YOUR_APIFY_TOKEN>' });
const run = await client.actor('rel8ble/onthemarket-scraper').call({
    locations: ['manchester'],
    searchType: 'to-rent',
    bedrooms: ['2'],
    maxResultsPerSearch: 100,
});
const { items } = await client.dataset(run.defaultDatasetId).listItems();
console.log(items.length, items[0]);
```

## What the example prints

Run on the 60 real London for-sale rows from the actor's 21 Nov 2026 test run (default input, 2.5 seconds, 3 requests):

```
60 properties
  1 bed: n= 16  median £337,250
  2 bed: n= 21  median £465,000
  3 bed: n= 14  median £587,500
  4 bed: n=  5  median £775,000
  5 bed: n=  1  median £800,000
  6 bed: n=  1  median £850,000

15 reduced:
      £225,000  Warton Road, LONDON, London, E15  (Bairstow Eves - Leytonstone, 020 4645 2930)
      £575,000  Green Road, London, N20  (Martyn Gerrard - Whetstone, 020 8115 9404)
      ...
```

Location names are the part of an OnTheMarket search URL after `/property/`: `london`, `manchester`, `sw11`, `m14`, `camden-north-west-london`, `greater-manchester`.

## Output sample

Two trimmed real rows are in [`sample.json`](sample.json). One of them:

```json
{
  "propertyId": "20395536",
  "url": "https://www.onthemarket.com/details/20395536/",
  "title": "2 bedroom flat for sale",
  "propertyType": "Flat",
  "bedrooms": 2,
  "bathrooms": 2,
  "price": "£350,000",
  "priceValue": 350000,
  "address": "Balham High Road, London",
  "latitude": 51.438081,
  "longitude": -0.157081,
  "features": ["Tenure: Leasehold (77 years remaining)", "Two double bedrooms", "Two bathrooms", "Allocated parking space"],
  "addedOrReduced": "Added > 14 days",
  "isReduced": false,
  "agentName": "Barnard Marcus - Tooting",
  "agentPhone": "020 4645 1719"
}
```

With `"includeDetails": true` each row also gets the full postcode, description, tenure, council tax band, EPC rating, page views, nearest stations, floor plans, brochure and every key fact OnTheMarket shows (one extra request per property; 30 Manchester rows with details took 24.5 s).

## Useful inputs

| Field | Example | What it does |
|---|---|---|
| `locations` | `["sw11", "e14"]` | OnTheMarket location names, one search each |
| `searchType` | `"to-rent"` | `for-sale`, `to-rent` or `new-homes` |
| `propertyType` | `"houses"` | `property`, `houses`, `flats-apartments`, `bungalows` |
| `bedrooms` | `["1","2","3"]` | exact bedroom counts, one search each |
| `minPrice` / `maxPrice` | `300000` | GBP (monthly rent for lettings), applied as free filters |
| `keywords` | `["garden"]` | title, address or features must contain one |
| `includeDetails` | `true` | postcode, tenure, council tax, EPC, stations, floor plans |
| `maxResultsPerSearch` | `0` | 0 = all OnTheMarket shows (about 1,000 per search) |

## Limits

- OnTheMarket shows 34 pages (about 1,000 properties) per search; split by bedroom count, property type or postcode district to go further.
- The actor identifies itself with its own user agent, reads robots.txt every run and skips barred pages, so price, sort and radius URL parameters are applied as result filters instead (filtered rows are not charged).
- Only agent-published listing data is collected; no buyer, tenant or vendor personal data.

Store page and full docs: https://apify.com/rel8ble/onthemarket-scraper

## License

MIT

Need a custom scraper or a ready dataset? Hire me on Fiverr: https://www.fiverr.com/rel8ble
