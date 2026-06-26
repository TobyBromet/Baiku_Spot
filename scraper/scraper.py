import requests
from bs4 import BeautifulSoup
from pathlib import Path

# Current URL points to monthly parking in Eifuku only
URL = "https://www.jmpsa.or.jp/society/parking/search.php?qr%5B%5D=1&q=%E6%B0%B8%E7%A6%8F%E7%94%BA&p_pref=&p_sect="
page = requests.get(URL)

# Prints overall HTML in output folder file
output_path = Path("output/eifukucho_search.html")
output_path.write_text(page.text, encoding="utf-8")

# Parses page into readable html
parsed_page = BeautifulSoup(page.text, 'html.parser')
# Returns array of separate parking spot result divs
parking_spots = parsed_page.find_all(class_="p-parking-prefecture-wrap")

# Prints array structure in output folder file
parking_spots_path = Path("output/eifuku_search_parking_spots")
parking_spots_path.write_text("\n\n".join(str(spot) for spot in parking_spots), encoding="utf-8")

parking_spots_array = []

for spot in parking_spots:
    spot_dict = {}
    name = spot.find(class_="p-parking-prefecture-map-ttl")
    print(name.text)
    spot_dict["name"] = name.text
    parking_spots_array.append(spot_dict)
    
print(parking_spots_array)