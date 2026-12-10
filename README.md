# Dashboard Kurs dan Emas

Mini app berbasis **Python** dan **Streamlit** untuk memantau kurs rupiah terhadap beberapa mata uang asing dan harga emas. Dibuat sebagai tugas kelompok mata kuliah **ELA6105** (Kelompok 5).

**Akses mini app:** [data-kurs-dan-emas.streamlit.app](https://data-kurs-dan-emas.streamlit.app/)

## Fitur

Aplikasi terdiri dari empat halaman:

| Halaman | Isi |
|---|---|
| **Home** | Ringkasan kurs dan harga emas, serta grafik cepat |
| **Data** | Tabel data harian, ringkasan perubahan, statistik, dan unduhan CSV |
| **Visualisasi** | Tren dan rata-rata bergerak, peringkat perubahan kurs, volatilitas harian, serta perbandingan kurs dengan emas |
| **Profil** | Profil anggota kelompok dan penjelasan cara data dihitung |

Mata uang yang tersedia terhadap rupiah: USD, SGD, EUR, JPY, MYR, AUD, GBP, dan CNY. Periode data bisa dipilih: 1 bulan, 3 bulan, 6 bulan, atau 1 tahun.

## Sumber data dan cara hitung

- **Kurs**: harga penutupan harian dari Yahoo Finance melalui pustaka `yfinance` (contoh ticker: `IDR=X`, `SGDIDR=X`, `EURIDR=X`).
- **Emas**: harga futures emas (`GC=F`) dalam USD per troy ounce.
- **Emas dalam rupiah per gram** = harga emas (USD/oz) × kurs USD/IDR ÷ 31,1035.
- **Korelasi** kurs dan emas dihitung dari return harian, memakai emas dalam USD agar tidak bias oleh kurs di dalam harga emas rupiah.
- Data disimpan sementara (cache) selama 1 jam.

> Data bersifat informatif, bukan saran investasi.

## Cara menjalankan

```bash
# 1. Clone repositori
git clone https://github.com/violacantika06-byte/kelompok5.git
cd kelompok5

# 2. Aktifkan environment (Anaconda)
conda activate ela6105

# 3. Pasang pustaka yang dibutuhkan (jika belum ada)
pip install streamlit yfinance pandas plotly

# 4. Jalankan aplikasi
streamlit run app.py
```

Aplikasi terbuka otomatis di browser, biasanya di `http://localhost:8501`. Tekan `Ctrl + C` di terminal untuk menghentikannya.

## Struktur berkas

```
kelompok5/
├── app.py      # navigasi dan pengaturan halaman (st.navigation)
├── page1.py    # Home
├── page2.py    # Data
├── page3.py    # Visualisasi
└── page4.py    # Profil
```

## Anggota kelompok

| No | Nama | NIM | Halaman | LinkedIn |
|---|---|---|---|---|
| 1 | Rizki Tanza Linuwih | 021002401020 | Home | [tannzalinuwih](https://www.linkedin.com/in/tannzalinuwih) |
| 2 | Annisa Farah Mekar Utami | 021002405026 | Data | [annisa-farah](https://www.linkedin.com/in/annisa-farah-7363b6325) |
| 3 | Arwa Junjun Maulani | 021002405016 | Visualisasi / Profil | [ArwaJunjunMaulani](https://www.linkedin.com/in/ArwaJunjunMaulani) |
| 4 | Viola Cantika | 021002405017 | Visualisasi / Profil | [viola-cantika](https://www.linkedin.com/in/viola-cantika-b02532375) |

Program Studi Ekonomi Pembangunan, Universitas Trisakti.
