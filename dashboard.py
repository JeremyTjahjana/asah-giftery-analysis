"""Jalankan dengan streamlit run dashboard.py."""
from base64 import b64encode
from html import escape
from textwrap import fill

import pandas as pd
import plotly.express as px
import streamlit as st

from analisis import DATA, baca, efektivitas, penjualan, pola, prioritas


def rp(x):
    return f"Rp{x:,.0f}".replace(",", ".")


def desimal(x):
    return f"{x:.2f}".replace(".", ",")


def grafik(fig, tinggi):
    fig.update_layout(height=tinggi, margin=dict(l=0, r=18, t=12, b=0),
                      legend=dict(orientation="h", y=1.03, x=0, yanchor="bottom"),
                      legend_title_text="", separators=",.")
    fig.update_yaxes(title=None)
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})


def ilustrasi(kode):
    # Ikon gantungan kunci sebagai penanda visual, bukan foto katalog.
    warna = ["#38bfa5", "#a596db", "#78b2dd", "#f1ac76", "#df92a5"][katalog.index.get_loc(kode) % 5]
    tombol = "".join(f'<rect x="{x}" y="18" width="8" height="10" rx="2" fill="white"/>'
                     for x in (13, 23, 33))
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="46" height="46" viewBox="0 0 48 48">
    <rect width="48" height="48" rx="9" fill="{warna}" opacity=".19"/>
    <g transform="rotate(-20 24 24)"><circle cx="10" cy="16" r="7" fill="none" stroke="#718486" stroke-width="2"/>
    <rect x="10" y="17" width="34" height="18" rx="5" fill="#486274"/>
    <rect x="10" y="15" width="34" height="17" rx="5" fill="{warna}"/>{tombol}</g></svg>"""
    return f'<img width="46" height="46" alt="" src="data:image/svg+xml;base64,{b64encode(svg.encode()).decode()}">'


def tabel_produk(frame, ads):
    kolom = (["Biaya iklan", "GMV langsung", "ROAS", "Direct ROAS", "Saran", "Kontribusi"]
             if ads else ["Omzet", "Unit", "Pesanan", "Pangsa omzet"])
    header = "".join(f"<th>{s}</th>" for s in ["Produk / kode", *kolom])
    rows = []
    for kode, row in frame.iterrows():
        item = katalog.loc[kode]
        nama = f"""<div class="item">{ilustrasi(kode)}<div><small>{escape(kode)}</small>
        <details><summary>{escape(item.nama)}</summary>{escape(item.judul)}</details></div></div>"""
        if ads:
            kelas = {"Prioritaskan uji": "uji", "Pantau": "pantau", "Evaluasi": "evaluasi"}[row.saran]
            cells = [rp(row.biaya), rp(row.gmv_langsung), desimal(row.roas)+"×",
                     desimal(row.direct)+"×", f'<span class="{kelas}">{row.saran}</span>']
            persen = row.kontribusi
        else:
            cells = [rp(row.omzet), f"{row.unit:,}".replace(",", "."), str(row.pesanan)]
            persen = row.pangsa
        cells.append(f'<meter min="0" max="100" value="{persen}"></meter> {desimal(persen)}%')
        rows.append("<tr>"+"".join(f"<td>{v}</td>" for v in [nama, *cells])+"</tr>")
    st.html(f"""<div class="daftar" tabindex="0"><table><thead><tr>{header}</tr></thead>
        <tbody>{''.join(rows)}</tbody></table></div>""")


st.set_page_config(page_title="Giftery Art#2 · Analisis Shopee", layout="wide")
st.html(DATA.parent / "dashboard.css")
katalog = pd.read_csv(DATA / "katalog.csv").set_index("kode")
p, i = baca()
a = efektivitas(i)
iklan, jual = prioritas(a), penjualan(p)
st.html('<div class="brand"><b>↗</b> Giftery Art#2 <small>Analisis Shopee</small></div>')
menu = st.segmented_control("Halaman", ["Iklan", "Penjualan produk", "Waktu pemesanan"],
                            default="Iklan", selection_mode="single", key="menu", label_visibility="collapsed") or "Iklan"
ads = menu == "Iklan"
waktu = menu == "Waktu pemesanan"
with st.container(horizontal=True, vertical_alignment="center"):
    st.html('<div class="periode">18 Nov – 18 Des 2026</div>', width="content")
    cari = "" if waktu else st.text_input("Pencarian", placeholder="Cari produk…",
                                        icon=":material/search:", label_visibility="collapsed").strip().casefold()
    if not waktu:
        hasil = iklan if ads else jual
        daftar = [k for k in hasil.index if cari in f"{k} {katalog.loc[k,'nama']} {katalog.loc[k,'judul']}".casefold()]
        hasil = hasil.loc[daftar]
        if ads:
            opsi = ["Semua produk", "Prioritaskan uji", "Pantau", "Evaluasi"]
            opsi_aktif = st.session_state.get("saran") or opsi[0]
            if opsi_aktif != opsi[0]:
                hasil = hasil.loc[hasil.saran == opsi_aktif]
        else:
            opsi = ["Omzet", "Unit"]
            hasil = hasil.sort_values((st.session_state.get("urut") or "Omzet").lower(), ascending=False)
        ekspor = katalog.loc[hasil.index].join(hasil).rename_axis("kode")
        st.download_button("Unduh CSV", ekspor.to_csv().encode("utf-8-sig"),
                           "iklan.csv" if ads else "penjualan.csv", "text/csv",
                           icon=":material/download:", type="primary", disabled=hasil.empty)

cards = [
    ("Omzet selesai", rp(jual.omzet.sum()), "440 pesanan selesai"),
    ("Biaya iklan", rp(a.biaya.sum()), f"{len(iklan)} produk dan iklan toko"),
    ("GMV iklan", rp(a.gmv.sum()), f"Langsung {rp(a.gmv_langsung.sum())}"),
    ("ROAS gabungan", desimal(a.gmv.sum()/a.biaya.sum())+"×",
     "Direct ROAS "+desimal(a.gmv_langsung.sum()/a.biaya.sum())+"×"),
]
st.html('<div class="kpi" aria-label="Ringkasan toko">' + "".join(
    f"<div><small>{label}</small><strong>{nilai}</strong>{detail}</div>"
    for label, nilai, detail in cards) + "</div>")

if not waktu:
    st.segmented_control("Kelompok" if ads else "Urutkan berdasarkan", opsi, default=opsi[0],
                         key="saran" if ads else "urut", label_visibility="collapsed")
    if hasil.empty:
        st.info("Produk tidak ditemukan. Ubah nama, kode, atau pilihan filter.")
        st.stop()
    tabel_produk(hasil, ads)
    st.caption("Klik nama produk untuk melihat judul lengkap Shopee. Ringkasan di atas mencakup seluruh toko.")
    data = hasil.head(10).iloc[::-1].rename(index=lambda k: fill(katalog.loc[k, "nama"], 19).replace("\n", "<br>"))
    if ads:
        st.subheader("Penjualan per Rp1 biaya iklan")
        data = data.rename(columns={"direct": "Direct ROAS", "roas": "ROAS"})
        fig = px.bar(data, y=data.index, x=["ROAS", "Direct ROAS"], orientation="h",
                     barmode="group", color_discrete_sequence=["#647b91", "#008461"])
        fig.update_traces(texttemplate="%{x:.2f}×", textposition="outside", cliponaxis=False)
        fig.update_xaxes(title="Penjualan per rupiah iklan (×)", range=[0, 22])
        grafik(fig, max(260, len(data)*65+95))
        with st.expander("Bagaimana saran iklan ditentukan?"):
            st.write("Kontribusi adalah porsi GMV langsung tiap produk dari total GMV langsung iklan produk. "
                     "Prioritaskan pengujian jika Direct ROAS, tingkat konversi langsung dan kontribusi "
                     "mencapai median. Evaluasi jika dua metrik pertama di bawah median. Pantau produk lainnya.")
            st.dataframe(ekspor[["nama", "klik", "langsung", "cvr"]].rename(columns={
                "nama":"Produk", "klik":"Klik", "langsung":"Konversi langsung", "cvr":"Tingkat konversi (%)"
            }).round(2), hide_index=True)
    else:
        kolom = (st.session_state.urut or "Omzet").lower()
        st.subheader("Peringkat produk")
        fig = px.bar(data, x=kolom, y=data.index, orientation="h", color_discrete_sequence=["#008461"])
        fig.update_xaxes(title="Omzet (Rp)" if kolom == "omzet" else "Unit terjual")
        grafik(fig, max(210, len(data)*55+55))
else:
    matriks, n = pola(p)
    st.subheader("Sabtu pukul 11.00–11.59 paling ramai")
    st.write(f"Rata-rata 5,5 pesanan pada jam tersebut. Analisis mencakup {n} pesanan unik selama 19 November–17 Desember.")
    fig = px.imshow(matriks, aspect="auto", color_continuous_scale=["#edf6f2", "#59b8a6", "#004e49"],
                    labels={"color":"Pesanan", "x":"Jam pesanan dibuat"})
    fig.update_traces(hovertemplate="%{y} · pukul %{x}:00 · %{z:.2f} pesanan<extra></extra>")
    fig.update_xaxes(dtick=2)
    grafik(fig, 345)
    st.caption("Setiap sel adalah rata-rata per kemunculan hari, termasuk jam tanpa pesanan. "
               "Pesanan batal, belum bayar, dan kedua tanggal batas dikeluarkan. Pesanan dalam pengiriman ikut dihitung.")
    st.dataframe(matriks.sum(axis=1).sort_values(ascending=False).to_frame("Rata-rata pesanan per hari"))
