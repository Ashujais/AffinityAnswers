# scraper.py

import argparse
import csv
import time
from urllib.parse import urlencode

import requests
from bs4 import BeautifulSoup


BASE_URL = "https://mdcomputers.in/"


def scrape_products(search_term):
    params = {
        "route": "product/search",
        "search": search_term,
    }

    url = f"{BASE_URL}?{urlencode(params)}"

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/151.0 Safari/537.36"
        )
    }

    response = requests.get(url, headers=headers, timeout=20)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    products = []

    # MDComputers product cards
    for product in soup.select(".product-thumb"):
        name_tag = product.select_one(".name a")
        price_tag = product.select_one(".price-new")
        old_price_tag = product.select_one(".price-old")
        link_tag = product.select_one(".name a")
        image_tag = product.select_one("img")

        if not name_tag:
            continue

        products.append({
            "name": name_tag.get_text(" ", strip=True),
            "price": (
                price_tag.get_text(" ", strip=True)
                if price_tag else ""
            ),
            "old_price": (
                old_price_tag.get_text(" ", strip=True)
                if old_price_tag else ""
            ),
            "url": (
                link_tag.get("href", "")
                if link_tag else ""
            ),
            "image": (
                image_tag.get("src", "")
                if image_tag else ""
            ),
        })

    return products


def save_csv(products, filename="products.csv"):
    if not products:
        print("No products found.")
        return

    with open(filename, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=products[0].keys()
        )

        writer.writeheader()
        writer.writerows(products)

    print(f"Saved {len(products)} products to {filename}")


def main():
    parser = argparse.ArgumentParser(
        description="Scrape products from MDComputers"
    )

    parser.add_argument(
        "search",
        help="Product search term"
    )

    parser.add_argument(
        "-o",
        "--output",
        default="products.csv",
        help="Output CSV filename"
    )

    args = parser.parse_args()

    print(f"Searching MDComputers for: {args.search}")

    try:
        products = scrape_products(args.search)

        for product in products:
            print(
                f"{product['name']} | "
                f"{product['price']} | "
                f"{product['url']}"
            )

        save_csv(products, args.output)

    except requests.RequestException as error:
        print(f"Request failed: {error}")

    except Exception as error:
        print(f"Error: {error}")

    finally:
        # Be polite to the website.
        time.sleep(1)


if __name__ == "__main__":
    main()
