import datetime
import requests
import json
from thefuzz import fuzz
from urllib.parse import quote
from bs4 import BeautifulSoup

SITES = [
    {
        "site_name": "Filament Marketim",
        "search_url": "https://www.filamentmarketim.com/arama?k=",
        "name_tag": "a.c-p-i-link > div.title",
        "price_tag": "div.sale-price"
    },
    {
        "site_name": "3DCIM",
        "search_url": "https://3dcim.com/Arama?1&kelime=",
        "name_tag": "div.productName.detailUrl",
        "price_tag": "div.discountPrice > span.discountPriceSpan"
    },
]

ITEMS = [
    "eSUN PLA+ Mor Filament",
    "eSUN PLA+ Magenta Filament",
    "eSUN PLA+ Pembe Filament",
    "eSUN PLA+ Lilac Filament",
    "eSUN PLA+ Turuncu Filament",
    "eSUN PLA+ Mavi Filament",
    "eSUN PLA+ Açık Mavi Filament",
    "eSUN PLA+ Uzay Mavisi Filament",
    "eSUN PLA+ Bebek Mavisi Filament",
    "eSUN PLA+ RGB Blue Filament",
    "eSUN PLA+ Kemik Beyaz Filament",
    "eSUN PLA Basic Kemik Beyaz Filament",
    "eSUN PLA+ Magenta Filament",
    "eSUN PLA+ Kırmızı Filament"
]


def fetch_price(site_info, item):
    encoded_urun = quote(item)
    url = f"{site_info['search_url']}{encoded_urun}"

    headers = {"User-Agent": "Mozilla/5.0"}
    response = requests.get(url, headers=headers, timeout=10)
    
    if response.status_code == 200:
        soup = BeautifulSoup(response.content, "html.parser")
        
        try:
            prodName = soup.select_one(site_info["name_tag"]).text.strip()
            prodPrice = soup.select_one(site_info["price_tag"]).text.strip()
        except AttributeError:
            print(f"Product not found for item '{item}' on site '{site_info['site_name']}'")
            return None

        print(f"Site: {site_info['site_name']}")
        print(f"Product Name: {prodName}")
        print(f"Price: {prodPrice}\n")

        prodName = match_item(prodName, ITEMS)

        data = {
            "site": site_info["site_name"],
            "product_name": prodName,
            "price": prodPrice,
            "date": str(datetime.datetime.now())
        }

        return data
    else:
        print(f"Error: {response.status_code}")


def save_price(new_data):
    filename = "prices.json"
    with open(filename, "r", encoding="utf-8") as f:
            try:
                data = json.load(f)
            except json.JSONDecodeError:
                data = []

    data.append(new_data)  # Add the new data to the list

    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)


def match_item(input_name, target_list):
    highest_score = 0
    closest_item = None
    
    for target in target_list:
        score = fuzz.token_sort_ratio(input_name, target)
        if score > highest_score:
            highest_score = score
            closest_item = target
            
    # Eğer benzerlik %80'den büyükse "aynı ürün" kabul et
    if highest_score >= 80:
        print(f"Matched '{input_name}' to '{closest_item}' with score {highest_score}\n")
        return closest_item
    return input_name


if __name__ == "__main__":
    for site in SITES:
        for item in ITEMS:
            data_to_save = fetch_price(site, item)
            if data_to_save:
                save_price(data_to_save)