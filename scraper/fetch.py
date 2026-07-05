import requests
from bs4 import BeautifulSoup
from pathlib import Path
import re
import time

def fetch_html(url):
    print("fetching url...")
    response = requests.get(url)
    return response.text

def save_html(path, html):
    print("saving data...")
    output_path = Path(f"output/{path}.html")
    output_path.touch(exist_ok=True)
    output_path.write_text(html, encoding="utf-8")

def has_load_more(response):
    if "js-more-btn" in response:
        print("There is more meat to feast on")
        return True

def find_sect(response):
    sect = re.search(r"var\s+sect\s*=\s*['\"]([^'\"]+)['\"]", response)
    print(sect.group(1))
    return sect.group(1)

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

    # Steps for next time:
    # Need to run an until loop, until the get request fails.
    # At the end of each loop, I need to iterate the offset counter by 1
    # Every time a get a result, I want to add the text to the pre-existing text chunk.
    # Data cleaning would happen in the next step. 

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
            offset += 1 
            params["offset"] = offset
            print(f"Fetched results for page #{offset}")
            time.sleep(0.3)

    print("\n\n".join(additional_results))
    return "\n\n".join(additional_results)


def scrape(search):
    name = search.get("name")
    url = search["url"]
    print(f"Searching {name} @ {url}")
    response = fetch_html(url)
    # Do we need to scrape "Load more" buttons?
    if has_load_more(response) == True:
        sect = find_sect(response)
        additional_results = fetch_additional_results(sect)

    save_html(name, response)
    print(f"Saved {name} in output folder! DEMON IS HAPPY")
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

scrape(eifuku_monthly)
scrape(shibuya_weekly)

# Shibuya Search results
# https://www.jmpsa.or.jp/assets/module/maplist.php?id=13&types=1&offset=4&vs=0,0,1,0,0&sect=%E6%B8%8B%E8%B0%B7%E5%8C%BA&locations=&search=
# https://www.jmpsa.or.jp/assets/module/maplist.php?id=13&types=1&offset=5&vs=0,0,1,0,0&sect=%E6%B8%8B%E8%B0%B7%E5%8C%BA&locations=&search=
# https://www.jmpsa.or.jp/assets/module/maplist.php?id=13&types=1&offset=6&vs=0,0,1,0,0&sect=%E6%B8%8B%E8%B0%B7%E5%8C%BA&locations=&search=

# Shinjuku search result: https://www.jmpsa.or.jp/assets/module/maplist.php?id=13&types=1&offset=1&vs=0,0,1,0,0&sect=%E6%96%B0%E5%AE%BF%E5%8C%BA&locations=&search=