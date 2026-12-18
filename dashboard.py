"""Jalankan dengan streamlit run dashboard.py."""
from base64 import b64encode
from html import escape
from textwrap import fill

import pandas as pd
import plotly.express as px
import streamlit as st

from analisis import DATA, baca, efektivitas, penjualan, pola, prioritas, simulasi, jam_ramai, puncak_produk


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
    "Anggaran uji": "Klik nominal untuk alasan dan ambang penjualan. Angka adalah skenario belanja iklan produk selama 31 hari.",
    "Laba simulasi": "Klik angka untuk melihat pendapatan setelah pajak dan platform, lalu biaya produksi, biaya lain, biaya tetap dan iklan.",
    "Jam ramai": "Kombinasi hari dan jam dengan pesanan unik terbanyak untuk produk ini selama 29 hari penuh. Klik jika ada beberapa waktu seri.",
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
        tambahan = row.anggaran - row.biaya
        minimum = int(tambahan / row.margin) + 1
        aksi = (f"Tambah {rp(tambahan)} untuk 31 hari. Agar laba bertambah, tambahan penjualan langsung "
                f"minimal {rp(minimum)}. Dengan ROAS tambahan {desimal(row.tambahan_roas)}×, "
                f"laba diperkirakan naik {rp(row.delta_net)}. Kembali ke anggaran awal jika target tambahan tidak tercapai.")
    elif row.aksi == "Jeda":
        aksi = (f"Turunkan biaya dari {rp(row.biaya)} ke Rp0 untuk iklan produk ini. "
                "Penjualan langsung setelah biaya variabel belum menutup biaya iklan. "
                "Skenario jeda menghapus penjualan teratribusi langsung dan mempertahankan biaya tetap. "
                "Periksa juga kontribusi penjualan produk lain sebelum menjeda.")
    elif row.net <= 0:
        aksi = ("Biaya variabel dan iklan tertutup, tetapi biaya tetap menyerap sisanya. "
                "Periksa alokasi biaya tetap sebelum menambah anggaran.")
    elif row.tambahan_roas * row.margin <= 1:
        aksi = "Dalam skenario ini tambahan penjualan belum menutup tambahan biaya iklan."
    else:
        aksi = ("Pertahankan biaya selama 31 hari. Di bawah median untuk " + ", ".join(
            label for key, label in (("direct", "Direct ROAS"), ("cvr", "konversi langsung"),
                                     ("kontribusi", "kontribusi")) if row[key] < median[key]) + ".")
    return f"""<details class="aksi"><summary><span class="{kelas}">{row.aksi} · {rp(row.anggaran)} ⌄</span></summary>
    <div>{aksi}<br>Estimasi laba setelah perubahan <b>{rp(row.net_uji)}</b>.</div></details>"""


