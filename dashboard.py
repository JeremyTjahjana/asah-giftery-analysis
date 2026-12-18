"""Jalankan dengan streamlit run dashboard.py."""
from base64 import b64encode
from html import escape
from textwrap import fill

import pandas as pd
import plotly.express as px
import streamlit as st

from analisis import DATA, baca, efektivitas, penjualan, pola, distribusi, hasil_produk, jam_ramai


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


BANTUAN = {
    "Hari": "Hari saat pesanan dibuat. Dua tanggal batas dikeluarkan agar semua hari mencakup 24 jam.",
    "Rata-rata pesanan": "Jumlah pesanan unik dibagi jumlah kemunculan hari tersebut selama periode analisis.",
    "Produk / kode": "Nama ringkas dan kode produk. Klik nama untuk membuka judul lengkap di katalog.",
    "Biaya iklan": "Pengeluaran aktual selama periode laporan. Gunakan angka ini untuk membandingkan biaya antarproduk.",
    "GMV langsung": "Nilai penjualan produk yang diiklankan dan dikaitkan Shopee dengan iklannya. Angka ini sudah termasuk dalam GMV iklan.",
    "ROAS": "GMV iklan dibagi biaya iklan. ROAS 5× berarti setiap Rp1 biaya dikaitkan dengan Rp5 penjualan, termasuk produk lain.",
    "Direct ROAS": "GMV langsung dibagi biaya iklan. Gunakan untuk menilai seberapa baik iklan menjual produk itu sendiri.",
    "Anggaran uji": "Klik nominal untuk alasan dan perubahan biaya. Angka adalah skenario belanja iklan produk selama 31 hari.",
    "Net estimasi": "Klik untuk melihat omzet pesanan selesai dikurangi voucher seller, HPP, admin, proses, PPh, iklan produk dan alokasi kampanye toko.",
    "Kontribusi": "Bagian produk dari seluruh GMV langsung iklan produk. Kampanye tingkat toko dikeluarkan agar tidak terbagi ke produk secara sembarang.",
    "Omzet": "Jumlah subtotal produk setelah diskon produk pada pesanan selesai.",
    "Unit": "Jumlah barang terjual pada pesanan selesai. Satu pesanan dapat berisi beberapa unit.",
    "Pesanan": "Jumlah pesanan selesai yang memuat produk ini. Satu pesanan bisa tercatat pada beberapa produk.",
    "Pangsa omzet": "Omzet produk dibagi total omzet seluruh produk dari pesanan selesai, dalam persen.",
}


def kepala(label):
    return f"""<th scope="col">{label}<details class="bantuan">
    <summary aria-label="Penjelasan {label}">?</summary>
    <div>{BANTUAN[label]}</div></details></th>"""


def rasio(nilai, median):
    if nilai < 1:
        kelas, arti = "rendah", "Di bawah 1×"
    elif nilai < median:
        kelas, arti = "sedang", "Di bawah median"
    else:
        kelas, arti = "tinggi", "Mencapai median"
    return f'<b class="{kelas}" title="{arti}">{desimal(nilai)}×</b>'


def langkah(row):
    kelas = {"Naikkan": "uji", "Tetap": "pantau", "Jeda": "evaluasi"}[row.aksi]
    if row.aksi == "Naikkan":
        aksi = (f"Alihkan {rp(row.perubahan)} ke produk ini. Direct ROAS {desimal(row.direct)}× "
                f"dengan {int(row.langsung)} konversi langsung. Bandingkan net pada periode setara.")
    elif row.aksi == "Jeda":
        aksi = (f"Alihkan {rp(row.biaya)} untuk uji 31 hari. GMV langsung {rp(row.gmv_langsung)} "
                "lebih kecil dari biaya iklannya. Periksa pesanan berjalan dan penjualan produk lain sebelum menjeda.")
    else:
        aksi = "Pertahankan biaya saat ini. Dana uji dialokasikan lebih dulu ke produk dengan Direct ROAS tinggi dan net positif."
    return f"""<details class="aksi"><summary><span class="{kelas}">{row.aksi} · {rp(row.anggaran)} ⌄</span></summary>
    <div>{aksi}</div></details>"""


