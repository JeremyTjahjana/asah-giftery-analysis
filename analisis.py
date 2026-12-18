"""Perhitungan bersama dashboard dan notebook Giftery Art#2."""
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parent / "dataset"
HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]


def baca():
    pesanan = pd.read_csv(DATA / "pesanan.csv", thousands=".", parse_dates=["tanggal"])
    iklan = pd.read_csv(DATA / "iklan.csv")
    return pesanan, iklan


def penjualan(pesanan):
    selesai = pesanan.loc[pesanan.status == "Selesai"]
    hasil = selesai.groupby("produk").agg(
        omzet=("subtotal", "sum"), unit=("jumlah", "sum"), pesanan=("pesanan", "nunique")
    )
    hasil["pangsa"] = 100 * hasil.omzet / hasil.omzet.sum()
    return hasil.sort_values("omzet", ascending=False)


def efektivitas(iklan):
    kolom = ["tayangan", "klik", "konversi", "langsung", "gmv", "gmv_langsung", "biaya"]
    hasil = iklan.groupby("produk")[kolom].sum()
    biaya = hasil.biaya.where(hasil.biaya > 0)
    hasil["roas"] = hasil.gmv / biaya
    hasil["direct"] = hasil.gmv_langsung / biaya
    hasil["cvr"] = 100 * hasil.langsung / hasil.klik.where(hasil.klik > 0)
    return hasil.sort_values("direct", ascending=False)


def prioritas(hasil):
    produk = hasil.drop(index="Toko", errors="ignore").copy()
    produk["kontribusi"] = 100 * produk.gmv_langsung / produk.gmv_langsung.sum()
    acuan = produk[["direct", "cvr", "kontribusi"]].median()
    kuat = produk[acuan.index].ge(acuan).all(axis=1)
    lemah = (produk.direct < acuan.direct) & (produk.cvr < acuan.cvr)
    produk["saran"] = "Pertahankan"
    produk.loc[kuat, "saran"] = "Uji naikkan anggaran"
    produk.loc[lemah, "saran"] = "Tinjau iklan"
    return produk


def transaksi_penuh(pesanan):
    valid = pesanan.loc[~pesanan.status.isin(["Batal", "Belum Bayar"])]
    unik = valid.drop_duplicates("pesanan")
    awal, akhir = pesanan.tanggal.min(), pesanan.tanggal.max()
    penuh = unik.loc[(unik.tanggal > awal) & (unik.tanggal < akhir)]
    tanggal = pd.date_range(awal + pd.Timedelta(days=1), akhir - pd.Timedelta(days=1))
    return penuh, tanggal


def pola(pesanan):
    penuh, tanggal = transaksi_penuh(pesanan)
    hitung = pd.crosstab(penuh.tanggal, penuh.jam).reindex(
        index=tanggal, columns=range(24), fill_value=0
    )
    rata = hitung.groupby(hitung.index.dayofweek).mean()
    rata.index = HARI
    return rata, len(penuh)


def jam_ramai(pesanan):
    penuh, _ = transaksi_penuh(pesanan)
    matriks, _ = pola(pesanan)
    harian = matriks.sum(axis=1)
    jam = penuh.jam.value_counts()
    hari, waktu = matriks.stack().idxmax()
    return (harian.idxmax(), harian.max(), jam.idxmax(), jam.max(),
            hari, waktu, matriks.loc[hari, waktu])


def puncak_produk(pesanan):
    penuh, _ = transaksi_penuh(pesanan)
    baris = pesanan[pesanan.pesanan.isin(penuh.pesanan)].drop_duplicates(["produk", "pesanan"])
    hitung = baris.groupby(["produk", baris.tanggal.dt.dayofweek, "jam"]).size()
    teratas = hitung[hitung == hitung.groupby(level=0).transform("max")]
    return teratas.rename("frekuensi").reset_index().assign(
        hari=lambda df: df.tanggal.map(dict(enumerate(HARI))))


def simulasi(iklan, biaya, langkah=10, penurunan=25):
    """Skenario penjualan langsung per 31 hari. Persentase berbasis GMV langsung."""
    if not (0 < langkah <= 100 and 0 <= penurunan <= 100):
        raise ValueError("Persentase skenario tidak valid.")
    r = iklan.join(biaya, validate="one_to_one")
    persen = ["platform", "pajak", "hpp", "lain"]
    angka = r[persen + ["tetap"]]
    if angka.isna().any().any() or (angka < 0).any().any() or (r[persen] > 100).any().any():
        raise ValueError("Lengkapi biaya. Gunakan persentase 0–100 dan biaya tetap minimal Rp0.")
    r["margin"] = 1 - r[persen].sum(axis=1) / 100
    r["penerimaan"] = (r.gmv_langsung * (1 - (r.platform + r.pajak) / 100)).round().astype(int)
    r["net"] = (r.gmv_langsung * r.margin - r.biaya - r.tetap).round().astype(int)
    r["tambahan_roas"] = r.direct * (1 - penurunan / 100)
    r["uji_pct"] = langkah
    r["penurunan_pct"] = penurunan
    r["aksi"] = "Tetap"
    # Kenaikan diuji dengan respons tambahan yang lebih rendah dari rata-rata.
    naik = ((r.saran == "Uji naikkan anggaran") & (r.net > 0)
            & (r.tambahan_roas * r.margin > 1))
    r.loc[naik, "aksi"] = "Naikkan"
    # Menghentikan iklan tidak menghilangkan biaya tetap.
    rugi_variabel = r.gmv_langsung * r.margin < r.biaya
    r.loc[rugi_variabel, "aksi"] = "Jeda"
    r["anggaran"] = r.biaya
    r.loc[naik, "anggaran"] = (r.biaya[naik] * (1 + langkah / 100)).round().astype(int)
    r.loc[rugi_variabel, "anggaran"] = 0
    selisih = r.anggaran - r.biaya
    r["delta_net"] = (selisih * (r.tambahan_roas * r.margin - 1)).round().astype(int)
    r.loc[rugi_variabel, "delta_net"] = -r.tetap - r.net
    r["net_uji"] = r.net + r.delta_net
    return r
