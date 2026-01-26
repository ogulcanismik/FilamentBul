from base_scraper import BaseScraper
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

class FilamentMarketimScraper(BaseScraper):

    url = "https://www.filamentmarketim.com/filament?siralama=cok-satanlar&list=stoktakiler"

    def run_scraper(self):
        data = self.get_page_content(self.url)
    
        page_counter = 1;

        all_names = []
        all_prices = []

        while(data):
            for name, price in zip(data['names'], data['prices']):
                all_names.append(name)
                all_prices.append(price)
            page_counter += 1
            data = self.get_page_content(self.url+"&sayfa="+str(page_counter))
        
        return all_names, all_prices

    def parse(self, page):
        print("FilamentMarketim sitesinden veri çekiliyor...")

        name_tag = "a.c-p-i-link > div.title"
        price_tag = "div.prices > div.sale-price"
        
        try:
            page.wait_for_selector(price_tag, timeout=5000)
        except PlaywrightTimeoutError:
            return None

        all_names = page.locator(name_tag).all()
        all_prices = page.locator(price_tag).all()

        names_list = []
        prices_list = []
        for name in all_names:
            raw_name = name.inner_text().strip()
            print(f"Raw product name: {raw_name}")
            names_list.append(self.normalize_product_name(raw_name))
        for price in all_prices:
            prices_list.append(price.inner_text().strip())

        return {"names": names_list, "prices": prices_list}