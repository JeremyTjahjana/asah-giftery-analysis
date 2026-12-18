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


def bagi(total, bobot):
    """Alokasi proporsional dalam rupiah bulat dengan sisa terbesar."""
    nilai = bobot * total / bobot.sum()
    bulat = nilai.astype(int)
    sisa = int(total - bulat.sum())
    bulat.loc[(nilai - bulat).nlargest(sisa).index] += 1
    return bulat


def hasil_produk(pesanan, iklan):
    # Kolom voucher berulang per pesanan, sedangkan diskon produk sudah di subtotal.
    d = pesanan.loc[pesanan.status == "Selesai"].copy()
    d["awal"] = d.harga_awal * d.jumlah
    assert (d.awal - d.diskon_penjual == d.subtotal).all()
    assert d.paket_penjual.eq(0).all() and d.retur.eq(0).all()
    d["voucher"] = 0
    d["proses"] = 0
    for _, grup in d.groupby("pesanan"):
        assert grup.voucher_penjual.nunique() == 1
        d.loc[grup.index, "voucher"] = bagi(grup.voucher_penjual.iloc[0], grup.subtotal)
        d.loc[grup.index, "proses"] = bagi(1250, grup.subtotal)
    r = d.groupby("produk")[["awal", "diskon_penjual", "subtotal", "voucher", "proses"]].sum()
    r["dasar"] = r.subtotal - r.voucher
    r["admin"] = (r.dasar * .09).round().astype(int)
    r["pph"] = (r.dasar * .005).round().astype(int)
    r["hpp"] = (r.subtotal * .40).round().astype(int)
    r["kampanye_toko"] = bagi(iklan.loc["Toko", "biaya"], r.dasar)
    biaya = iklan.drop(index="Toko").biaya.rename("iklan_produk")
    r = r.join(biaya, how="outer").fillna(0).astype(int)
    r["penerimaan"] = r.dasar - r.admin - r.pph - r.proses
    r["net"] = r.penerimaan - r.hpp - r.kampanye_toko - r.iklan_produk
    return r


def distribusi(iklan, rincian):
    """Pindahkan dana dari iklan dengan Direct ROAS di bawah 1× dan saldo negatif."""
    r = prioritas(iklan).join(rincian, validate="one_to_one")
    r["anggaran"] = r.biaya
    jeda = (r.direct < 1) & (r.net < 0)
    r.loc[jeda, "anggaran"] = 0
    dana = int(r.loc[jeda, "biaya"].sum())
    kandidat = r[(r.saran == "Uji naikkan anggaran") & (r.net > 0)].sort_values(
        ["direct", "langsung"], ascending=False)
    for kode, row in kandidat.iterrows():
        tambahan = min(dana, int(row.biaya * .10))
        r.loc[kode, "anggaran"] += tambahan
        dana -= tambahan
    r["perubahan"] = r.anggaran - r.biaya
    r["aksi"] = "Tetap"
    r.loc[jeda, "aksi"] = "Jeda"
    r.loc[r.perubahan > 0, "aksi"] = "Naikkan"
    return r.drop(columns="saran").sort_values("perubahan", ascending=False)