def panduan():
    st.subheader("Bagaimana menentukan biaya iklan yang optimal untuk tiap produk agar laba maksimal dan penjualan meningkat?")
    dana = int(iklan.loc[iklan.perubahan > 0, "perubahan"].sum())
    st.write(f"Uji pengalihan **{rp(dana)}** dari **Bag Charm Custom Nama** ke empat produk. "
             f"Total iklan produk tetap **{rp(iklan.anggaran.sum())}**. Kampanye toko tetap **{rp(a.loc['Toko','biaya'])}**.")
    st.caption("Klik nominal untuk melihat rincian. Net memakai pesanan selesai dan biaya iklan satu periode. "
               "Bag Charm masih dalam pengiriman, sehingga penjualannya belum masuk net.")
    with st.expander("Dasar pembagian anggaran dan perhitungan net"):
        st.write("Jeda diuji jika Direct ROAS di bawah 1× dan net negatif. Dana dipindahkan ke produk dengan net positif "
                 "yang mencapai median Direct ROAS, tingkat konversi langsung, dan kontribusi GMV langsung. "
                 "Urutkan dari Direct ROAS tertinggi dengan batas kenaikan uji 10% per produk. "
                 "Laporan agregat belum menunjukkan respons harian terhadap perubahan biaya.")
        st.write("Hijau berarti mencapai median produk untuk masing-masing rasio. Kuning berarti mulai 1× hingga di bawah median. "
                 "Merah berarti di bawah 1×. ROAS mencakup produk lain, sedangkan Direct ROAS hanya produk yang diiklankan.")
        st.write("Diskon produk sudah masuk subtotal. Voucher penjual dan biaya proses Rp1.250 dibagi sekali per pesanan "
                 "sesuai subtotal item. Voucher Shopee tidak dibebankan ke seller. HPP diasumsikan 40% dari subtotal "
                 "sebelum voucher. Kampanye toko dibagi menurut porsi penjualan setelah voucher.")
        st.markdown("Estimasi memakai [admin 9% untuk suvenir non-Mall](https://risetika.temaninovasi.com/artikel/cara-menghitung-harga-jual-gantungan-kunci), "
                    "[biaya proses Shopee](https://help.shopee.co.id/portal/4/article/71187) dan "
                    "[PPh 22 sebesar 0,5% jika dipungut](https://www.pajak.go.id/id/tentang-pajak/marketplace). "
                    "Kategori, pengecualian pajak, komisi afiliasi dan program berbayar belum terkonfirmasi. "
                    "Net adalah estimasi setelah potongan yang dimodelkan, bukan dana cair terverifikasi.")
        st.write(f"Net seluruh produk **{rp(rincian.net.sum())}** setelah voucher penjual "
                 f"{rp(rincian.voucher.sum())} dan seluruh biaya iklan {rp(a.biaya.sum())}.")


def laba(row):
    kelas = "tinggi" if row.net > 0 else "rendah" if row.net < 0 else "sedang"
    tanda = "−" if row.net < 0 else ""
    return f"""<details class="aksi"><summary><b class="{kelas}">{tanda}{rp(abs(row.net))} ⌄</b></summary>
    <div>Harga awal {rp(row.awal)}<br>Diskon produk −{rp(row.diskon_penjual)}<br>
    Subtotal {rp(row.subtotal)}<br>Voucher seller −{rp(row.voucher)}<br>
    Admin −{rp(row.admin)}<br>Proses −{rp(row.proses)}<br>PPh 22 −{rp(row.pph)}<br>
    Penerimaan {rp(row.penerimaan)}<br>HPP −{rp(row.hpp)}<br>
    Kampanye toko −{rp(row.kampanye_toko)}<br>Iklan produk −{rp(row.iklan_produk)}</div></details>"""


def ringkasan_waktu():
    hari, rata, jam, jumlah, pasangan, pukul, nilai = jam_ramai(p)
    st.subheader("Jam dan hari apa toko paling ramai?")
    st.write(f"**{hari}** paling ramai dengan rata-rata **{desimal(rata)} pesanan**. "
             f"Jika semua hari digabung, **pukul {jam:02d}.00–{jam:02d}.59** memimpin dengan {jumlah} pesanan.")
    st.markdown(f"Kombinasi teramai adalah **{pasangan} pukul {pukul:02d}.00–{pukul:02d}.59**, "
                f"rata-rata **{desimal(nilai)} pesanan** per {pasangan}.")
    st.caption("19 November–17 Desember · Pesanan unik selain batal dan belum bayar, termasuk yang sedang dikirim.")


