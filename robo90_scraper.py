from base_scraper import BaseScraper
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

class Robo90Scraper(BaseScraper):

    url = "https://www.robo90.com/filament?stock=1"

    def run_scraper(self):
        data = self.get_page_content(self.url)
    
        page_counter = 1;

        all_names = []
        all_prices = []

        duplicate_counter = 0
        while(data and duplicate_counter < 32):
            duplicate_counter = 0
            for name, price in zip(data['names'], data['prices']):
                if(name in all_names):
                    duplicate_counter += 1
                    print(f"Duplicate found: {name}")
                else:
                    all_names.append(name)
                    all_prices.append(price)
            page_counter += 1
            data = self.get_page_content(self.url+"&pg="+str(page_counter))
        
        return all_names, all_prices

    def parse(self, page):
        print("Robo90 sitesinden veri çekiliyor...")

        name_tag = "a.col.col-12.listProductName"
        price_tag = "div.fl.col-12.priceWrapper > div.text-custom-pink.text-bold.currentPrice"
        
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