"""Jalankan dari direktori proyek dengan streamlit run dashboard.py."""
import plotly.express as px
import streamlit as st

from analisis import baca, efektivitas, penjualan, pola, prioritas


def rp(x):
    return f"Rp{x:,.0f}".replace(",", ".")


def grafik(fig, tinggi):
    fig.update_layout(height=tinggi, margin=dict(l=0, r=18, t=12, b=0),
                      legend=dict(orientation="h", y=1.03, x=0, yanchor="bottom"),
                      legend_title_text="", hovermode="closest", separators=",.")
    fig.update_yaxes(title=None)
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})


st.set_page_config(page_title="Giftery Art#2 · Analisis Shopee", layout="wide")
p, i = baca()
a = efektivitas(i)
iklan = prioritas(a)
jual = penjualan(p)
hijau, ungu = "#08796c", "#6650a3"

st.caption("GIFTERY ART#2   /   SHOPEE     ·     18 NOV – 18 DES 2026")
st.title("Penjualan dan efektivitas iklan")
kiri, tengah, kanan = st.columns(3)
kiri.metric("Omzet pesanan selesai", rp(jual.omzet.sum()))
tengah.metric("Biaya semua iklan", rp(a.biaya.sum()))
kanan.metric("Direct ROAS gabungan", f"{a.gmv_langsung.sum()/a.biaya.sum():.2f}×".replace(".", ","))
st.caption("Omzet dan GMV iklan dapat memuat transaksi yang sama. Keduanya tidak dijumlahkan.")
ads, sales, waktu = st.tabs(["Iklan", "Penjualan produk", "Waktu pemesanan"])

with ads:
    st.subheader("Nilai penjualan per Rp1 biaya iklan")
    st.write("K66X unggul pada ROAS total. Untuk penjualan langsung, K67X dan K66X hampir setara.")
    pilihan = st.selectbox("Kelompok rekomendasi", ["Semua produk", "Prioritaskan uji", "Pantau", "Evaluasi"])
    tampil = iklan if pilihan == "Semua produk" else iklan[iklan.saran == pilihan]
    data = tampil.iloc[::-1].rename(columns={"direct": "Direct ROAS", "roas": "ROAS"})
    fig = px.bar(data, y=data.index, x=["ROAS", "Direct ROAS"], orientation="h",
                 barmode="group", color_discrete_sequence=[ungu, hijau])
    fig.update_traces(texttemplate="%{x:.2f}×", textposition="outside", cliponaxis=False,
                      hovertemplate="%{y} · %{x:.2f}×<extra></extra>")
    fig.update_xaxes(title="Penjualan per rupiah iklan (×)", range=[0, 21])
    grafik(fig, max(240, len(tampil)*55+95))
    st.caption(f"Urutan mengikuti Direct ROAS. Biaya iklan toko {rp(a.loc['Toko','biaya'])} hanya masuk ringkasan.")
    st.subheader("Prioritas pengujian")
    st.write("Prioritaskan produk yang mencapai median Direct ROAS, konversi langsung dan kontribusi Direct GMV. "
             "Evaluasi produk jika dua metrik pertama di bawah median. Pantau sisanya.")
    tabel = tampil[["saran", "biaya", "langsung", "direct", "cvr", "kontribusi"]].copy()
    tabel.columns = ["Saran", "Biaya", "Konversi langsung", "Direct ROAS", "Konversi (%)", "Kontribusi (%)"]
    tabel["Biaya"] = tabel["Biaya"].map(rp)
    st.dataframe(tabel.round(2), width="stretch")
    st.download_button("Unduh hasil iklan (CSV)", tampil.to_csv().encode(), "prioritas.csv", "text/csv")
    st.caption("Tidak tersedia HPP dan dana cair. Rekomendasi ini belum mengukur laba atau anggaran optimal.")

with sales:
    st.subheader("Kontribusi produk dari 440 pesanan selesai")
    st.write("K67X memimpin omzet. Blue Switch memimpin volume, termasuk satu pesanan 1.000 unit.")
    pilihan = st.radio("Urutkan berdasarkan", ["Omzet", "Unit"], horizontal=True)
    kolom = pilihan.lower()
    urut = jual.sort_values(kolom, ascending=False)
    data = urut.head(10).iloc[::-1]
    fig = px.bar(data, x=kolom, y=data.index, orientation="h", color_discrete_sequence=[hijau])
    fig.update_xaxes(title="Subtotal setelah diskon produk (Rp)" if kolom == "omzet" else "Unit terjual")
    fig.update_traces(hovertemplate="%{y} · %{x:,.0f}<extra></extra>")
    grafik(fig, 400)
    st.caption("Grafik menampilkan 10 produk teratas. Pangsa dihitung dari seluruh omzet selesai.")
    st.dataframe(urut.assign(omzet=urut.omzet.map(rp)).round(2).rename(columns={"pangsa":"pangsa omzet (%)"}),
                 width="stretch")
    st.download_button("Unduh penjualan (CSV)", urut.to_csv().encode(), "penjualan.csv", "text/csv")

with waktu:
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
