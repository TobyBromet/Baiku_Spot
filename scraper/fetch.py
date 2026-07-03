import requests
from pathlib import Path

def fetch_html(url):
    print("fetching url...")
    response = requests.get(url)
    return response.text

def save_html(path, html):
    print("saving data...")
    output_path = Path(f"output/{path}.html")
    output_path.touch(exist_ok=True)
    output_path.write_text(html, encoding="utf-8")

def scrape(search):
    name = search.get("name")
    url = search["url"]
    print(f"Searching {name} @ {url}")
    response = fetch_html(url)
    save_html(name, response)
    print(f"Saved {name} in output folder! DEMON IS HAPPY")

# List of requested URLS
eifuku_monthly = {
    "name": "eifuku_monthly",
    "url": "https://www.jmpsa.or.jp/society/parking/search.php?qr%5B%5D=1&q=%E6%B0%B8%E7%A6%8F%E7%94%BA&p_pref=&p_sect="
 }

scrape(eifuku_monthly)


