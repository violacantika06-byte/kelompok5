from pathlib import Path

import streamlit as st
from PIL import Image, ImageOps, UnidentifiedImageError

# Folder "foto" harus ada di sebelah file ini (page4.py)
FOLDER_FOTO = Path(__file__).parent / "foto"
EKSTENSI_FOTO = {".jpg", ".jpeg", ".png", ".webp"}


def cari_foto(nama_file):
    """Cari file foto tanpa peduli huruf besar-kecil dan ekstensi.
    Contoh: 'TANZA.jpeg' akan cocok dengan Tanza.JPG atau tanza.png.
    Windows tidak membedakan huruf besar-kecil, tapi server Streamlit Cloud
    (Linux) membedakan, jadi pencarian dibuat longgar."""
    if not FOLDER_FOTO.is_dir():
        return None
    nama_dicari = Path(nama_file).stem.lower()
    for berkas in sorted(FOLDER_FOTO.iterdir()):
        if (
            berkas.is_file()
            and berkas.stem.lower() == nama_dicari
            and berkas.suffix.lower() in EKSTENSI_FOTO
        ):
            return berkas
    return None


def muat_foto(berkas, ukuran=(400, 400)):
    """Buka foto, luruskan arah, lalu potong dari tengah jadi kotak
    supaya semua foto sama besar dan sejajar."""
    gambar = ImageOps.exif_transpose(Image.open(berkas)).convert("RGB")
    return ImageOps.fit(gambar, ukuran)


st.title("Profil Kelompok")
st.caption("Anggota kelompok dan tentang aplikasi")

st.header("Anggota kelompok")

# (tugas, nama, nama file foto di folder "foto"; ekstensi dan huruf besar-kecil bebas)
ANGGOTA = [
    ("Halaman 1 · Home", "Rizki Tanza Linuwih", "TANZA.jpeg"),
    ("Halaman 2 · Data", "Annisa Farah Mekar Utami", "FARAH.jpeg"),
    ("Halaman 3 · Visualisasi", "Arwa Junjun", "ARWA.jpg"),
    ("Halaman 4 · Profil", "Viola Cantika", "VIOLA.jpg"),
]

if not FOLDER_FOTO.is_dir():
    st.error(
        "Folder 'foto' tidak ditemukan di repo. "
        "Pastikan folder foto sudah di-commit dan di-push ke GitHub."
    )

kolom = st.columns(len(ANGGOTA))
for k, (tugas, nama, file_foto) in zip(kolom, ANGGOTA):
    with k:
        with st.container(border=True):
            berkas = cari_foto(file_foto)
            if berkas is None:
                st.warning(f"Foto belum ada: foto/{file_foto}")
            else:
                try:
                    st.image(muat_foto(berkas), use_container_width=True)
                except (UnidentifiedImageError, OSError):
                    st.warning(f"Foto tidak bisa dibuka: {berkas.name}")
            st.subheader(nama)
            st.caption(tugas)

st.header("Tentang aplikasi")
st.write(
    "Dashboard ini dibuat untuk mata kuliah ELA6105 memakai Python dan Streamlit. "
    "Datanya adalah kurs rupiah terhadap beberapa mata uang dan harga emas."
)

st.caption("Data bersifat informatif, bukan saran investasi.")
