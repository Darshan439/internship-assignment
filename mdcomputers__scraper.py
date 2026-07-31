import re
import sys
import csv
import requests
from bs4 import BeautifulSoup


BASE_URL = "https://mdcomputers.in/"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}

PRICE_RE = re.compile(r"\u20b9[\d,]+")


def scrape_products(search_term: str):
    """Fetch and parse product listings for a given search term."""
    params = {"route": "product/search", "search": search_term}
    response = requests.get(BASE_URL, params=params, headers=HEADERS, timeout=15)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    products = []
    seen_links = set()

    for heading in soup.find_all(["h3", "h4"]):
        link_tag = heading.find("a", href=True)
        if not link_tag or "/product/" not in link_tag["href"]:
            continue

        link = link_tag["href"]
        if link in seen_links:
            continue
        seen_links.add(link)

        name = link_tag.get_text(strip=True)
        if not name:
            continue

        price = "N/A"
        container = heading.parent or heading
        search_scope = container.find_all_next(limit=6)
        for el in [container] + search_scope:
            text = el.get_text(" ", strip=True) if hasattr(el, "get_text") else ""
            match = PRICE_RE.findall(text)
            if match:
                price = match[-1]
                break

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
