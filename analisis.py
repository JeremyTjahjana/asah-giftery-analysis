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


def pola(pesanan):
    valid = pesanan.loc[~pesanan.status.isin(["Batal", "Belum Bayar"])]
    unik = valid.drop_duplicates("pesanan")
    awal, akhir = pesanan.tanggal.min(), pesanan.tanggal.max()
    penuh = unik.loc[(unik.tanggal > awal) & (unik.tanggal < akhir)]
    tanggal = pd.date_range(awal + pd.Timedelta(days=1), akhir - pd.Timedelta(days=1))
    hitung = pd.crosstab(penuh.tanggal, penuh.jam).reindex(
        index=tanggal, columns=range(24), fill_value=0
    )
    rata = hitung.groupby(hitung.index.dayofweek).mean()
    rata.index = HARI
    return rata, len(penuh)
