import requests
from bs4 import BeautifulSoup
import pandas as pd
import time

BASE_URL = "https://www.jumia.com.eg"
START_URL = "https://www.jumia.com.eg/laptops/"

headers = {
    "User-Agent": "Mozilla/5.0"
}

all_products = []
seen_links = set()

url = START_URL

while url:
    response = requests.get(url, headers=headers, timeout=20)
    soup = BeautifulSoup(response.text, "html.parser")

    products = soup.select("article.prd")

    for product in products:
        name_tag = product.select_one("h3.name")
        price_tag = product.select_one("div.prc")
        old_price_tag = product.select_one("div.old")
        discount_tag = product.select_one("div.bdg._dsct, div.bdg._mall._xs, div.bdg._dsct._sm")
        rating_tag = product.select_one("div.stars._s")
        link_tag = product.select_one("a.core")

        if not (name_tag and price_tag and link_tag and link_tag.get("href")):
            continue

        href = link_tag.get("href")
        full_link = href if href.startswith("http") else BASE_URL + href

        if full_link in seen_links:
            continue
        seen_links.add(full_link)

        all_products.append({
            "Name": name_tag.get_text(strip=True),
            "Current Price": price_tag.get_text(strip=True),
            "Old Price": old_price_tag.get_text(strip=True) if old_price_tag else "N/A",
            "Discount": discount_tag.get_text(strip=True) if discount_tag else "N/A",
            "Rating": rating_tag.get_text(strip=True) if rating_tag else "N/A",
            "Link": full_link
        })

    next_tag = soup.select_one('a[aria-label="Next Page"], a.pg[aria-label="Next Page"]')

    if next_tag and next_tag.get("href"):
        next_href = next_tag.get("href")
        url = next_href if next_href.startswith("http") else BASE_URL + next_href
        time.sleep(1)
    else:
        url = None

df = pd.DataFrame(all_products)

print(df.head())
print("Rows:", len(df))

df.to_excel("jumia_products_advanced.xlsx", index=False)
print("Advanced scraping done ✅")