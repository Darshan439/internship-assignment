import sys
import csv
import requests
from bs4 import BeautifulSoup


BASE_URL = "https://mdcomputers.in/index.php"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}


def scrape_products(search_term: str):
    """Fetch and parse product listings for a given search term."""
    params = {"route": "product/search", "search": search_term}
    response = requests.get(BASE_URL, params=params, headers=HEADERS, timeout=15)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    products = []

    # Product cards on MDComputers listing pages
    for card in soup.select(".product-thumb"):
        name_tag = card.select_one(".caption h4 a") or card.select_one(".name a")
        price_tag = card.select_one(".price")
        link_tag = card.select_one("a")

        if not name_tag:
            continue

        name = name_tag.get_text(strip=True)
        price = price_tag.get_text(strip=True) if price_tag else "N/A"
        link = link_tag["href"] if link_tag and link_tag.has_attr("href") else "N/A"

        products.append({"name": name, "price": price, "link": link})

    return products


def save_to_csv(products, filename="mdcomputers_results.csv"):
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["name", "price", "link"])
        writer.writeheader()
        writer.writerows(products)


def main():
    if len(sys.argv) < 2:
        print('Usage: python mdcomputers_scraper.py "search term"')
        sys.exit(1)

    search_term = sys.argv[1]
    print(f"Searching MDComputers for: {search_term}")

    products = scrape_products(search_term)

    if not products:
        print("No products found. The site's HTML structure may have changed, "
              "or the search term returned zero results.")
        return

    for p in products:
        print(f"{p['name']} | {p['price']} | {p['link']}")

    save_to_csv(products)
    print(f"\nSaved {len(products)} results to mdcomputers_results.csv")


if __name__ == "__main__":
    main()
