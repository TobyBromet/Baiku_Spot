from pathlib import Path
from bs4 import BeautifulSoup
import re
import json

def parse_page(page):
    return BeautifulSoup(page, 'html.parser')

def seperate_listings(page_html):
    return page_html.find_all(class_="p-parking-prefecture-wrap")

def find_name(html):
    name = html.find(class_="p-parking-prefecture-map-ttl")
    print(name.text)
    return name.text

def find_address(html):
    address = html.find(class_="p-parking-prefecture-map-txt")
    return address.text

def find_reservation_required(name):
    if "予約" in name:
        return "required"
    else:
        return "unknown"

def find_coordinates(html):
    iframe = html.find("iframe")
    if iframe:
        src_text = iframe.get("src")
        match = re.search(r"q=(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)", src_text)

        if match:
            return {
            "latitude": match.group(1),
            "longitude": match.group(2)
            }
    else:
        return {
            "latitude": "unknown",
            "longitude": "unknown"
            }


def find_source_url(html):
    link_html = html.find(class_="m-c-link")
    link_url = link_html.get("href")
    return link_url

def find_price(html):
    price_div = html.find_all(class_='p-parking-prefecture-table-txt-box')[1]
    price = price_div.get("p-parking-prefecture-table-txt")

def save_parsed_json(area_name, data):
    print("saving data...")
    output_path = Path(f"output/jmpsa_parsed/{area_name}.json")
    output_path.touch(exist_ok=True)
    output_path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )


def jmpsa_parser(output_file_path, area_name):

    file = Path(output_file_path)
    page_content = file.read_text()
        
    page_html = parse_page(page_content)
    seperated_listings = seperate_listings(page_html)

    if "weekly" in area_name:
        parking_type = "weekly"

    parking_spots_array = []

    for html in seperated_listings:

        name = find_name(html)
        reservation = find_reservation_required(name)
        # Returns in an dict with string values E.g. {"latitude": "32.32109", "longitude": "23.104867" }
        coordinates = find_coordinates(html)
        latitude = coordinates["latitude"]
        longitude = coordinates["longitude"]
        parking_spot_url = find_source_url(html)
        price = find_price(html)

        spot_dict = {
            "name": name,
            "reservation": reservation,
            "latitude": latitude,
            "longitude": longitude,
            "parking_spot_url": parking_spot_url,
            "price": price,
            "parking_type": parking_type,
            "enriched": False
        }

        parking_spots_array.append(spot_dict)
    
    print(parking_spots_array)
    save_parsed_json(area_name, parking_spots_array)

shibuya_weekly_path = "output/shibuya_weekly.html"

jmpsa_parser(shibuya_weekly_path, "shibuya_weekly")

