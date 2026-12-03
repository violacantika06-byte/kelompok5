#! /usr/bin/env python3
# vim:fenc=utf-8
#
# Copyleft © 2026 Anung <anung@trisakti.ac.id>
# 2026-11-19 13:35
# Distributed under terms of the MIT license.

"""
Halaman 2 (Data) - proyek "Dashboard Kurs dan Emas".

Alur besar aplikasi (lihat app.py):
  Home (page1)        : ringkasan kurs + emas, grafik cepat
  Data (page2, INI)   : data mentah, ringkasan perubahan, statistik
  Visualisasi (page3) : grafik lebih lengkap
  Profil (page4)      : profil kelompok / perbandingan kurs vs emas

Halaman ini memakai sumber data, daftar mata uang, periode, dan rumus emas
yang SAMA dengan halaman 1, supaya angkanya konsisten antar halaman.
File ini ditulis dengan komentar penjelasan supaya mudah dipelajari.
"""
import pandas as pd
import streamlit as st
import yfinance as yf

# ----------------------------------------------------------------------
# 1. KONSTANTA: nilai tetap yang dipakai di beberapa tempat
# ----------------------------------------------------------------------
GRAM_PER_OUNCE = 31.1035  # 1 troy ounce = 31,1035 gram

# Kamus (dictionary): kode mata uang -> (ticker Yahoo Finance, nama)
# Ticker adalah "kode" yang dikenali Yahoo Finance untuk tiap data.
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

# Pilihan periode di layar -> kode periode yang dimengerti yfinance
PERIODE = {"1 bulan": "1mo", "3 bulan": "3mo", "6 bulan": "6mo", "1 tahun": "1y"}


# ----------------------------------------------------------------------
# 2. FUNGSI PEMBANTU
# ----------------------------------------------------------------------
@st.cache_data(ttl=3600)  # simpan hasil 1 jam supaya tidak download berulang-ulang
def muat_harga(ticker, periode):
    """Ambil harga penutupan harian dari Yahoo Finance.

    Hasilnya pd.Series (kolom tunggal) dengan tanggal sebagai indeks.
    Kalau gagal (misalnya internet mati), kembalikan Series kosong.
    """
    try:
        data = yf.Ticker(ticker).history(period=periode)["Close"]
    except Exception:
        return pd.Series(dtype=float)
    # Tanggal dari Yahoo membawa zona waktu. Kita ambil tanggalnya saja
    # supaya data dari sumber berbeda bisa disejajarkan.
    data.index = pd.to_datetime(data.index.date)
    return data[~data.index.duplicated(keep="last")]


# ----------------------------------------------------------------------
# 3. TAMPILAN: judul dan pilihan pengguna
# ----------------------------------------------------------------------
st.title("Data Kurs dan Emas")
st.caption("Halaman Data")

st.write(
    "Halaman ini menampilkan data mentah kurs dan emas, ringkasan perubahannya, "
    "dan statistik sederhana. Datanya bisa diunduh sebagai CSV."
)

c1, c2 = st.columns([2, 1])  # dua kolom: kiri 2 bagian, kanan 1 bagian
with c1:
    pilihan_kurs = st.multiselect(
        "Pilih mata uang (terhadap rupiah):",
        list(KURS),
        default=["USD", "SGD"],
        key="pilihan_kurs",  # key sama di halaman lain = pilihan ikut terbawa
        format_func=lambda k: f"{k} · {KURS[k][1]}",  # teks yang tampil di pilihan
    )
with c2:
    nama_periode = st.selectbox("Periode:", list(PERIODE), index=1, key="periode")

periode = PERIODE[nama_periode]

# ----------------------------------------------------------------------
# 4. MENGUMPULKAN DATA
# ----------------------------------------------------------------------
bagian = {}   # kamus: nama kolom -> data (Series)
gagal = []    # mata uang yang datanya tidak berhasil diambil

for kode in pilihan_kurs:
    seri = muat_harga(KURS[kode][0], periode)
    if seri.empty:
        gagal.append(kode)
    else:
        bagian[f"{kode}/IDR"] = seri

