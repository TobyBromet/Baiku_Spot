from pathlib import Path
from bs4 import BeautifulSoup
import re
import json
from jmpsa_util import timestamp
from jmpsa_util import convert_jp_key_to_en

def parse_page(html):
    return BeautifulSoup(html, 'html.parser')

def seperate_detail_rows(html):
    return html.find_all(class_='p-parking-detail-table-tr')

def find_coordinates(html):
    iframe = html.find("iframe", src=lambda src: src and "maps/embed/v1/place" in src)
    if iframe:
        src_text = iframe.get("src", "maps")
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

def get_row_data(row):
    key = row.find(class_="p-parking-detail-table-ttl").text
    value = row.find(class_="p-parking-detail-table-txt").text
    key = convert_jp_key_to_en(key)
    return {
        "key": key,
        "value": value
    }

def find_name(html):
    return html.find('h2').text

def parse_details(spot_array):

    parsed_detail_result_array = []
    
    for spot in spot_array:
        html = parse_page(spot["html"])

        detail_rows = seperate_detail_rows(html)
        print(f"{len(detail_rows)} rows found")
        detail_data = {}

        for row in detail_rows: 
            row_data = get_row_data(row)
            detail_data[row_data["key"]] = row_data["value"]

        # Returns in an dict with string values E.g. {"latitude": "32.32109", "longitude": "23.104867" }
        coordinates = find_coordinates(html)
        detail_data["latitude"] = coordinates["latitude"]
        detail_data["longitude"] = coordinates["longitude"]


        parsed_spot_dict = {
            "name": find_name(html),
            "area_id": spot["area_id"],
            "detail_id": spot["detail_id"],
            "source_url": spot["source_url"],
            "enriched": True,
            "parsed_at": timestamp(),
            "fetched_at": spot["fetched_at"],
            "detail_data": detail_data
        }
        
        parsed_detail_result_array.append(parsed_spot_dict)
        print(parsed_spot_dict)

    manifest_update = {
        "counts": {
            "details_parsed": len(parsed_detail_result_array),
        }
    }
    
    return {"data": parsed_detail_result_array, "manifest_update": manifest_update}