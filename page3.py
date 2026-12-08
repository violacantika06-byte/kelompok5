#! /usr/bin/env python3
# vim:fenc=utf-8
#
# Copyleft © 2026 Anung <anung@trisakti.ac.id>
# 2026-11-19 13:36
# Distributed under terms of the MIT license.

"""

"""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import yfinance as yf

GRAM_PER_OUNCE = 31.1035
KURS = {
    "USD": ("IDR=X", "Dolar AS"),
    "SGD": ("SGDIDR=X", "Dolar Singapura"),
    "EUR": ("EURIDR=X", "Euro"),
    "JPY": ("JPYIDR=X", "Yen Jepang"),
    "MYR": ("MYRIDR=X", "Ringgit Malaysia"),
    "AUD": ("AUDIDR=X", "Dolar Australia"),
    "GBP": ("GBPIDR=X", "Poundsterling"),
    "CNY": ("CNYIDR=X", "Yuan China"),
}
PERIODE = {"1 bulan": "1mo", "3 bulan": "3mo", "6 bulan": "6mo", "1 tahun": "1y"}


@st.cache_data(ttl=3600)
def muat_harga(ticker, periode):
    """Harga penutupan harian; Series kosong kalau gagal."""
    try:
        data = yf.Ticker(ticker).history(period=periode)["Close"]
    except Exception:
        return pd.Series(dtype=float)
    data.index = pd.to_datetime(data.index.date)
    return data[~data.index.duplicated(keep="last")]


def indeks100(seri):
    """Ubah deret jadi indeks: nilai pertama = 100."""
    return seri / seri.dropna().iloc[0] * 100


def garis(fig, seri, nama):
    fig.add_trace(go.Scatter(x=seri.index, y=seri.values, name=nama, mode="lines"))


st.title("Visualisasi Kurs dan Emas")
st.caption("Tren, peringkat perubahan, volatilitas, dan perbandingan kurs dengan emas.")

c1, c2 = st.columns([2, 1])
with c1:
    pilihan = st.multiselect(
        "Pilih mata uang (terhadap rupiah):", list(KURS),
        default=["USD", "SGD"], key="pilihan_kurs",
        format_func=lambda k: f"{k} · {KURS[k][1]}",
    )
with c2:
    nama_periode = st.selectbox("Periode:", list(PERIODE), index=1, key="periode")
periode = PERIODE[nama_periode]

if not pilihan:
    st.info("Pilih minimal satu mata uang.")
    st.stop()

kurs = {}
for kode in pilihan:
    s = muat_harga(KURS[kode][0], periode)
    if s.empty:
        st.warning(f"Data {kode} tidak berhasil diambil.")
    else:
        kurs[kode] = s
if not kurs:
    st.error("Tidak ada data kurs. Periksa koneksi internet lalu muat ulang.")
    st.stop()

emas_usd = muat_harga("GC=F", periode)        
usd_idr = muat_harga("IDR=X", periode)
emas_rp = (emas_usd * usd_idr / GRAM_PER_OUNCE).dropna()   

st.header("1 · Tren dan rata-rata bergerak")
a, b = st.columns([1, 1])
with a:
    kode1 = st.selectbox("Mata uang:", list(kurs), key="vis_tren")
with b:
    jendela = st.radio("Rata-rata bergerak:", [7, 30], horizontal=True,
                       format_func=lambda n: f"{n} hari")
s = kurs[kode1]
fig = go.Figure()
garis(fig, s, f"{kode1}/IDR")
garis(fig, s.rolling(jendela).mean(), f"Rata-rata {jendela} hari")
fig.update_layout(yaxis_title="Rp", margin=dict(l=0, r=0, t=10, b=0), height=350)
st.plotly_chart(fig, use_container_width=True)

st.header("2 · Peringkat perubahan")
perubahan = pd.Series({k: (v.iloc[-1] / v.iloc[0] - 1) * 100 for k, v in kurs.items()})
perubahan = perubahan.sort_values()
fig = go.Figure(go.Bar(
    x=perubahan.values, y=perubahan.index, orientation="h",
    marker_color=["#c0392b" if x < 0 else "#1e8449" for x in perubahan.values],
))
fig.update_layout(xaxis_title="Perubahan selama periode (%)",
                  margin=dict(l=0, r=0, t=10, b=0), height=80 + 40 * len(perubahan))
st.plotly_chart(fig, use_container_width=True)
st.caption("Hijau = rupiah melemah terhadap mata uang itu (kurs naik); merah = menguat.")

st.header("3 · Volatilitas harian")
vol = pd.Series({k: v.pct_change().std() * 100 for k, v in kurs.items()}).sort_values()
fig = go.Figure(go.Bar(x=vol.index, y=vol.values))
fig.update_layout(yaxis_title="Simpangan baku return harian (%)",
                  margin=dict(l=0, r=0, t=10, b=0), height=300)
st.plotly_chart(fig, use_container_width=True)
st.caption("Makin tinggi batang, makin besar naik-turun kurs dari hari ke hari.")

st.header("4 · Perbandingan kurs dengan emas")
kode4 = st.selectbox("Bandingkan dengan emas:", list(kurs), key="vis_banding")
gab = pd.concat({"kurs": kurs[kode4], "emas_rp": emas_rp, "emas_usd": emas_usd}, axis=1)
gab = gab.sort_index().ffill().dropna()

if len(gab) < 5:
    st.warning("Data emas tidak cukup untuk dibandingkan.")
else:
    ubah_kurs = (gab["kurs"].iloc[-1] / gab["kurs"].iloc[0] - 1) * 100
    ubah_emas = (gab["emas_rp"].iloc[-1] / gab["emas_rp"].iloc[0] - 1) * 100
    korelasi = gab["kurs"].pct_change().corr(gab["emas_usd"].pct_change())

    m1, m2, m3 = st.columns(3)
    m1.metric(f"Perubahan {kode4}/IDR", f"{ubah_kurs:+.2f}%")
    m2.metric("Perubahan emas (Rp/gram)", f"{ubah_emas:+.2f}%")
    m3.metric("Korelasi return harian", f"{korelasi:.2f}")

    fig = go.Figure()
    garis(fig, indeks100(gab["kurs"]), f"{kode4}/IDR")
    garis(fig, indeks100(gab["emas_rp"]), "Emas Rp/gram")
    fig.update_layout(yaxis_title="Indeks (awal = 100)",
                      margin=dict(l=0, r=0, t=10, b=0), height=350)
    st.plotly_chart(fig, use_container_width=True)


st.caption("Sumber: Yahoo Finance via yfinance. Data bersifat informatif, bukan saran investasi.")


