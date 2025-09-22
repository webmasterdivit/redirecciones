import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse

import os
BASE_URL = os.environ.get("BASE_URL", "https://catenazapata.com")

visited = set()
urls = set()

def crawl(url, depth=0, max_depth=2):
    if url in visited or depth > max_depth:
        return
    visited.add(url)
    print(f"[Nivel {depth}] Visitando: {url}")
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/85.0.4183.121 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code != 200:
            print(f"[Nivel {depth}] Error {response.status_code} en: {url}")
            return
        soup = BeautifulSoup(response.text, "html.parser")
        for link in soup.find_all("a", href=True):
            href = link["href"]
            full_url = urljoin(url, href)
            parsed = urlparse(full_url)
            # Limitar solo al dominio base
            if parsed.netloc == urlparse(BASE_URL).netloc or parsed.netloc == '':
                if full_url not in urls:
                    urls.add(full_url)
                    print(f"[Nivel {depth+1}] Encontrada: {full_url}")
                    crawl(full_url, depth + 1, max_depth)
        print(f"[Nivel {depth}] Finalizado: {url}")
    except Exception as e:
        print(f"[Nivel {depth}] Error en {url}: {e}")

import csv

def main():
    print(f"Crawling {BASE_URL} ...")
    crawl(BASE_URL, depth=0, max_depth=2)
    csv_file = "urls.csv"
    with open(csv_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["url"])
        for u in sorted(urls):
            writer.writerow([u])
    print(f"Se han guardado {len(urls)} URLs en {csv_file}")

if __name__ == "__main__":
    main()
