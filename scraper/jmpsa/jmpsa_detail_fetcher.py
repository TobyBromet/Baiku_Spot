import requests
from .jmpsa_util import RequestLimitReached, timestamp

example_params = {
    'detail_id': 'p-64217', 
    'area_id': 'area13', 
    'source_url': '/society/parking/area13/p-64217.html'
    }

# it's gonna be an array with {fresh: missing: stale:}
def fetch_details(data, request_budget=None):

    missing_html = []
    stale_html = []

    for spot in data:
        try:
            if request_budget is not None:
                request_budget.consume()
        except RequestLimitReached:
            print("Request limit reached; remaining detail pages were skipped")
            break

        html = fetch_detail_html(spot)
        spot["html"] = html
        spot["fetched_at"] = timestamp()
        if spot["cache_status"] == "missing":
            missing_html.append(spot)
        else:
            stale_html.append(spot)

    manifest_update = {
        "detail_cache": {
            "fetched": len(missing_html) + len(stale_html),
            "fetches_from_stale": len(stale_html),
            "fetches_from_missing": len(missing_html),
            "skipped_by_request_limit": (
                len(data) - len(missing_html) - len(stale_html)
            ),
        },

        "counts": {
            "details_found": len(missing_html) + len(stale_html)
        }
        
    }

    return {"data": (missing_html + stale_html), "manifest_update": manifest_update }


def fetch_detail_html(spot):
    detail_id = spot.get("detail_id")
    area_id = spot.get("area_id")
    source_url = spot.get("source_url")

    url = f"https://www.jmpsa.or.jp/society/parking/{area_id}/{detail_id}.html"

    print(f"Searching for {source_url} @ JMPSA")
    response = requests.get(url, timeout=(5, 10))
    response.raise_for_status()

    html = response.text

    return html
