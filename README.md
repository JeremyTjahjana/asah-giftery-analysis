# Analisis Performa Penjualan & Efektivitas Iklan Shopee — UMKM Giftery Art#2

> **Dasbor Publik (Streamlit):** https://giftery-art-analysis.streamlit.app/  
> Proyek Data Science Asah dengan **data aktual primer UMKM Giftery Art#2** periode **18 November–18 Desember 2026**. Jelajahi [dashboard interaktif](https://giftery-art-analysis.streamlit.app/) (`dashboard.py`) atau baca analisis lengkapnya di [notebook beserta hasilnya](analysis.ipynb).

---

## 1. Masalah UMKM & Peran Data dalam Solusi Tim

### 3 Masalah UMKM yang Diselesaikan
**Giftery Art#2** adalah UMKM penjual aksesori *3D-printed* & suvenir custom di Shopee (gantungan kunci, *fidget clicker*, *keycap*, dan *bag charm*). Dalam operasionalnya, tim menghadapi **3 masalah utama**:
1. **Masalah 1 — Ilusi ROAS & Alokasi Biaya Iklan Belum Optimal:** ROAS bawaan Seller Centre ikut memasukkan pembelian produk lain (*cross-selling*). Akibatnya, produk yang tampak ber-ROAS lumayan bisa saja memiliki **Direct ROAS < 1×** dan **estimasi laba bersih (net) negatif** setelah dipotong HPP, biaya admin, biaya proses, voucher penjual, dan biaya iklan.
2. **Masalah 2 — Risiko Salah Prioritas Stok antara Nilai Omzet vs Volume Unit:** Produk penyumbang omzet tertinggi (seperti produk custom bernilai satuan lebih tinggi) kerap berbeda dengan produk bervolume unit terbanyak akibat pesanan grosir dalam jumlah besar, sehingga pengelolaan stok bahan baku berisiko salah sasaran.
3. **Masalah 3 — Jadwal Stok & Admin Operasional Belum Mengikuti Jam Ramai Pembeli:** Pesanan custom membutuhkan kesiapan admin chat dan kapasitas cetak 3D. Tanpa pemetaan hari dan jam pembuatan pesanan pada hari penuh 24 jam, tim kesulitan menentukan jam siaga operasional.

### Solusi & Peran Data dalam Tim
- **Data Science (`analysis.ipynb` & `analisis.py`):** Membersihkan dan memvalidasi lima ekspor Seller Centre, menyamarkan ID lokal tanpa menyimpan data pribadi pembeli, memodelkan estimasi laba bersih (*net*) hingga level produk, memetakan pemimpin omzet vs unit serta pola jam ramai, dan merumuskan skenario uji realokasi anggaran berbasis median internal (+10% batas uji).
- **Dasbor Pemantau Bisnis (`dashboard.py` — Streamlit):** Menyajikan tiga tampilan interaktif (**Iklan**, **Penjualan produk**, **Waktu pemesanan**) dengan pencarian produk, filter rekomendasi (`Semua produk`, `Naikkan`, `Tetap`, `Jeda`), rincian komponen laba per item (*expandable*), grafik perbandingan `ROAS` vs `Direct ROAS`, *heatmap* jam ramai, dan tombol **Unduh CSV** (`iklan.csv` / `penjualan.csv`) untuk tim lain.
- **Dukungan Data untuk Tim Lain / Tim Gen AI:** Hasil rekomendasi iklan dan ringkasan penjualan dapat diekspor langsung dari tab *Iklan* maupun dibaca dari modul `analisis.py` sebagai konteks faktual tanpa perlu login ke akun Shopee Seller Centre.

---

## 2. Pertanyaan Bisnis yang Dijawab

1. **Optimalisasi Biaya Iklan:** Bagaimana menentukan biaya iklan yang optimal untuk tiap produk agar laba maksimal dan penjualan meningkat?
2. **Pemimpin Penjualan Selesai:** Produk apa yang memimpin jumlah unit terjual dan omzet pada pesanan berstatus `Selesai`?
3. **Pola Waktu Pemesanan:** Jam dan hari apa toko paling ramai menerima pesanan?

---

## 3. Sumber Data Primer UMKM, Privasi, & Kamus Data (*Data Dictionary*)

