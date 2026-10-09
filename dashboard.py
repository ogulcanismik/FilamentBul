import pandas as pd
import plotly.express as px
import streamlit as st

from database import connect, init_db

st.set_page_config(page_title="3D Filament Takip", layout="wide")
st.title("🚀 3D Yazıcı & Filament Fiyat Takip Paneli")

LATEST_SQL = """
SELECT p.name AS Urun, s.name AS Site, ph.price AS Fiyat, ph.timestamp AS Tarih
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

HISTORY_SQL = """
SELECT p.name AS Urun, s.name AS Site, ph.price AS Fiyat, ph.timestamp AS Tarih
FROM price_history ph
JOIN products p ON ph.product_id = p.id
JOIN sites s ON ph.site_id = s.id
ORDER BY ph.timestamp ASC
"""


def load(query: str) -> pd.DataFrame:
    with connect() as connection:
        return pd.read_sql_query(query, connection)


init_db()
df_latest = load(LATEST_SQL)
df_history = load(HISTORY_SQL)

if df_latest.empty:
    st.info("Henüz kayıt yok. Fiyatları almak için `python main.py` çalıştırın.")
    st.stop()

col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Toplam Ürün", df_latest["Urun"].nunique())
with col2:
    st.metric("Aktif Site", df_latest["Site"].nunique())
with col3:
    st.metric("Son Güncelleme", df_latest["Tarih"].max())

st.divider()
st.subheader("🛒 Güncel Piyasa Durumu (En Son Taramalar)")
st.dataframe(df_latest, width="stretch")

st.divider()
st.subheader("📈 Tarihsel Fiyat Değişimi")
selected = st.selectbox("Analiz edilecek ürünü seçin:", df_history["Urun"].unique())
history = df_history[df_history["Urun"] == selected]
fig = px.line(
    history,
    x="Tarih",
    y="Fiyat",
    color="Site",
    title=f"{selected} Fiyat Trendi",
    markers=True,
)
st.plotly_chart(fig, width="stretch")
