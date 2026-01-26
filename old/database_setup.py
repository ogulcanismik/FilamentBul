import sqlite3

def init_db():
    # Veritabanı dosyasını oluşturur ve bağlanır
    conn = sqlite3.connect('filament_takip.db')
    cursor = conn.cursor()

    # 1. Ürünler Tablosu
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            brand TEXT,
            category TEXT -- Yazıcı, Filament vb.
        )
    ''')

    # 2. Siteler Tablosu
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sites (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            base_url TEXT
        )
    ''')

    # 3. Fiyat Geçmişi Tablosu (Foreign Key'ler ile bağlı)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS price_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER,
            site_id INTEGER,
            price REAL,
            currency TEXT DEFAULT 'TL',
            stock_status BOOLEAN,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (product_id) REFERENCES products (id),
            FOREIGN KEY (site_id) REFERENCES sites (id)
        )
    ''')

    conn.commit()
    conn.close()
    print("Veritabanı ve tablolar başarıyla oluşturuldu!")

if __name__ == "__main__":
    init_db()