def panduan():
    st.subheader("Berapa laba dari penjualan langsung dan berapa anggaran ujinya?")
    st.write("**Simulasi 31 hari** · Penjualan langsung dan biaya iklan berasal dari Shopee. "
             "Potongan dan biaya produk memakai asumsi yang bisa diubah. Laba ini hanya untuk penjualan langsung dari iklan produk.")
    awal = pd.DataFrame({"platform": 10., "pajak": 1., "hpp": 40., "lain": 4., "tetap": 0}, index=iklan.index)
    with st.expander("Ubah biaya, pajak, dan skenario anggaran"):
        st.write("Masukkan biaya sebagai persentase efektif dari GMV langsung. Pajak 1% hanyalah contoh simulasi. "
                 "Gunakan potongan yang belum masuk ke GMV. Biaya lain mencakup kemasan dan komisi. "
                 "Masukkan alokasi biaya tetap per produk untuk 31 hari dalam rupiah.")
        awal.insert(0, "nama", katalog.nama)
        kolom = {k: st.column_config.NumberColumn(v, min_value=0., max_value=100., required=True, step=0.1)
                 for k, v in zip(["platform", "pajak", "hpp", "lain"], ["Platform %", "Pajak %", "HPP %", "Lain %"])}
        kolom["nama"] = st.column_config.TextColumn("Produk", width="large")
        kolom["tetap"] = st.column_config.NumberColumn("Tetap (Rp)", min_value=0, required=True, step=1000)
        if "biaya_input" not in st.session_state:
            st.session_state.biaya_input = awal
        with st.form("biaya"):
            edit = st.data_editor(st.session_state.biaya_input, disabled=["nama"], hide_index=True,
                                  column_config=kolom, width="stretch", height=390)
            naik = st.slider("Besaran kenaikan untuk diuji (%)", 1, 50, st.session_state.get("naik", 10))
            turun = st.slider("Penurunan ROAS pada tambahan biaya (%)", 0, 100, st.session_state.get("turun", 25),
                              help="0% berarti hasil linear. 25% berarti setiap tambahan Rp1 menghasilkan 75% dari Direct ROAS historis.")
            if st.form_submit_button("Hitung ulang"):
                st.session_state.update(biaya_input=edit, naik=naik, turun=turun)
    biaya = st.session_state.biaya_input.drop(columns="nama")
    naik, turun = st.session_state.get("naik", 10), st.session_state.get("turun", 25)
    try:
        hasil = simulasi(iklan, biaya, naik, turun)
    except ValueError as error:
        st.error(str(error))
        st.stop()
    if len(biaya.drop_duplicates()) == 1:
        v = biaya.iloc[0]
        asumsi = (f"Platform {v.platform:g}% · Pajak {v.pajak:g}% · HPP {v.hpp:g}% · Lain {v.lain:g}% · "
                  f"Tetap {rp(v.tetap)} per produk")
    else:
        asumsi = "Biaya berbeda per produk. Klik nilai laba untuk melihat rinciannya."
    st.caption(f"{asumsi} · Uji +{naik}% dengan ROAS tambahan turun {turun}%.")
    with st.expander("Cara membaca laba dan anggaran uji"):
        st.write("Penerimaan adalah GMV langsung setelah potongan platform dan pajak. "
                 "Laba simulasi juga mengurangi HPP, biaya lain, biaya tetap dan biaya iklan. "
                 "Klik nilai laba atau saran anggaran untuk rincian per produk.")
        st.write(f"Uji kenaikan jika Direct ROAS, konversi langsung, dan kontribusi mencapai median, "
                 f"laba positif dan tambahan biaya diperkirakan memberi laba. Jeda bila biaya iklan "
                 f"melebihi penjualan langsung setelah biaya variabel. Lainnya tetap. "
                 f"Anggaran mengacu pada pengeluaran 31 hari, bukan batas harian di Shopee. "
                 f"Data agregat tidak mengukur respons aktual terhadap perubahan anggaran.")
        st.markdown(f"ROAS mencakup penjualan produk lain. Direct ROAS khusus produk yang diiklankan. "
                    f"Hijau mulai median (ROAS {desimal(median.roas)}×, Direct ROAS {desimal(median.direct)}×), "
                    "kuning antara 1× dan median, merah di bawah 1×.")
    return hasil.drop(columns="saran")


def laba(row):
    kelas = "tinggi" if row.net > 0 else "rendah" if row.net < 0 else "sedang"
    status = "Untung" if row.net > 0 else "Rugi" if row.net < 0 else "Impas"
    return f"""<details class="aksi"><summary><b class="{kelas}">{status} · {rp(abs(row.net))} ⌄</b></summary>
    <div>GMV langsung {rp(row.gmv_langsung)}<br>Platform {row.platform:g}% · Pajak {row.pajak:g}%<br>
    Penerimaan {rp(row.penerimaan)}<br>HPP {row.hpp:g}% · Lain {row.lain:g}%<br>
    Biaya tetap {rp(row.tetap)}<br>Iklan {rp(row.biaya)}</div></details>"""


def ringkasan_waktu():
    hari, rata, jam, jumlah, pasangan, pukul, nilai = jam_ramai(p)
    st.subheader("Jam dan hari apa toko paling ramai?")
    st.write(f"**{hari}** paling ramai dengan rata-rata **{desimal(rata)} pesanan**. "
             f"Jika semua hari digabung, **pukul {jam:02d}.00–{jam:02d}.59** memimpin dengan {jumlah} pesanan.")
    st.markdown(f"Kombinasi teramai adalah **{pasangan} pukul {pukul:02d}.00–{pukul:02d}.59**, "
                f"rata-rata **{desimal(nilai)} pesanan** per {pasangan}.")
    st.caption("19 November–17 Desember · Pesanan unik selain batal dan belum bayar, termasuk yang sedang dikirim.")


