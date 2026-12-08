#! /usr/bin/env python3
# vim:fenc=utf-8
#
# Copyleft © 2026 Anung <anung@trisakti.ac.id>
# 2026-11-19 13:29
# Distributed under terms of the MIT license.


import streamlit as st

st.set_page_config (
    page_title="Kelompok 5",
    page_icon="X",
    layout="wide"
)

st.title("Proyek Kelompok 5")
st.caption("Aplikasi streamlit kelompok 5 untuk mata kuliah ELA6105")

pages = [
    st.Page("page1.py", title="Home", icon="🏠"),
    st.Page("page2.py", title="Data", icon="📊"),
    st.Page("page3.py", title="Visualisasi", icon="📈"),
    st.Page("page4.py", title="Profil", icon="👤"),
]

pg = st.navigation (
    pages,
    position = 'sidebar',
    expanded = True
)

pg.run()