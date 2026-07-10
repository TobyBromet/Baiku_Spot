from pathlib import Path
from bs4 import BeautifulSoup
import re
import json

def parse_page(html):
    return BeautifulSoup(html, 'html.parser')

def seperate_listings(page_html):
    return page_html.find_all(class_="p-parking-prefecture-wrap")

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


def ward_parser(html, params):
    page_html = parse_page(html)
    seperated_listings = seperate_listings(page_html)

    parking_spots_array = []

    for html in seperated_listings:

        parking_spot_url = find_source_url(html)
        area_id = find_area_id(f"{parking_spot_url}")
        detail_id = find_detail_id(f"{parking_spot_url}")

        spot_dict = {
            "parking_spot_url": parking_spot_url,
            "area_id": area_id,
            "detail_id": detail_id,
            "parking_type": f"{params.get('query_type')}",
            "enriched": False
        }

        parking_spots_array.append(spot_dict)

        manifest_update = {
            "counts": {
                "basic_records_found": len(seperated_listings),
                "basic_records_parsed": len(parking_spots_array)
            }
        }
    
    return {"data": parking_spots_array, "manifest_update": manifest_update}
