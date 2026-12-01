#! /usr/bin/env python3
# vim:fenc=utf-8
#
# Copyleft © 2026 Anung <anung@trisakti.ac.id>
# 2026-11-19 13:33
# Distributed under terms of the MIT license.

"""
Halaman 1 - Home: ringkasan inflasi dan kurs.
"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
import yfinance as yf

BASE_DIR = Path(__file__).parent
DATA_INFLASI = BASE_DIR / "data" / "inflasi_bulanan.csv"
GAMBAR_WELCOME = BASE_DIR / "WELCOME_BIGDATA.png"
NAMA_BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun",
              "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]


def label_bulan(tanggal):
    return f"{NAMA_BULAN[tanggal.month - 1]} {tanggal.year}"


def persen(x):
    return f"{x:.2f}%".replace(".", ",")


def rupiah(x):
    return "Rp " + f"{x:,.0f}".replace(",", ".")


@st.cache_data
def muat_inflasi():
    df = pd.read_csv(DATA_INFLASI, parse_dates=["bulan"]).sort_values("bulan")
    df["label"] = df["bulan"].apply(label_bulan)
    return df.reset_index(drop=True)


@st.cache_data(ttl=3600)
def muat_kurs():
    """Kurs USD/IDR 3 bulan terakhir dari Yahoo Finance (ticker IDR=X)."""
    try:
        return yf.Ticker("IDR=X").history(period="3mo")
    except Exception:
        return pd.DataFrame()


inflasi = muat_inflasi()
kurs = muat_kurs()

# ---------- Judul ----------
st.title("Dashboard Inflasi dan Kurs Indonesia")
st.caption("Halaman Home")

if GAMBAR_WELCOME.exists():
    st.image(str(GAMBAR_WELCOME))

st.write(
    "Pantau pergerakan inflasi dan nilai tukar rupiah dalam satu tampilan. "
    "Pilih halaman lain di menu sebelah kiri."
)

st.markdown("---")

# ---------- Ringkasan indikator utama ----------
terakhir = inflasi.iloc[-1]
sebelumnya = inflasi.iloc[-2]

st.subheader(f"📌 Ringkasan Indikator Utama ({terakhir['label']})")
k1, k2, k3, k4 = st.columns(4)

k1.metric(
    "Inflasi YoY",
    persen(terakhir["yoy"]),
    f"{(terakhir['yoy'] - sebelumnya['yoy']):+.2f} poin dari bulan lalu".replace(".", ","),
    delta_color="inverse",
)
k2.metric("Inflasi MtM", persen(terakhir["mtm"]))
k3.metric("Inflasi YtD", persen(terakhir["ytd"]))

if not kurs.empty:
    kurs_terakhir = kurs["Close"].iloc[-1]
    kurs_kemarin = kurs["Close"].iloc[-2]
    k4.metric(
        "Kurs USD/IDR",
        rupiah(kurs_terakhir),
        f"{kurs_terakhir - kurs_kemarin:+,.0f} dari hari sebelumnya".replace(",", "."),
        delta_color="inverse",
    )
else:
    k4.metric("Kurs USD/IDR", "-")
    st.warning("Data kurs belum bisa diambil dari Yahoo Finance. Cek koneksi internet lalu muat ulang.")

st.markdown("---")

# ---------- Grafik ----------
g1, g2 = st.columns(2)

with g1:
    st.subheader("Inflasi tahunan (YoY)")
    grafik_inflasi = px.line(
        inflasi, x="label", y="yoy", markers=True,
        labels={"label": "Bulan", "yoy": "Inflasi YoY (%)"},
    )
    grafik_inflasi.add_hrect(
        y0=1.5, y1=3.5, fillcolor="green", opacity=0.08, line_width=0,
        annotation_text="Sasaran BI 2,5% ± 1%", annotation_position="top left",
    )
    st.plotly_chart(grafik_inflasi)

with g2:
    st.subheader("Kurs USD/IDR (3 bulan terakhir)")
    if not kurs.empty:
        grafik_kurs = px.line(
            kurs, y="Close",
            labels={"Date": "Tanggal", "Close": "Kurs penutupan (Rp)"},
        )
        st.plotly_chart(grafik_kurs)
    else:
        st.info("Grafik kurs akan muncul setelah data berhasil diambil.")

# ---------- Tabel ----------
if st.checkbox("Tampilkan tabel data inflasi"):
    tabel = inflasi[["label", "yoy", "mtm", "ytd"]].rename(
        columns={"label": "Bulan", "yoy": "YoY (%)", "mtm": "MtM (%)", "ytd": "YtD (%)"}
    )
    st.dataframe(tabel, hide_index=True)
    st.caption("Sel kosong = angka bulan tersebut belum dimasukkan ke file data.")

# ---------- Sumber ----------
st.caption(
    "Sumber: inflasi dari Badan Pusat Statistik (BPS) dan infografis Bank Indonesia; "
    "kurs dari Yahoo Finance (IDR=X). Data inflasi terakhir yang dimuat: "
    f"{terakhir['label']}."
)
