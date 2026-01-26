from base_scraper import BaseScraper
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

class TeknoMarketScraper(BaseScraper):

    url = "https://www.3dteknomarket.com/filament"

    def run_scraper(self):
        data = self.get_page_content(self.url)
    
        page_counter = 1;

        all_names = []
        all_prices = []

        duplicate_counter = 0
        while(data and duplicate_counter < 24):
            duplicate_counter = 0
            for name, price in zip(data['names'], data['prices']):
                if(name in all_names):
                    duplicate_counter += 1
                    print(f"Duplicate found: {name}")
                else:
                    all_names.append(name)
                    all_prices.append(price)
            page_counter += 1
            data = self.get_page_content(self.url+"?sayfa="+str(page_counter))
        
        return all_names, all_prices

    def parse(self, page):
        print("Teknomarket sitesinden veri çekiliyor...")

        name_tag = "div.productName.detailUrl"
        price_tag = "div.discountPrice"
        
        try:
            page.wait_for_selector(price_tag, timeout=50000)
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