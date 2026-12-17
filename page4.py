from pathlib import Path

import streamlit as st
from PIL import Image, ImageOps


FOLDER_FOTO = Path(__file__).parent / "foto"


def muat_foto(nama_file, ukuran=(400, 400)):
    """Buka foto, luruskan arah, lalu potong dari tengah jadi kotak
    supaya semua foto sama besar dan sejajar."""
    gambar = ImageOps.exif_transpose(Image.open(FOLDER_FOTO / nama_file))
    return ImageOps.fit(gambar, ukuran)


st.title("Profil Kelompok")
st.caption("Anggota kelompok dan tentang aplikasi")

st.header("Anggota kelompok")


ANGGOTA = [
    ("Halaman 1 · Home", "Rizki Tanza Linuwih", "TANZA.jpeg"),
    ("Halaman 2 · Data", "Annisa Farah Mekar Utami", "FARAH.jpeg"),
    ("Halaman 3 · Visualisasi", "Arwa Junjun", "ARWA.jpg"),
    ("Halaman 4 · Profil", "Viola Cantika", "VIOLA.jpg"),
]

kolom = st.columns(len(ANGGOTA))
for k, (tugas, nama, file_foto) in zip(kolom, ANGGOTA):
    with k:
        with st.container(border=True):
            try:
                st.image(muat_foto(file_foto), use_container_width=True)
            except FileNotFoundError:
                st.warning(f"Foto belum ada: foto/{file_foto}")
            st.subheader(nama)
            st.caption(tugas)

st.header("Tentang aplikasi")
st.write(
    "Dashboard ini dibuat untuk mata kuliah ELA6105 memakai Python dan Streamlit. "
    "Datanya adalah kurs rupiah terhadap beberapa mata uang dan harga emas."
)

st.caption("Data bersifat informatif, bukan saran investasi.")
