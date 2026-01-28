import datetime
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
from constants import BRANDS, COLORS, MATERIALS, COLOR_MAP
import sqlite3

class BaseScraper:
    def __init__(self):
        self.user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

    def get_all_data(self):
        raise NotImplementedError("Her site kendi get_all_data metodunu yazmalı!")

    def get_page_content(self, url):
        with sync_playwright() as p:
            # headless=True arka planda çalıştırır, hata ayıklarken False yapabilirsin
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(user_agent=self.user_agent)
            page = context.new_page()
            
            try:
                page.goto(url, timeout=50000)
            except PlaywrightTimeoutError:
                browser.close()
                return None
            
            # Child sınıfların kullanması için veriyi ayıkla
            result = self.parse(page)
            
            browser.close()
            return result

    def parse(self, page):
        raise NotImplementedError("Her site kendi parse metodunu yazmalı!")

    def tr_lower(self, text):
        translation_table = str.maketrans("İIŞĞÜÖÇ", "iışğüöç")
        return text.translate(translation_table).lower()

    def normalize_color_name(self, raw_name):
        text = self.tr_lower(raw_name.strip())
        
        for standard_color, variations in COLOR_MAP.items():
            if any(v.lower() == text for v in variations):
                return standard_color

        fallback_color = next((color for color in COLORS if color in text), "Undefined")
        return fallback_color # Renk bulunamazsa

    def normalize_product_name(self, raw_name):
        # Ürün adını normalize etme işlemleri burada yapılabilir
        raw_name = raw_name.strip().lower()

        brand = next((b for b in BRANDS if b in raw_name), "other")
        color = self.normalize_color_name(raw_name)
        material = next((m for m in MATERIALS if m in raw_name), "other")

        is_refill = "makarasız" in raw_name or "refill" in raw_name

        standard_name = f"{brand.capitalize()} {material.upper()}"
        if "silk" in raw_name: standard_name += " Silk"
        if "hyper" in raw_name or "HS" in raw_name: standard_name += " Hyper"
        if "fast" in raw_name: standard_name += " Fast"
        if "eco" in raw_name: standard_name += " Eco"
        if "smart" in raw_name: standard_name += " Smart"
        if "stone" in raw_name: standard_name += " Stone"
        if "marble" in raw_name: standard_name += " Marble"
        if "luminous" in raw_name: standard_name += " Luminous"
        if "wood" in raw_name or "ahşap" in raw_name: standard_name += " Wood"
    
        standard_name += f" - {color.capitalize()}"
        if is_refill: standard_name += " (Refill)"
    
        print(f"Normalized product name: {standard_name}")
        return standard_name


    def db_kaydet(self, name_results, price_results, site_name, site_url):
        conn = sqlite3.connect('filament_takip.db')
        cursor = conn.cursor()

        # 1. SITE_ID Çözme (Yoksa oluştur, varsa ID'sini getir)
        cursor.execute("INSERT OR IGNORE INTO sites (name, base_url) VALUES (?, ?)", (site_name, site_url))
        cursor.execute("SELECT id FROM sites WHERE name = ?", (site_name,))
        site_id = cursor.fetchone()[0]

        for name, price in zip(name_results, price_results):
            print(f"Veritabanına kaydediliyor: {name} | Fiyat: {price}")

            if("other" in name.lower()):
                print("⚠️ Ürün adı 'other' içeriyor, atlanıyor.")
                continue

            # 3. PRODUCT_ID Çözme
            cursor.execute("INSERT OR IGNORE INTO products (name, brand, material) VALUES (?, ?, ?)", (name, name.split()[0], name.split()[1],))
            cursor.execute("SELECT id FROM products WHERE name = ?", (name,))
            product_id = cursor.fetchone()[0]

            # 4. Fiyat ve Para Birimi Temizleme
            # "499,00 TL" -> 499.0
            try:
                price = price.replace("₺", "").strip()
                price_raw = price.replace(".", "").replace(",", ".").replace("TL", "").strip()
                price_val = float(price_raw)
                currency = "TL"
            except:
                print("⚠️ Fiyat okunamadı, atlanıyor.")
                continue # Fiyat okunamıyorsa bu ürünü atla

            # 5. Price_History Tablosuna Kayıt (Görseldeki 7 Sütun)
            cursor.execute('''
                INSERT INTO price_history (product_id, site_id, price, currency, stock_status, timestamp)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                product_id, 
                site_id, 
                price_val, 
                currency, 
                1, # stock_status: 1 (True) varsayıyoruz
                datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S") # timestamp
            ))

        conn.commit()
        conn.close()
        print(f"✅ {len(name_results)} ürün için fiyat geçmişi güncellendi.")