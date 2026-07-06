from pathlib import Path
from bs4 import BeautifulSoup
import re

def parse_page(page):
    return BeautifulSoup(page.text, 'html.parser')

def seperate_listings(page_html):
    return page_html.find_all(class_="p-parking-prefecture-wrap")

def find_name(html)
    name = html.find(class_="p-parking-prefecture-map-ttl")
    print(name.text)
    return name.text

def find_address(html)
    address = html.find(class_="p-parking-prefecture-map-txt")
    return address.text

def find_reservation_required(html)
    if "予約" in name:
        return "required"
    else:
        return "unknown"

def find_coordinates(html)
    iframe = html.find("iframe")
    if iframe:
        src_text = iframe.get("src")
        match = re.search(r"q=(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)", src_text)
        if not match:
            return {
            "latitude": None,
            "longitude": None
            }

        return {
            "latitude": float(match.group(1)),
            "longitude": float(match.group(2))
            }
    else:
        return "unknown"


def find_source_url(html)

def find_price(html)


def jmpsa_parser(output_file_path, name)
    page_html = parse_page(output_file_path.text)
    seperated_listings = seperate_listings(page_html)
    if "weekly" in name.text:
        parking_type = "weekly"

    {name}_parking_spots_array = []

    for html in seperated_listings:

        spot_dict = {}

        name = find_name(html)
        reservation = find_reservation_required(name)
        # Returns in an dict with float values E.g. {"latitude": 32.32109, "longitude": 23.104867 }
        coordinates = find_coordinates(html)
        latitude = coordinates[0]
        longitude = coordinates[1]
        source_url = find_source_url(html)
        price = find_price(html)




        spot_dict["reservation_required"] = "reservation required"



parking_spots_path = Path("output/eifuku_search_parking_spots")
parking_spots_path.write_text("\n\n".join(str(spot) for spot in parsed_jmpsa_parking_spots), encoding="utf-8")

parking_spots_array = []

for spot in parsed_jmpsa_parking_spots:
    spot_dict = {}
    name = spot.find(class_="p-parking-prefecture-map-ttl")
    print(name.text)
    if "予約" in name.text:
        spot_dict["reservation_required"] = "reservation required"

    spot_dict["name"] = name.text
    parking_spots_array.append(spot_dict)
    
print(parking_spots_array)