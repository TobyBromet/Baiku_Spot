import requests
from bs4 import BeautifulSoup
from pathlib import Path

# Current URL points to monthly parking in Eifuku only
URL = "https://www.jmpsa.or.jp/society/parking/search.php?qr%5B%5D=1&q=%E6%B0%B8%E7%A6%8F%E7%94%BA&p_pref=&p_sect="
jmpsa_page = requests.get(URL)

# Prints overall page HTML in output folder file
output_path = Path("output/eifukucho_search.html")
output_path.write_text(jmpsa_page.text, encoding="utf-8")

# Parses page into readable html
def parse_page(page):
    return BeautifulSoup(page.text, 'html.parser')

def jmpsa_parse_listings(page_html):
    return page_html.find_all(class_="p-parking-prefecture-wrap")

# Parse JMPSA HTML and then return array of separate parking spot result divs
jmpsa_html = parse_page(jmpsa_page)
parsed_jmpsa_parking_spots = jmpsa_parse_listings(jmpsa_html)

# Prints array structure in output folder file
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