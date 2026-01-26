import filamentmarketim_scraper
import robo90_scraper
import teknomarket_scraper

def scrape(scraper, site_name):
    names, prices = scraper.run_scraper()
    scraper.db_kaydet(names, prices, site_name, scraper.url) 

if __name__ == "__main__":
    filamentmarketim = filamentmarketim_scraper.FilamentMarketimScraper()
    scrape(filamentmarketim, "filamentmarketim")

    robo90 = robo90_scraper.Robo90Scraper()
    scrape(robo90, "robo90")

    teknomarket = teknomarket_scraper.TeknoMarketScraper()
    scrape(teknomarket, "teknomarket")