Seluruh data pada folder `dataset/` merupakan **data primer aktual UMKM Giftery Art#2** (periode 18 November–18 Desember 2026) dari ekspor Seller Centre yang telah diseleksi dan disamarkan: nomor pesanan dan SKU diganti kode lokal, waktu dipecah menjadi tanggal dan jam, serta seluruh identitas, catatan, dan alamat pembeli dibuang.

| CSV | Isi | Penggunaan |
|---|---|---|
| `dataset/katalog.csv` | 21 judul produk dan kode lokal | Nama ringkas unik untuk tabel, pencarian, grafik, dan ekspor |
| `dataset/pesanan.csv` | 1.045 baris item (`828` pesanan unik) dari *Order All* | Omzet dan unit dari pesanan `Selesai`; waktu pemesanan selain `Batal` & `Belum Bayar` |
| `dataset/iklan.csv` | 11 baris performa Shopee Ads selama 31 hari penuh | `ROAS`, `Direct ROAS`, konversi langsung, dan prioritas uji anggaran |
| `dataset/kunjungan.csv` | 13 jam *Product Overview* pada 18 Desember 2026 | Konteks kunjungan per jam (pengunjung, keranjang, pembeli konfirmasi) |
| `dataset/toko.csv` | 3 ringkasan *Shop Statistics* pada 18 Desember 2026 | Perbedaan kategori pesanan (*Placed Order*, *Confirmed Order*, dll.) |

### Kamus Data Inti

#### A. `dataset/pesanan.csv`
| Kolom | Deskripsi |
|---|---|
| `pesanan` | ID pesanan lokal (dapat berulang bila 1 pesanan memuat beberapa variasi/produk) |
| `status` | Status pesanan Shopee (`Selesai`, `Sedang Dikirim`, `Batal`, `Belum Bayar`) |
| `tanggal`, `jam` | Tanggal (`YYYY-MM-DD`) dan jam (`0–23`) pesanan dibuat |
| `produk`, `varian` | Kode produk lokal (dipetakan via `katalog.csv`) dan ID varian lokal |
| `harga`, `jumlah`, `subtotal` | Harga satuan setelah diskon produk, kuantitas unit, dan nilai baris (`harga * jumlah`) |
| `harga_awal`, `diskon_penjual` | Harga sebelum diskon produk dan potongan diskon produk dari penjual |
| `voucher_penjual`, `voucher_shopee` | Nilai voucher penjual (diulang di tiap baris pesanan yang sama) dan voucher Shopee |
| `retur`, `paket_penjual` | Nilai retur dan paket penjual (terverifikasi `0` pada periode analisis) |

#### B. `dataset/iklan.csv` & Output Ekspor Dasbor (`iklan.csv` / `penjualan.csv`)
| Kolom | Deskripsi |
|---|---|
| `produk` / `kode` | Kode produk lokal atau `Toko` untuk kampanye *Shop GMV Max* |
| `status` | Status kampanye iklan (`Ongoing`, dll.) |
| `tayangan`, `klik` | Jumlah tayangan dan klik iklan selama 31 hari |
| `konversi`, `langsung` | Total konversi (termasuk lintas produk) vs konversi langsung produk yang diiklankan |
| `gmv`, `gmv_langsung` | Total GMV atribusi iklan vs *Direct GMV* (jangan dijumlahkan satu sama lain maupun ke omzet selesai) |
| `biaya` | Biaya iklan aktual (*Expense*) dalam rupiah |
| `roas`, `direct`, `cvr` | `gmv / biaya`, `gmv_langsung / biaya`, dan `100 * langsung / klik` |
| `net` / `anggaran` / `aksi` | Estimasi laba bersih produk, skenario anggaran uji 31 hari, dan rekomendasi (`Naikkan`, `Tetap`, `Jeda`) |

---

## 4. Ringkasan Temuan, Dasar Net, & Keterbatasan Penggunaan

