from pathlib import Path
from bs4 import BeautifulSoup
import re
import json

def parse_page(html):
    return BeautifulSoup(html, 'html.parser')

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

def seperate_detail_rows(html):
    return html.find_all(class_='p-parking-detail-table-tr')

def find_coordinates(html):
    iframe = html.find("iframe", src=lambda src: src and "maps/embed/v1/place" in src)
    print(iframe)
    if iframe:
        src_text = iframe.get("src", "maps")
        print(src_text)
        match = re.search(r"q=(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)", src_text)
        print(f"{match}")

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

def find_price(html):
    price_div = html.find_all(class_='p-parking-prefecture-table-txt-box')[1]
    price = price_div.get("p-parking-prefecture-table-txt")
    return price

def get_row_data(row):
    key = row.find(class_="p-parking-detail-table-ttl").text
    value = row.find(class_="p-parking-detail-table-txt").text
    return {
        "key": key,
        "value": value
    }

def parse_details(spot_array):

    print(f"{spot_array[1]}")

    parsed_detail_result_array = []
    
    for spot in spot_array:
        html = parse_page(spot["html"])

        print(html)

        detail_rows = seperate_detail_rows(html)
        row_data_hash = {}

        for row in detail_rows: 
            print("Row found")
            row_data = get_row_data(row)
            key = row_data["key"]
            value = row_data["value"]
            row_data_hash[f"{key}"]: f"{value}"
            print(row_data)

        # Returns in an dict with string values E.g. {"latitude": "32.32109", "longitude": "23.104867" }
        coordinates = find_coordinates(html)
        latitude = coordinates["latitude"]
        longitude = coordinates["longitude"]
        print(coordinates)

        parsed_spot_dict = {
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
        
        parsed_detail_result_array.append(parsed_spot_dict)

        manifest_update = {
            "counts": {
                "basic_records_found": len(seperated_listings),
                "basic_records_parsed": len(parking_spots_array)
            }
        }
    
    return {"data": parsed_detail_result_array, "manifest_update": manifest_update}