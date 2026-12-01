#! /usr/bin/env python3
# vim:fenc=utf-8
#
# Copyleft © 2026 Anung <anung@trisakti.ac.id>
# 2026-11-19 13:33
# Distributed under terms of the MIT license.

"""
Halaman 1 - Home: ringkasan kurs rupiah dan harga emas.
"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
import yfinance as yf

GAMBAR_WELCOME = Path(__file__).parent / "WELCOME_BIGDATA.png"
GRAM_PER_OUNCE = 31.1035

# kode: (ticker Yahoo Finance, nama)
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


def angka(x, desimal=0):
    teks = f"{x:,.{desimal}f}"
    return teks.replace(",", "X").replace(".", ",").replace("X", ".")


def rupiah(x):
    return "Rp " + angka(x, 0 if x >= 1000 else 2)


@st.cache_data(ttl=3600)
def muat_harga(ticker, periode):
    """Harga penutupan harian dari Yahoo Finance. Kosong kalau gagal."""
    try:
        data = yf.Ticker(ticker).history(period=periode)["Close"]
    except Exception:
        return pd.Series(dtype=float)
    data.index = pd.to_datetime(data.index.date)
    return data[~data.index.duplicated(keep="last")]


# ---------- Judul ----------
st.title("Dashboard Kurs dan Emas")
st.caption("Halaman Home")

if GAMBAR_WELCOME.exists():
    st.image(str(GAMBAR_WELCOME))

st.write(
    "Pantau nilai tukar rupiah terhadap beberapa mata uang dan harga emas dunia. "
    "Pilih halaman lain di menu sebelah kiri."
)

st.markdown("---")

# ---------- Pilihan pengguna ----------
c1, c2 = st.columns([2, 1])
with c1:
    pilihan_kurs = st.multiselect(
        "Pilih mata uang (dibandingkan terhadap rupiah):",
        list(KURS),
        default=["USD", "SGD"],
        format_func=lambda k: f"{k} · {KURS[k][1]}",
    )
with c2:
    nama_periode = st.selectbox("Periode:", list(PERIODE), index=1)

periode = PERIODE[nama_periode]

# ---------- Ambil data ----------
kurs_data = {k: muat_harga(KURS[k][0], periode) for k in pilihan_kurs}
gagal = [k for k, s in kurs_data.items() if s.empty]
kurs_data = {k: s for k, s in kurs_data.items() if not s.empty}

usd = muat_harga(KURS["USD"][0], periode)
emas_usd = muat_harga("GC=F", periode)
if not usd.empty and not emas_usd.empty:
    emas_idr = (emas_usd * usd.reindex(emas_usd.index, method="ffill") / GRAM_PER_OUNCE).dropna()
else:
    emas_idr = pd.Series(dtype=float)

if gagal:
    st.warning("Data belum bisa diambil untuk: " + ", ".join(gagal) + ". Cek internet lalu muat ulang.")

# ---------- Ringkasan ----------
st.subheader("📌 Ringkasan Indikator Utama")

if kurs_data:
    st.write("**Kurs terhadap rupiah (1 unit mata uang asing)**")
    kolom = st.columns(len(kurs_data))
    for kol, (kode, seri) in zip(kolom, kurs_data.items()):
        terakhir = seri.iloc[-1]
        delta = terakhir - seri.iloc[-2] if len(seri) > 1 else 0
        kol.metric(
            f"{kode}/IDR",
            rupiah(terakhir),
            f"{'+' if delta >= 0 else '-'}{angka(abs(delta), 0 if terakhir >= 1000 else 2)} dari hari sebelumnya",
            delta_color="off",
        )
else:
    st.info("Pilih minimal satu mata uang untuk menampilkan kurs.")

st.write("**Harga emas**")
e1, e2 = st.columns(2)
if not emas_usd.empty:
    d_usd = emas_usd.iloc[-1] - emas_usd.iloc[-2] if len(emas_usd) > 1 else 0
    e1.metric(
        "Emas dunia (USD per troy ounce)",
        "US$ " + angka(emas_usd.iloc[-1], 2),
        f"{'+' if d_usd >= 0 else '-'}{angka(abs(d_usd), 2)} dari hari sebelumnya",
        delta_color="off",
    )
else:
    e1.metric("Emas dunia (USD per troy ounce)", "-")
if not emas_idr.empty:
    d_idr = emas_idr.iloc[-1] - emas_idr.iloc[-2] if len(emas_idr) > 1 else 0
    e2.metric(
        "Emas dalam rupiah (Rp per gram)",
        rupiah(emas_idr.iloc[-1]),
        f"{'+' if d_idr >= 0 else '-'}{angka(abs(d_idr), 0)} dari hari sebelumnya",
        delta_color="off",
    )
else:
    e2.metric("Emas dalam rupiah (Rp per gram)", "-")

st.markdown("---")

# ---------- Grafik ----------
g1, g2 = st.columns(2)

with g1:
    st.subheader("Kurs terhadap rupiah")
    if kurs_data:
        tabel_kurs = pd.concat(kurs_data, axis=1)
        pakai_indeks = st.checkbox(
            "Tampilkan sebagai indeks (awal periode = 100)",
            value=len(kurs_data) > 1,
            help="Berguna untuk membandingkan mata uang yang nilainya jauh berbeda, misalnya JPY dan USD.",
        )
        if pakai_indeks:
            tabel_plot = tabel_kurs / tabel_kurs.apply(lambda c: c.dropna().iloc[0]) * 100
            label_y = "Indeks (awal periode = 100)"
        else:
            tabel_plot = tabel_kurs
            label_y = "Kurs (Rp)"
        grafik_kurs = px.line(
            tabel_plot,
            labels={"index": "Tanggal", "value": label_y, "variable": "Mata uang"},
        )
        st.plotly_chart(grafik_kurs)
    else:
        st.info("Grafik akan muncul setelah mata uang dipilih dan data berhasil diambil.")

with g2:
    st.subheader("Harga emas (Rp per gram)")
    if not emas_idr.empty:
        grafik_emas = px.line(
            emas_idr.to_frame("Emas (Rp/gram)"),
            labels={"index": "Tanggal", "value": "Rp per gram", "variable": ""},
        )
        st.plotly_chart(grafik_emas)
    else:
        st.info("Grafik emas akan muncul setelah data berhasil diambil.")

# ---------- Tabel ----------
if st.checkbox("Tampilkan tabel data"):
    bagian = dict(kurs_data)
    if not emas_usd.empty:
        bagian["Emas (USD/oz)"] = emas_usd
    if not emas_idr.empty:
        bagian["Emas (Rp/gram)"] = emas_idr
    if bagian:
        tabel = pd.concat(bagian, axis=1).sort_index(ascending=False)
        tabel.index = tabel.index.strftime("%d-%m-%Y")
        tabel.index.name = "Tanggal"
        st.dataframe(tabel.round(2))

# ---------- Sumber ----------
st.caption(
    "Sumber: Yahoo Finance lewat yfinance (kurs: ticker XXXIDR=X; emas: kontrak berjangka GC=F). "
    "Harga emas Rp per gram dihitung dari harga emas USD per troy ounce dikali kurs USD/IDR, "
    "dibagi 31,1035 gram per troy ounce. Data di-cache selama 1 jam."
)
