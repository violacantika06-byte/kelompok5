
import streamlit as st

st.title("Profil Kelompok")
st.caption("Anggota kelompok dan tentang aplikasi")

st.header("Anggota kelompok")
ANGGOTA = [
    ("Halaman 1 · Home", "Rizki Tanza Linuwih"),
    ("Halaman 2 · Data", "Annisa Farah Mekar Utami"),
    ("Halaman 3 · Visualisasi", "Arwa Junjun"),
    ("Halaman 4 · Profil", "Viola Cantika"),
]
kolom = st.columns(len(ANGGOTA))
for k, (tugas, nama) in zip(kolom, ANGGOTA):
    with k:
        with st.container(border=True):
            st.subheader(nama)
            st.caption(tugas)

st.header("Tentang aplikasi")
st.write(
    "Dashboard ini dibuat untuk mata kuliah ELA6105 memakai Python dan Streamlit. "
    "Datanya adalah kurs rupiah terhadap beberapa mata uang dan harga emas."
)

st.caption("Data bersifat informatif, bukan saran investasi.")
