# Analisis Performa Penjualan dan Efektivitas Iklan Shopee pada UMKM Giftery Art#2

Proyek Data Science Asah dengan data aktual 18 November–18 Desember 2026. Baca [notebook beserta hasilnya](analysis.ipynb) atau buka [dashboard Streamlit](dashboard.py) untuk menjelajahi hasil.

## Menjalankan secara lokal

Gunakan Python 3.12–3.14. Pengujian dilakukan dengan Python 3.14.7. Dari direktori proyek jalankan perintah berikut di Linux atau macOS.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
jupyter notebook analysis.ipynb
```

Di Windows PowerShell, aktifkan lingkungan dengan `.venv\Scripts\Activate.ps1`. Pilih kernel lingkungan tersebut dan jalankan seluruh sel secara berurutan. Untuk dashboard, jalankan perintah berikut dalam terminal dengan lingkungan yang sama.

```bash
streamlit run dashboard.py
```

Setelah instalasi, kedua aplikasi memakai CSV lokal tanpa login Shopee. Salin seluruh folder proyek saat mengumpulkan tugas. Notebook mandiri memerlukan folder dataset. Dashboard juga memerlukan analisis.py dan dashboard.css. Cari produk dengan nama atau kode, lalu klik nama untuk membaca judul lengkap Shopee.

## Sumber dan cara membaca hasil

| CSV | Isi | Penggunaan |
|---|---|---|
| katalog | 21 judul produk dan kode lokal | Nama ringkas untuk tabel, pencarian, grafik dan ekspor |
| pesanan | 1.045 baris item dari Order All | Omzet dan unit dari pesanan selesai, waktu dari pesanan selain batal dan belum bayar |
| iklan | 11 baris Shopee Ads selama periode penuh | ROAS, Direct ROAS, prioritas pengujian |
| kunjungan | 13 jam Product Overview pada 18 Desember | Konteks kunjungan |
| toko | 3 ringkasan Shop Statistics pada 18 Desember | Perbedaan kategori pesanan |

Data statis sudah diseleksi dan disamarkan. ID pesanan dan varian berupa nomor lokal. Judul produk disingkat dan nama toko menggunakan nama samaran. File asli dan kontak pembeli tidak disertakan. Jaga kerahasiaan data penjualan.

- **Iklan.** Keychain Keyboard Fidget Hadiah memimpin ROAS. Produk ini dan Keychain Keyboard Custom Nama hampir setara pada Direct ROAS. Gunakan filter rekomendasi dan tombol unduh untuk melihat rincian setiap kelompok. Kampanye tingkat toko dialokasikan menurut porsi penjualan setelah voucher penjual.
- **Produk.** Bandingkan omzet Keychain Keyboard Custom Nama dengan volume Blue Switch. Pesanan besar dapat mengubah peringkat unit secara tajam.
- **Waktu.** Sabtu pukul 11 merupakan puncak rata-rata pada 29 hari penuh. Ini petunjuk untuk persiapan stok, bukan bukti pengaruh jam iklan.

Omzet pesanan selesai dan GMV iklan tidak dapat dijumlahkan. Rekomendasi menggunakan median internal dan perlu diuji sebelum mengubah anggaran.

## Dasar net dan pembagian iklan

Gunakan 440 pesanan selesai. Subtotal sudah memuat diskon produk. Voucher penjual Rp667.250 pada 67 pesanan dan biaya proses Rp1.250 per pesanan dibagi proporsional ke item. Voucher Shopee tidak mengurangi pendapatan seller. Biaya iklan toko Rp436.789 dibagi sesuai penjualan setelah voucher, lalu biaya iklan produk dikurangi satu kali. GMV iklan tidak ditambahkan ke omzet. Biaya program atau komisi di luar laporan belum dapat direkonsiliasi.

HPP 40% dari subtotal sebelum voucher adalah asumsi pemilik proyek. Admin 9% adalah pendekatan kategori suvenir non-Mall. PPh 22 sebesar 0,5% adalah skenario pemotongan jika berlaku. Estimasi net mengikuti arus penerimaan dan belum membuktikan dana cair aktual. Klik nominal untuk melihat komponen.

- [Syarat layanan Shopee, bagian 19](https://help.shopee.co.id/portal/4/article/71187)
- [Referensi kategori suvenir](https://risetika.temaninovasi.com/artikel/cara-menghitung-harga-jual-gantungan-kunci)
- [DJP, pemungutan dan pengecualian PPh 22](https://www.pajak.go.id/id/tentang-pajak/marketplace)
- [DJP, tanggal pemberlakuan](https://pajak.go.id/id/pengumuman/penundaan-waktu-pemberlakuan-ketentuan-pemungutan-pph-pasal-22-oleh-marketplace)

Distribusi 31 hari menguji jeda saat Direct ROAS di bawah 1× dan net negatif. Dana dipindah ke produk dengan net positif dan tiga metrik minimal median, menurut urutan Direct ROAS dengan batas tambahan 10% per produk. Angka ini batas uji. Data agregat belum menunjukkan titik optimal. Pesanan Bag Charm masih dalam pengiriman, jadi periksa hasil akhirnya dan dampak penjualan lintas produk sebelum menjeda.
