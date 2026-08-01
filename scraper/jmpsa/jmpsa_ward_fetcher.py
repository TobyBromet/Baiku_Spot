import requests
import time

from .jmpsa_util import RequestLimitReached


QUERY_TYPE_IDS = {
    "temporary": "1",
    "monthly": "2",
}


def build_search_url(params):
    query_id = QUERY_TYPE_IDS[params["query_type"]]
    return (
        "https://www.jmpsa.or.jp/society/parking/"
        f"area{params['prefectural_id']}/{params['section']}-{query_id}.html"
    )

example_params = {
  "ward": "suginami",
  "query_type": "temporary",
  "prefecture": "tokyo",
  "prefectural_id": 13,
  "section": "杉並区"
}

def fetch_html(params, request_budget=None):
    ward = params.get("ward")
    prefectural_id = params.get("prefectural_id")
    section = params.get("section")
    query_type = params.get("query_type")
  
    query_id = QUERY_TYPE_IDS[query_type]
    url = build_search_url(params)
    search_complete = True

    print(f"Searching {ward} ward for {query_type} parking @ JMPSA")
    print("Fetching url...")
    if request_budget is not None:
        request_budget.consume()
    response = requests.get(url, timeout=(3, 10))
    response.raise_for_status()

    html = response.text

    print("Checking for additional results")
    if has_load_more(html) == True:
        print("Fetching additional results")
        additional_result = fetch_additional_results(
            section,
            prefectural_id,
            query_id,
            request_budget=request_budget,
        )
        html = html + "\n\n" + additional_result["html"]
        search_complete = additional_result["search_complete"]

    return {
        "html": html,
        "search_complete": search_complete,
    }

def has_load_more(response):
    if "js-more-btn" in response:
        print("Additional results found")
        return True
    
    return False

def fetch_additional_results(
    section,
    prefectural_id,
    query_id,
    request_budget=None,
):
    offset = 1
    additional_results = []
    search_complete = True
    params = {
        "id": prefectural_id,
        "types": query_id,
        "offset": offset,
        "vs": "0,0,1,0,0",
        "sect": section,
        "locations": "",
        "search": "",
        }

    while True:
        try:
            if request_budget is not None:
                request_budget.consume()
            response = requests.get(
            "https://www.jmpsa.or.jp/assets/module/maplist.php",
            params=params,
            timeout=(3, 10))
            response.raise_for_status()
            if "p-parking-prefecture-wrap" not in response.text:
                break
        except RequestLimitReached:
            print("Request limit reached; additional result pages were skipped")
            search_complete = False
            break
        except requests.exceptions.RequestException as error:
            print(error)
            search_complete = False
            break
        else:
            additional_results.append(response.text)
            print(f"Fetched results #{offset}1 - {offset + 1}0")
            offset += 1 
            params["offset"] = offset
            time.sleep(0.3)

    return {
        "html": "\n\n".join(additional_results),
        "search_complete": search_complete,
    }

# Standard data shape is as follows:
# id = prefecture / 47 i.e. 1 - 47
# sect = sub-areas/wards i.e. 新宿

# Tokyo search results follow the pattern: https://www.jmpsa.or.jp/society/parking/area13/{ENTER WARD KANJI HERE}-1.html
# The sect: always corresponds to the area name. E.g. 新宿区

# Shibuya Search results
# https://www.jmpsa.or.jp/assets/module/maplist.php?id=13&types=1&offset=4&vs=0,0,1,0,0&sect=%E6%B8%8B%E8%B0%B7%E5%8C%BA&locations=&search=
# https://www.jmpsa.or.jp/assets/module/maplist.php?id=13&types=1&offset=5&vs=0,0,1,0,0&sect=%E6%B8%8B%E8%B0%B7%E5%8C%BA&locations=&search=
# https://www.jmpsa.or.jp/assets/module/maplist.php?id=13&types=1&offset=6&vs=0,0,1,0,0&sect=%E6%B8%8B%E8%B0%B7%E5%8C%BA&locations=&search=

# Shinjuku search result: https://www.jmpsa.or.jp/assets/module/maplist.php?id=13&types=1&offset=1&vs=0,0,1,0,0&sect=%E6%96%B0%E5%AE%BF%E5%8C%BA&locations=&search=
