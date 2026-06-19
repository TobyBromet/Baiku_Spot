import requests

URL = "https://www.jmpsa.or.jp/society/parking/search.php?qr%5B%5D=1&q=%E6%B0%B8%E7%A6%8F%E7%94%BA&p_pref=&p_sect="
page = requests.get(URL)

print(page.text)