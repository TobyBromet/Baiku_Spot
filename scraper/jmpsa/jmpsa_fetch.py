import requests
from bs4 import BeautifulSoup
from pathlib import Path
import re
import time

def fetch_html(search):
    name = search.get("name")
    prefectural_id = search.get("prefectural_id")
    section = search.get("section")

    url = f"https://www.jmpsa.or.jp/society/parking/area{prefectural_id}/{section}-1.html"

    print(f"Searching for {name} @ JMPSA")
    print("fetching url...")
    response = requests.get(url, timeout=(3, 10))
    response.raise_for_status()

    return response.text

def save_html(path, html):
    print("saving data...")
    output_path = Path(f"output/{path}.html")
    output_path.touch(exist_ok=True)
    output_path.write_text(html, encoding="utf-8")

def has_load_more(response):
    if "js-more-btn" in response:
        print("There is more meat to feast upon")
        return True

def fetch_additional_results(sect):
    offset = 1
    additional_results = []
    params = {
        "id": "13",
        "types": "1",
        "offset": offset,
        "vs": "0,0,1,0,0",
        "sect": sect,
        "locations": "",
        "search": "",
        }

    while True:
        try:
            response = requests.get(
            "https://www.jmpsa.or.jp/assets/module/maplist.php",
            params=params,
            timeout=(3, 10))
            response.raise_for_status()
            if "p-parking-prefecture-wrap" not in response.text:
                break
        except requests.exceptions.RequestException as error:
            print(error)
            break
        else:
            additional_results.append(response.text)
            print(f"Fetched results #{offset}1 - {offset + 1}0")
            offset += 1 
            params["offset"] = offset
            time.sleep(0.3)

    return "\n\n".join(additional_results)


def scrape(search):
    name = search.get("name")
    sect = search.get("section")
    page_html = fetch_html(search)
    # Do we need to scrape "Load more" buttons?
    if has_load_more(page_html) == True:
        additional_results = fetch_additional_results(sect)
        page_html = page_html + "\n\n" + additional_results

    save_html(name, page_html)
    print("")
    print(f"Saved {name} file in output folder! DEMON IS HAPPY")
    print("")

# List of requested URLS
eifuku_monthly = {
    "name": "eifuku_monthly",
    "url": "https://www.jmpsa.or.jp/society/parking/search.php?qr%5B%5D=1&q=%E6%B0%B8%E7%A6%8F%E7%94%BA&p_pref=&p_sect="
 }

shibuya_weekly = {
    "name": "shibuya_weekly",
    "url": "https://www.jmpsa.or.jp/society/parking/area13/%E6%B8%8B%E8%B0%B7%E5%8C%BA-1.html"
 }

suginami_weekly = {
    "name": "suginami_weekly",
    "prefectural_id": 13,
    "section": "杉並区"
}

 # Standard data shape is as follows:
 # id = prefecture / 47 i.e. 1 - 47
 # sect = sub-areas/wards i.e. 新宿

scrape(suginami_weekly)

# Tokyo search results follow the pattern: https://www.jmpsa.or.jp/society/parking/area13/{ENTER WARD KANJI HERE}-1.html
# The sect: always corresponds to the area name. E.g. 新宿区

# Shibuya Search results
# https://www.jmpsa.or.jp/assets/module/maplist.php?id=13&types=1&offset=4&vs=0,0,1,0,0&sect=%E6%B8%8B%E8%B0%B7%E5%8C%BA&locations=&search=
# https://www.jmpsa.or.jp/assets/module/maplist.php?id=13&types=1&offset=5&vs=0,0,1,0,0&sect=%E6%B8%8B%E8%B0%B7%E5%8C%BA&locations=&search=
# https://www.jmpsa.or.jp/assets/module/maplist.php?id=13&types=1&offset=6&vs=0,0,1,0,0&sect=%E6%B8%8B%E8%B0%B7%E5%8C%BA&locations=&search=

# Shinjuku search result: https://www.jmpsa.or.jp/assets/module/maplist.php?id=13&types=1&offset=1&vs=0,0,1,0,0&sect=%E6%96%B0%E5%AE%BF%E5%8C%BA&locations=&search=