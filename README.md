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

- **Iklan.** Keychain Keyboard Fidget Hadiah memimpin ROAS. Produk ini dan Keychain Keyboard Custom Nama hampir setara pada Direct ROAS. Gunakan filter rekomendasi dan tombol unduh untuk melihat rincian setiap kelompok. Kampanye tingkat toko hanya masuk angka gabungan.
- **Produk.** Bandingkan omzet Keychain Keyboard Custom Nama dengan volume Blue Switch. Pesanan besar dapat mengubah peringkat unit secara tajam.
- **Waktu.** Sabtu pukul 11 merupakan puncak rata-rata pada 29 hari penuh. Ini petunjuk untuk persiapan stok, bukan bukti pengaruh jam iklan.

Omzet pesanan selesai dan GMV iklan tidak dapat dijumlahkan. Rekomendasi menggunakan median internal dan perlu diuji sebelum mengubah anggaran.

## Simulasi laba dan anggaran

Buka **Iklan → Ubah biaya, pajak, dan skenario anggaran**. Isi biaya per produk, pilih skenario, lalu klik **Hitung ulang**. Klik angka laba untuk melihat penerimaan setelah potongan. Klik anggaran untuk melihat nominal perubahan dan alasan. Perubahan disimpan selama sesi dan ikut diunduh dalam CSV. Tidak ada perubahan otomatis ke akun seller.

- Asumsi contoh terhadap GMV langsung adalah platform 10%, pajak efektif 1%, HPP 40%, biaya lain 4% dan biaya tetap Rp0. Ini bukan tarif resmi. Jangan menghitung potongan dua kali.
- Net adalah simulasi kontribusi penjualan langsung setelah semua biaya yang dimasukkan. Iklan tingkat toko dan penjualan organik terpisah. Laporan ini tidak mengonfirmasi laba bersih aktual.
- Anggaran uji memakai periode 31 hari. Default menguji kenaikan 10% dengan Direct ROAS tambahan 25% lebih rendah dari historis. Pilih penurunan 0% untuk skenario linear. Uji kenaikan hanya jika kontribusi tambahan positif, laba simulasi positif dan ketiga metrik prioritas mencapai median. Jeda bila GMV langsung setelah biaya variabel belum menutup iklan.
- Waktu ramai toko dihitung dari 29 hari penuh. Lihat juga kolom Jam ramai di Penjualan produk untuk kombinasi hari dan jam per produk.
