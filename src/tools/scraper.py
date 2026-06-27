import os
import json
import requests
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

class Scraper:
    def __init__(self, use_playwright: bool = False, use_firecrawl: bool = False, cookies_file: str = "cookies.json"):
        self.use_playwright = use_playwright
        self.use_firecrawl = use_firecrawl
        self.firecrawl_api_key = os.getenv("FIRECRAWL_API_KEY")
        
        # Load session persistence (Cookies/Headers)
        self.cookies = []
        self.custom_headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36"
        }
        
        if os.path.exists(cookies_file):
            try:
                with open(cookies_file, "r") as f:
                    self.cookies = json.load(f)
            except Exception as e:
                print(f"Warning: Failed to load {cookies_file} - {e}")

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
            # Inject session cookies into requests
            session = requests.Session()
            session.headers.update(self.custom_headers)
            for cookie in self.cookies:
                session.cookies.set(cookie.get('name'), cookie.get('value'), domain=cookie.get('domain'))
                
            response = session.get(url, timeout=10)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, 'html.parser')
            text = ' '.join([p.get_text() for p in soup.find_all('p')])
            return text.strip()
        except Exception as e:
            return f"BS4 Error scraping {url}: {str(e)}"

    def _scrape_playwright(self, url: str) -> str:
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                
                # Session persistence: inject cookies into context
                context = browser.new_context(extra_http_headers=self.custom_headers)
                if self.cookies:
                    # Playwright expects a specific cookie schema (name, value, url or domain)
                    context.add_cookies(self.cookies)
                    
                page = context.new_page()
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
            # Firecrawl currently accepts custom headers in its options payload for authenticated scraping
            payload = {
                "url": url,
                "pageOptions": {
                    "headers": self.custom_headers
                }
            }
            response = requests.post("https://api.firecrawl.dev/v1/scrape", headers=headers, json=payload)
            response.raise_for_status()
            data = response.json()
            return data.get("data", {}).get("markdown", "")
        except Exception as e:
            return f"Firecrawl Error scraping {url}: {str(e)}"
