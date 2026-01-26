import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="3D Filament Takip", layout="wide")
st.title("🚀 3D Yazıcı & Filament Fiyat Takip Paneli")

# 1. SADECE EN GÜNCEL VERİLER (Tablo için)
def get_latest_prices():
    conn = sqlite3.connect('filament_takip.db')
    query = """
    SELECT p.name as Urun, s.name as Site, ph.price as Fiyat, ph.timestamp as Tarih
    FROM price_history ph
    JOIN products p ON ph.product_id = p.id
    JOIN sites s ON ph.site_id = s.id
    WHERE ph.timestamp = (
        SELECT MAX(timestamp) 
        FROM price_history 
        WHERE product_id = ph.product_id AND site_id = ph.site_id
    )
    ORDER BY ph.price ASC
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

# 2. TÜM GEÇMİŞ (Grafik için)
def get_all_history():
    conn = sqlite3.connect('filament_takip.db')
    query = """
    SELECT p.name as Urun, s.name as Site, ph.price as Fiyat, ph.timestamp as Tarih
    FROM price_history ph
    JOIN products p ON ph.product_id = p.id
    JOIN sites s ON ph.site_id = s.id
    ORDER BY ph.timestamp ASC
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

# Verileri çek
df_latest = get_latest_prices()
df_history = get_all_history()

# --- ÜST ÖZET PANELİ ---
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Toplam Ürün", df_latest['Urun'].nunique())
with col2:
    st.metric("Aktif Site", df_latest['Site'].nunique())
with col3:
    # En son ne zaman scrape yapıldığını gösterir
    st.metric("Son Güncelleme", df_latest['Tarih'].max())

st.divider()

# --- GÜNCEL LİSTE ---
st.subheader("🛒 Güncel Piyasa Durumu (En Son Taramalar)")
st.dataframe(df_latest, use_container_width=True)

# --- FİYAT ANALİZİ (GEÇMİŞ) ---
st.divider()
st.subheader("📈 Tarihsel Fiyat Değişimi")

secilen_urun = st.selectbox("Analiz edilecek ürünü seçin:", df_history['Urun'].unique())
urun_gecmisi = df_history[df_history['Urun'] == secilen_urun]

fig = px.line(urun_gecmisi, x="Tarih", y="Fiyat", color="Site", 
              title=f"{secilen_urun} Fiyat Trendi", markers=True)
st.plotly_chart(fig, use_container_width=True)