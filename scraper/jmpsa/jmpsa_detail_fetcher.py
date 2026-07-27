import requests
from pathlib import Path
import re
from .jmpsa_util import timestamp

example_params = {
    'detail_id': 'p-64217', 
    'area_id': 'area13', 
    'source_url': '/society/parking/area13/p-64217.html'
    }

# it's gonna be an array with {fresh: missing: stale:}
def fetch_details(data):

    missing_html = []
    stale_html = []

    test_counter = 0

    for spot in data:
        test_counter += 1
        if test_counter > 3:
            break
        html = fetch_detail_html(spot)
        fetched_at = timestamp()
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
            "fetches_from_missing": len(missing_html)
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
