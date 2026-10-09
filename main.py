import logging

from database import init_db, save_prices
from scraper import SITES, scrape_site

logger = logging.getLogger(__name__)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    init_db()
    for site in SITES:
        logger.info("Scraping %s", site.name)
        save_prices(scrape_site(site), site.name, site.url)


if __name__ == "__main__":
    main()
