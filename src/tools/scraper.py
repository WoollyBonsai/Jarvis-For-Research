import os
import requests
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

class Scraper:
    def __init__(self, use_playwright: bool = False, use_firecrawl: bool = False):
        self.use_playwright = use_playwright
        self.use_firecrawl = use_firecrawl
        self.firecrawl_api_key = os.getenv("FIRECRAWL_API_KEY")

    def scrape(self, url: str) -> str:
        """
        Scrape a URL using the preferred method (Firecrawl > Playwright > BS4)
        """
        if self.use_firecrawl and self.firecrawl_api_key:
            return self._scrape_firecrawl(url)
        elif self.use_playwright:
            return self._scrape_playwright(url)
        else:
            return self._scrape_bs4(url)

    def _scrape_bs4(self, url: str) -> str:
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, 'html.parser')
            # Extract text from paragraphs
            text = ' '.join([p.get_text() for p in soup.find_all('p')])
            return text.strip()
        except Exception as e:
            return f"BS4 Error scraping {url}: {str(e)}"

    def _scrape_playwright(self, url: str) -> str:
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()
                page.goto(url, wait_until="domcontentloaded", timeout=15000)
                content = page.content()
                browser.close()
                
                soup = BeautifulSoup(content, 'html.parser')
                text = ' '.join([p.get_text() for p in soup.find_all('p')])
                return text.strip()
        except Exception as e:
            return f"Playwright Error scraping {url}: {str(e)}"

    def _scrape_firecrawl(self, url: str) -> str:
        try:
            headers = {
                "Authorization": f"Bearer {self.firecrawl_api_key}",
                "Content-Type": "application/json"
            }
            # Firecrawl v1 API
            payload = {"url": url}
            response = requests.post("https://api.firecrawl.dev/v1/scrape", headers=headers, json=payload)
            response.raise_for_status()
            data = response.json()
            return data.get("data", {}).get("markdown", "")
        except Exception as e:
            return f"Firecrawl Error scraping {url}: {str(e)}"
