from pathlib import Path
from bs4 import BeautifulSoup
import re
import json

def parse_page(html):
    return BeautifulSoup(html, 'html.parser')

def seperate_listings(page_html):
    return page_html.find_all(class_="p-parking-prefecture-wrap")

def find_name(html):
    name = html.find(class_="p-parking-prefecture-map-ttl")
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

def find_area_id(parking_spot_url):
    area_id = (Path(parking_spot_url).parts[-2])
    return area_id

def find_detail_id(parking_spot_url):
    detail_id = Path(parking_spot_url).parts[-1]
    trimmed_detail_id = detail_id.strip(".html")
    return trimmed_detail_id

def find_price(html):
    price_div = html.find_all(class_='p-parking-prefecture-table-txt-box')[1]
    price = price_div.get("p-parking-prefecture-table-txt")
    return price

def ward_parser(html, params):
    page_html = parse_page(html)
    seperated_listings = seperate_listings(page_html)

    parking_spots_array = []

    for html in seperated_listings:

        name = find_name(html)
        reservation = find_reservation_required(name)
        # Returns in an dict with string values E.g. {"latitude": "32.32109", "longitude": "23.104867" }
        coordinates = find_coordinates(html)
        latitude = coordinates["latitude"]
        longitude = coordinates["longitude"]
        parking_spot_url = find_source_url(html)
        area_id = find_area_id(f"{parking_spot_url}")
        detail_id = find_detail_id(f"{parking_spot_url}")
        price = find_price(html)

        spot_dict = {
            "name": name,
            "reservation": reservation,
            "latitude": latitude,
            "longitude": longitude,
            "parking_spot_url": parking_spot_url,
            "area_id": area_id,
            "detail_id": detail_id,
            "price": price,
            "parking_type": f"{params.get('query_type')}",
            "enriched": False
        }

        parking_spots_array.append(spot_dict)

        manifest_updates = {
            "counts": {
                "basic_records_found": len(seperated_listings),
                "basic_records_parsed": len(parking_spots_array)
            }
        }
    
    return {"data": parking_spots_array, "manifest_update": manifest_updates}