def tabel_produk(frame, ads):
    kolom = (["Biaya iklan", "GMV langsung", "ROAS", "Direct ROAS", "Net estimasi", "Anggaran uji"]
             if ads else ["Unit", "Pesanan", "Omzet", "Pangsa omzet"])
    header = "".join(kepala(s) for s in ["Produk / kode", *kolom])
    rows = []
    for kode, row in frame.iterrows():
        item = katalog.loc[kode]
        nama = f"""<div class="item">{ilustrasi(kode)}<div><small>{escape(kode)}</small>
        <details><summary>{escape(item.nama)}</summary>{escape(item.judul)}</details></div></div>"""
        if ads:
            cells = [rp(row.biaya), rp(row.gmv_langsung), rasio(row.roas, median.roas),
                     rasio(row.direct, median.direct), laba(row), langkah(row)]
        else:
            cells = [f"{int(row.unit):,}".replace(",", "."), str(int(row.pesanan)), rp(row.omzet)]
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
@st.cache_data
def hitung_net(pesanan, iklan_toko):
    return hasil_produk(pesanan, iklan_toko)

st.html('<div class="brand"><b>↗</b> Giftery Art#2 <small>Analisis Shopee</small></div>')
menu = st.segmented_control("Halaman", ["Iklan", "Penjualan produk", "Waktu pemesanan"],
                            default="Iklan", selection_mode="single", key="menu", label_visibility="collapsed") or "Iklan"
ads = menu == "Iklan"
waktu = menu == "Waktu pemesanan"
if ads:
    rincian = hitung_net(p, a)
    iklan = distribusi(a, rincian)
    median = iklan[["roas", "direct"]].median()
    biaya_total = a.biaya.sum()
    jumlah_selesai = p.loc[p.status == "Selesai", "pesanan"].nunique()
    omzet = rincian.subtotal.sum()
    net = rincian.net.sum()
    bagian = f"{desimal(100 * net / omzet)}% dari omzet" if omzet else "Seluruh produk"
    kartu = [
        ("Omzet pesanan selesai", rp(omzet), f"{jumlah_selesai} pesanan · sebelum voucher"),
        ("Total biaya iklan", rp(biaya_total), "Iklan produk dan kampanye toko"),
        ("GMV iklan", rp(a.gmv.sum()), f"GMV langsung {rp(a.gmv_langsung.sum())}"),
        ("ROAS gabungan", desimal(a.gmv.sum() / biaya_total) + "×",
         f"Direct ROAS {desimal(a.gmv_langsung.sum() / biaya_total)}×"),
        ("Total net estimasi", rp(net), bagian),
    ]
    st.html('<div class="kpi" aria-label="Ringkasan toko">' + "".join(
        f"<div><small>{label}</small><strong>{nilai}</strong>{detail}</div>"
        for label, nilai, detail in kartu) + "</div>")
    panduan()
elif waktu:
    ringkasan_waktu()
else:
    jual = penjualan(p)
    st.subheader("Produk apa yang paling banyak terjual?")
    terlaris, terbesar = jual.unit.idxmax(), jual.omzet.idxmax()
    st.write(f"**{katalog.loc[terlaris,'nama']}** memimpin volume dengan **{int(jual.unit.max()):,} unit** "
             f"dari {int(jual.loc[terlaris,'pesanan'])} pesanan. **{katalog.loc[terbesar,'nama']}** "
             f"memimpin omzet dengan **{rp(jual.omzet.max())}**.".replace(",", "."))
    st.caption("440 pesanan selesai · 2.630 unit · Omzet setelah diskon produk Rp22.109.600. "
               "Satu pesanan Blue Switch berisi 1.000 unit.")