# Emas dunia (USD per troy ounce), lalu diubah ke Rp per gram:
#   emas Rp/gram = emas USD/oz x kurs USD/IDR / 31,1035
usd = muat_harga(KURS["USD"][0], periode)
emas_usd = muat_harga("GC=F", periode)  # GC=F = kontrak berjangka emas
if not emas_usd.empty:
    bagian["Emas (USD/oz)"] = emas_usd
    if not usd.empty:
        # reindex + ffill: kalau tanggal emas tidak ada kursnya, pakai kurs hari sebelumnya
        kurs_usd_sejajar = usd.reindex(emas_usd.index, method="ffill")
        bagian["Emas (Rp/gram)"] = (emas_usd * kurs_usd_sejajar / GRAM_PER_OUNCE).dropna()

if gagal:
    st.warning("Data belum bisa diambil untuk: " + ", ".join(gagal) + ". Cek internet lalu muat ulang.")

if not bagian:
    st.error("Belum ada data yang bisa ditampilkan. Pilih mata uang atau cek koneksi internet.")
    st.stop()  # hentikan halaman di sini, kode di bawahnya tidak dijalankan

# Gabungkan semua Series menjadi satu tabel (DataFrame), urut dari tanggal terlama.
tabel = pd.concat(bagian, axis=1).sort_index()

# Pasar kurs dan emas tidak selalu libur di hari yang sama, jadi ada sel kosong.
# Centang di bawah mengisinya dengan nilai hari sebelumnya (ffill).
if st.checkbox("Isi hari tanpa data dengan nilai hari sebelumnya", value=True):
    tabel = tabel.ffill()

# ----------------------------------------------------------------------
# 5. TIGA TAB: tabel, perubahan, statistik
# ----------------------------------------------------------------------
tab_data, tab_perubahan, tab_statistik = st.tabs(
    ["Tabel data", "Ringkasan perubahan", "Statistik"]
)

with tab_data:
    # Untuk tampilan: tanggal terbaru di atas, format dd-mm-yyyy.
    tampil = tabel.sort_index(ascending=False).copy()
    tampil.index = tampil.index.strftime("%d-%m-%Y")
    tampil.index.name = "Tanggal"
    st.dataframe(tampil.round(2))

    # Tombol unduh: ubah tabel menjadi teks CSV, lalu kirim ke browser.
    csv = tampil.round(2).to_csv().encode("utf-8")
    st.download_button("Unduh CSV", csv, file_name="kurs_emas.csv", mime="text/csv")

with tab_perubahan:
    # Nilai pertama dan terakhir yang ada di tiap kolom (abaikan sel kosong).
    awal = tabel.apply(lambda kolom: kolom.dropna().iloc[0])
    akhir = tabel.apply(lambda kolom: kolom.dropna().iloc[-1])
    perubahan = pd.DataFrame({
        "Awal periode": awal,
        "Akhir periode": akhir,
        "Perubahan (%)": (akhir / awal - 1) * 100,  # rumus persentase perubahan
    }).round(2)
    st.write(f"Perubahan nilai selama periode **{nama_periode}**:")
    st.dataframe(perubahan)
    st.caption("Perubahan positif berarti naik. Untuk kurs, naik berarti rupiah melemah.")

with tab_statistik:
    # describe() menghitung ringkasan statistik per kolom secara otomatis.
    stat = tabel.describe().T[["count", "mean", "std", "min", "max"]]
    stat.columns = ["Jumlah hari", "Rata-rata", "Std. deviasi", "Terendah", "Tertinggi"]
    st.dataframe(stat.round(2))
    st.caption("Std. deviasi menunjukkan seberapa besar harga berfluktuasi di sekitar rata-ratanya.")

# ----------------------------------------------------------------------
# 6. SUMBER DATA
# ----------------------------------------------------------------------
st.caption(
    "Sumber: Yahoo Finance lewat yfinance (kurs: ticker XXXIDR=X; emas: kontrak berjangka GC=F). "
    "Emas Rp per gram dihitung dari emas USD per troy ounce x kurs USD/IDR / 31,1035. "
    "Data di-cache selama 1 jam. Data bersifat informatif, bukan saran investasi."
)