### Ringkasan Temuan & Solusi untuk 3 Masalah
- **Solusi Masalah 1 (Efektivitas Iklan & Realokasi Anggaran):** Dari total biaya iklan **Rp1.731.491** (`ROAS` gabungan **12,48×**, `Direct ROAS` **10,94×**), **Keychain Keyboard Fidget Hadiah** mencatat ROAS tertinggi (`16,90×`), nyaris setara dengan **Keychain Keyboard Custom Nama** pada `Direct ROAS` (`14,97×` vs `14,98×`). Sebaliknya, **Bag Charm Custom Nama** hanya mencatat `Direct ROAS` **0,35×** (GMV langsung Rp33.637 dari biaya Rp97.146) dengan estimasi net negatif. Skenario uji mengalihkan **Rp97.146** dari Bag Charm ke 4 produk prioritas (batas kenaikan uji 10% per produk) dengan menjaga total anggaran produk tetap.
- **Solusi Masalah 2 (Prioritas Stok Omzet vs Volume Unit — `440` pesanan selesai, `2.630` unit, omzet Rp22.109.600):** **Keychain Keyboard Custom Nama** memimpin omzet sebesar **Rp10.292.000** (`46,55%`), sedangkan **Blue Switch** memimpin volume sebesar **2.050 unit** (dipengaruhi 1 pesanan grosir berisi 1.000 unit). Pemisahan kedua indikator ini mencegah salah prioritas stok bahan *3D print* maupun komponen mekanikal.
- **Solusi Masalah 3 (Jadwal Stok & Admin Jam Ramai — `668` pesanan pada 29 hari penuh 19 Nov–17 Des):** **Sabtu** memiliki rata-rata tertinggi (**42,25 pesanan/hari**) dengan puncak pada **Sabtu pukul 11.00–11.59** (`5,50` pesanan), sedangkan akumulasi lintas hari memuncak pada **pukul 18.00–18.59** (`49` pesanan). Tim disarankan menyiagakan stok dan admin chat custom sebelum jam puncak tersebut.

### Dasar Perhitungan Net & Keterbatasan
- Menggunakan **440 pesanan selesai** (`subtotal` sudah memuat diskon produk). Voucher penjual **Rp667.250** pada 67 pesanan dan biaya proses **Rp1.250 per pesanan** dialokasikan proporsional per item (`bagi()`), sedangkan voucher Shopee tidak mengurangi pendapatan seller. Biaya kampanye toko **Rp436.789** dibagi sesuai porsi penjualan setelah voucher, lalu biaya iklan produk dikurangi satu kali. Total **estimasi net** seluruh produk adalah **Rp8.279.995** (`37,45%` dari omzet).
- **Asumsi & Keterbatasan:** HPP **40%** dari subtotal sebelum voucher merupakan asumsi pemilik proyek; biaya admin **9%** adalah pendekatan kategori suvenir non-Mall; dan PPh 22 **0,5%** adalah skenario pemungutan jika berlaku. Estimasi net mengikuti arus penerimaan dan belum merupakan rekonsiliasi dana cair aktual (`escrow`). Data iklan berupa agregat 31 hari sehingga belum menunjukkan kurva respons harian, dan pesanan Bag Charm yang masih dalam pengiriman perlu dipantau sebelum menjeda permanen.

Referensi aturan potongan:
- [Syarat layanan Shopee, bagian 19](https://help.shopee.co.id/portal/4/article/71187)
- [Referensi kategori suvenir](https://risetika.temaninovasi.com/artikel/cara-menghitung-harga-jual-gantungan-kunci)
- [DJP, pemungutan dan pengecualian PPh 22](https://www.pajak.go.id/id/tentang-pajak/marketplace)
- [DJP, tanggal pemberlakuan](https://pajak.go.id/id/pengumuman/penundaan-waktu-pemberlakuan-ketentuan-pemungutan-pph-pasal-22-oleh-marketplace)

---

## 5. Menjalankan Secara Lokal

Gunakan Python 3.12–3.14 (pengujian dilakukan dengan Python 3.14.7). Dari direktori proyek jalankan:

```bash
python -m venv .venv
source .venv/bin/activate   # Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

- **Menjalankan Notebook:** `jupyter notebook analysis.ipynb` (jalankan seluruh sel berurutan).
- **Menjalankan Dashboard Streamlit:** `streamlit run dashboard.py`

Kedua aplikasi memakai CSV lokal pada folder `dataset/` tanpa login Shopee. Dashboard memerlukan `analisis.py`, `dashboard.css`, `.streamlit/config.toml`, dan folder `dataset/`.
