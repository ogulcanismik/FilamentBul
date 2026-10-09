import logging
from dataclasses import dataclass

from constants import USER_AGENT
from normalize import normalize_product_name

logger = logging.getLogger(__name__)

NAVIGATION_TIMEOUT_MS = 50_000
MAX_PAGES = 100


@dataclass(frozen=True)
class Site:
    name: str
    url: str
    name_selector: str
    price_selector: str
    page_suffix: str
    wait_timeout_ms: int = 5_000


SITES = [
    Site(
        name="filamentmarketim",
        url="https://www.filamentmarketim.com/filament?siralama=cok-satanlar&list=stoktakiler",
        name_selector="a.c-p-i-link > div.title",
        price_selector="div.prices > div.sale-price",
        page_suffix="&sayfa={page}",
    ),
    Site(
        name="robo90",
        url="https://www.robo90.com/filament?stock=1",
        name_selector="a.col.col-12.listProductName",
        price_selector="div.fl.col-12.priceWrapper > div.text-custom-pink.text-bold.currentPrice",
        page_suffix="&pg={page}",
    ),
    Site(
        name="teknomarket",
        url="https://www.3dteknomarket.com/filament",
        name_selector="div.productName.detailUrl",
        price_selector="div.discountPrice",
        page_suffix="?sayfa={page}",
        wait_timeout_ms=50_000,
    ),
]


def _page_url(site: Site, page_number: int) -> str:
    if page_number == 1:
        return site.url
    return site.url + site.page_suffix.format(page=page_number)


def _read_listing(page, site: Site) -> list[tuple[str, str, str, str]] | None:
    from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

    try:
        page.wait_for_selector(site.price_selector, timeout=site.wait_timeout_ms)
    except PlaywrightTimeoutError:
        return None

    names = page.locator(site.name_selector).all()
    prices = page.locator(site.price_selector).all()
    if len(names) != len(prices):
        logger.warning(
            "%s listing length mismatch: %s names, %s prices",
            site.name,
            len(names),
            len(prices),
        )

    rows = []
    for name_node, price_node in zip(names, prices):
        raw_name = name_node.inner_text().strip()
        display, brand, material = normalize_product_name(raw_name)
        logger.debug("Raw product: %s -> %s", raw_name, display)
        rows.append((display, price_node.inner_text().strip(), brand, material))
    return rows


def scrape_site(site: Site) -> list[tuple[str, str, str, str]]:
    from playwright.sync_api import TimeoutError as PlaywrightTimeoutError, sync_playwright

    found: list[tuple[str, str, str, str]] = []
    seen: set[str] = set()

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        try:
            page = browser.new_context(user_agent=USER_AGENT).new_page()
            for page_number in range(1, MAX_PAGES + 1):
                url = _page_url(site, page_number)
                logger.info("Fetching %s", url)
                try:
                    page.goto(url, timeout=NAVIGATION_TIMEOUT_MS)
                except PlaywrightTimeoutError:
                    logger.warning("Timed out opening %s", url)
                    break

                batch = _read_listing(page, site)
                if not batch:
                    break

                new_items = 0
                for row in batch:
                    name = row[0]
                    if name in seen:
                        logger.debug("Duplicate product: %s", name)
                        continue
                    seen.add(name)
                    found.append(row)
                    new_items += 1

                if new_items == 0:
                    logger.info("Stopping %s; this page had no new products", site.name)
                    break
            else:
                logger.warning("Stopped %s at the %s page limit", site.name, MAX_PAGES)
        finally:
            browser.close()

    logger.info("%s: collected %s products", site.name, len(found))
    return found