def tabel_produk(frame, ads):
    kolom = (["Biaya iklan", "GMV langsung", "ROAS", "Direct ROAS", "Laba simulasi", "Anggaran uji"]
             if ads else ["Omzet", "Unit", "Pesanan", "Pangsa omzet", "Jam ramai"])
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
            cells = [rp(row.omzet), f"{row.unit:,}".replace(",", "."), str(row.pesanan)]
            persen = row.pangsa
            cells.append(f'<meter min="0" max="100" value="{persen}"></meter> {desimal(persen)}%')
            daftar = row.jam_ramai.split(", ")
            cells.append(daftar[0] if len(daftar) == 1 else
                         f"<details><summary>{len(daftar)} waktu seri</summary>{'<br>'.join(daftar)}</details>")
        rows.append("<tr>"+"".join(f"<td>{v}</td>" for v in [nama, *cells])+"</tr>")
    st.html(f"""<div class="daftar" tabindex="0"><table><thead><tr>{header}</tr></thead>
        <tbody>{''.join(rows)}</tbody></table></div>""")


st.set_page_config(page_title="Giftery Art#2 · Analisis Shopee", layout="wide")
st.html(DATA.parent / "dashboard.css")
katalog = pd.read_csv(DATA / "katalog.csv").set_index("kode")
p, i = baca()
a = efektivitas(i)
iklan, jual = prioritas(a), penjualan(p)
median = iklan[["roas", "direct", "cvr", "kontribusi"]].median()
st.html('<div class="brand"><b>↗</b> Giftery Art#2 <small>Analisis Shopee</small></div>')
menu = st.segmented_control("Halaman", ["Iklan", "Penjualan produk", "Waktu pemesanan"],
                            default="Iklan", selection_mode="single", key="menu", label_visibility="collapsed") or "Iklan"
ads = menu == "Iklan"
waktu = menu == "Waktu pemesanan"
if ads:
    iklan = panduan()
else:
    ringkasan_waktu()
    if not waktu:
        puncak = puncak_produk(p)
        def waktu_produk(grup):
            if grup.frekuensi.iloc[0] == 1:
                return "Belum ada pola berulang"
            return ", ".join(f"{r.hari} {r.jam:02d}.00" for r in grup.itertuples())
        jual["jam_ramai"] = pd.Series({k: waktu_produk(g) for k, g in puncak.groupby("produk")})
        jual["jam_ramai"] = jual.jam_ramai.fillna("Di luar periode")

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
            opsi = ["Omzet", "Unit"]
            hasil = hasil.sort_values((st.session_state.get("urut") or "Omzet").lower(), ascending=False)
        ekspor = katalog.loc[hasil.index].join(hasil).rename_axis("kode")
        st.download_button("Unduh CSV", ekspor.to_csv().encode("utf-8-sig"),
                           "iklan.csv" if ads else "penjualan.csv", "text/csv",
                           icon=":material/download:", type="primary", disabled=hasil.empty)

if not ads and not waktu:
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
    st.caption("Klik nama produk untuk melihat judul lengkap Shopee.")
    data = hasil.head(10).iloc[::-1].rename(index=lambda k: fill(katalog.loc[k, "nama"], 19).replace("\n", "<br>"))
    if ads:
        st.subheader("Penjualan per Rp1 biaya iklan")
        data = data.rename(columns={"direct": "Direct ROAS", "roas": "ROAS"})
        fig = px.bar(data, y=data.index, x=["ROAS", "Direct ROAS"], orientation="h",
                     barmode="group", color_discrete_sequence=["#647b91", "#008461"])
        fig.update_traces(texttemplate="%{x:.2f}×", textposition="outside", cliponaxis=False)
        fig.update_xaxes(title="Penjualan per rupiah iklan (×)", range=[0, 22])
        grafik(fig, max(260, len(data)*65+95))
        st.caption(f"Biaya kampanye tingkat toko {rp(a.loc['Toko','biaya'])} dihitung terpisah dari iklan produk.")
    else:
        kolom = (st.session_state.urut or "Omzet").lower()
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