with st.container(horizontal=True, vertical_alignment="center"):
    if not waktu:
        st.html('<div class="periode">18 Nov – 18 Des 2026</div>', width="content")
    cari = "" if waktu else st.text_input("Pencarian", placeholder="Cari produk…",
                                        icon=":material/search:", label_visibility="collapsed").strip().casefold()
    if not waktu:
        hasil = iklan if ads else jual
        daftar = [k for k in hasil.index if cari in f"{k} {katalog.loc[k,'nama']} {katalog.loc[k,'judul']}".casefold()]
        hasil = hasil.loc[daftar]
        if ads:
            opsi = ["Semua produk", "Naikkan", "Tetap", "Jeda"]
            opsi_aktif = st.session_state.get("saran") or opsi[0]
            if opsi_aktif != opsi[0]:
                hasil = hasil.loc[hasil.aksi == opsi_aktif]
        else:
            opsi = ["Unit", "Omzet"]
            hasil = hasil.sort_values((st.session_state.get("urut") or "Unit").lower(), ascending=False)
        ekspor = katalog.loc[hasil.index].join(hasil).rename_axis("kode")
        st.download_button("Unduh CSV", ekspor.to_csv().encode("utf-8-sig"),
                           "iklan.csv" if ads else "penjualan.csv", "text/csv",
                           icon=":material/download:", type="primary", disabled=hasil.empty)

if not waktu:
    st.segmented_control("Kelompok" if ads else "Urutkan berdasarkan", opsi, default=opsi[0],
                         key="saran" if ads else "urut", label_visibility="collapsed")
    if hasil.empty:
        st.info("Produk tidak ditemukan. Ubah nama, kode, atau pilihan filter.")
        st.stop()
    tabel_produk(hasil, ads)
    st.caption("Klik nama produk untuk melihat judul lengkap Shopee.")
    data = hasil.head(10).iloc[::-1].rename(index=lambda k: fill(katalog.loc[k, "nama"], 19).replace("\n", "<br>"))
    if ads:
        st.subheader("Penjualan per Rp1 biaya iklan")
        data = data.sort_values("direct").rename(columns={"direct": "Direct ROAS", "roas": "ROAS"})
        fig = px.bar(data, y=data.index, x=["ROAS", "Direct ROAS"], orientation="h",
                     barmode="group", color_discrete_sequence=["#647b91", "#008461"])
        fig.update_traces(texttemplate="%{x:.2f}×", textposition="outside", cliponaxis=False)
        fig.update_xaxes(title="Penjualan per rupiah iklan (×)", range=[0, 22])
        grafik(fig, max(260, len(data)*65+95))
        st.caption("ROAS dihitung dari GMV yang diatribusikan Shopee. GMV ini tidak ditambahkan ke omzet pesanan.")
    else:
        kolom = (st.session_state.urut or "Unit").lower()
        st.subheader("Peringkat produk")
        fig = px.bar(data, x=kolom, y=data.index, orientation="h", color_discrete_sequence=["#008461"])
        fig.update_xaxes(title="Omzet (Rp)" if kolom == "omzet" else "Unit terjual")
        grafik(fig, max(210, len(data)*55+55))
else:
    matriks, n = pola(p)
    st.subheader("Rata-rata pesanan menurut hari dan jam")
    st.write(f"Analisis mencakup {n} pesanan unik selama 19 November–17 Desember.")
    fig = px.imshow(matriks, aspect="auto", color_continuous_scale=["#edf6f2", "#59b8a6", "#004e49"],
                    labels={"color":"Pesanan", "x":"Jam pesanan dibuat"})
    fig.update_traces(hovertemplate="%{y} · pukul %{x}:00 · %{z:.2f} pesanan<extra></extra>")
    fig.update_xaxes(dtick=2)
    grafik(fig, 345)
    st.caption("Setiap sel adalah rata-rata per kemunculan hari, termasuk jam tanpa pesanan. "
               "Pesanan batal, belum bayar, dan kedua tanggal batas dikeluarkan. Pesanan dalam pengiriman ikut dihitung.")
    harian = matriks.sum(axis=1).sort_values(ascending=False)
    rows = "".join(f"<tr><td>{hari}</td><td>{desimal(total)}</td></tr>" for hari, total in harian.items())
    st.html(f"""<div class="daftar harian"><table><thead><tr>{kepala("Hari")}{kepala("Rata-rata pesanan")}
        </tr></thead><tbody>{rows}</tbody></table></div>""")
