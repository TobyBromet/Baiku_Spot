from pathlib import Path
from bs4 import BeautifulSoup
import re
import json

def parse_page(html):
    return BeautifulSoup(html, 'html.parser')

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
        detail_data = {}

        for row in detail_rows: 
            print("Row found")
            row_data = get_row_data(row)
            detail_data[row_data["key"]] = row_data["value"]
            print(row_data)

        # Returns in an dict with string values E.g. {"latitude": "32.32109", "longitude": "23.104867" }
        coordinates = find_coordinates(html)
        detail_data["latitude"] = coordinates["latitude"]
        detail_data["longitude"] = coordinates["longitude"]
        print(coordinates)

        parsed_spot_dict = {
            "parking_spot_url": spot["source_url"],
            "area_id": spot["area_id"],
            "detail_id": spot["detail_id"],
            "enriched": True,
            "detail_data": detail_data
        }
        
        parsed_detail_result_array.append(parsed_spot_dict)

    manifest_update = {
        "counts": {
            "detail_parsed": len(parsed_detail_result_array),
        }
    }
    
    return {"data": parsed_detail_result_array, "manifest_update": manifest_update}