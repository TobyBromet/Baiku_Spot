import requests
from bs4 import BeautifulSoup
from pathlib import Path

# Current URL points to monthly parking in Eifuku only

URL = "https://www.jmpsa.or.jp/society/parking/search.php?qr%5B%5D=1&q=%E6%B0%B8%E7%A6%8F%E7%94%BA&p_pref=&p_sect="
page = requests.get(URL)

output_path = Path("output/eifukucho_search.html")
output_path.write_text(page.text, encoding="utf-8")


parsed_page = BeautifulSoup(page.text, 'html.parser')


parking_spots = parsed_page.find_all(class_="p-parking-prefecture-wrap")

parking_spots_path = Path("output/eifuku_search_parking_spots")
parking_spots_path.write_text("\n\n".join(str(spot) for spot in parking_spots), encoding="utf-8")