# Fuzzy Jemur – Penentuan Waktu Penjemuran Hasil Panen

Web sederhana berbasis **Fuzzy Logic Mamdani** untuk menentukan waktu terbaik menjemur
**gabah, kopi, kakao, dan tembakau** dari prakiraan cuaca BMKG (suhu, kelembapan, curah hujan,
tutupan awan, angin). Keluaran: skor kelayakan jemur 0–100 beserta jam jemur terbaik.
Tiap slot dapat diketuk untuk melihat derajat keanggotaan dan aturan fuzzy yang aktif.

## Jalankan lokal
```bash
pip install -r requirements.txt
python app.py        # buka http://localhost:5000
```
Jika API BMKG tidak terjangkau, aplikasi memakai cache terakhir lalu `data/sample.json`.

## Struktur
- `fuzzy.py`  – fungsi keanggotaan, 17 aturan, profil komoditas, inferensi Mamdani (centroid)
- `bmkg.py`   – ambil data BMKG (`/publik/prakiraan-cuaca?adm4=...`), cache, fallback
- `app.py`    – Flask, jendela jemur 06–17, endpoint `/api/forecast` dan `/api/wilayah`
- `templates/`, `static/` – tampilan web (responsif)

## Cara kerja singkat
1. Fuzzifikasi 5 input → derajat keanggotaan (Rendah/Sedang/Tinggi dst.).
2. Evaluasi 17 aturan (AND = min).
3. Implikasi min, agregasi max, lalu defuzzifikasi centroid (Mamdani).
4. **Profil komoditas** menggeser kurva kelembapan dan curah hujan (kakao & tembakau lebih sensitif).
5. **Estimasi lama jemur**: lama jemur dari jurnal dibaca sebagai hari bercuaca tipikal. Skor tiap hari
   prakiraan dikonversi ke hari tipikal (skor 50 = 1 hari, 84,5 = sekitar 2 hari, 15,5 = 0; angka ini centroid himpunan output Sedang, Tinggi, Rendah). Bila 3 hari prakiraan
   rata-rata di bawah 0,5 hari tipikal, aplikasi menyarankan menunda penjemuran, bukan menebak lamanya.

## PENTING – nilai yang perlu divalidasi
Target lama jemur (`target_hari`) dan kadar air target diambil dari jurnal
2023–2025; daftar sumbernya ada di laporan. Yang masih **asumsi awal**:
geser kelembapan (`hu_shift`), skala hujan (`tp_scale`), serta konversi skor ke hari tipikal. Validasi dengan petani/pelaku
agroindustri atau dosen pembimbing sebelum presentasi. Acuan evaluasi dari deskripsi cuaca BMKG hanyalah pembanding awal;
untuk evaluasi final, buat acuan dari penilaian pakar/petani (kuesioner skenario).

## Deploy (Render.com, gratis)
1. Upload folder ini ke repo GitHub.
2. Render → New Web Service → pilih repo.
3. Build: `pip install -r requirements.txt` · Start: `gunicorn app:app`

## Kode wilayah
Parameter `adm4` = kode kelurahan/desa (Kemendagri). Aplikasi ini sudah memuat **seluruh
Kabupaten Jember**: 31 kecamatan dan 248 desa/kelurahan, dipilih lewat dua dropdown
(Kecamatan lalu Desa). Kode `adm4` terisi otomatis dan tetap bisa diubah manual untuk
wilayah di luar Jember. Wilayah bawaan: Sumbersari, Jember (`35.09.21.1002`).

Daftar wilayah ada di `data/wilayah-jember.json`, disarikan dari kode wilayah Kemendagri
(Kepmendagri No. 300.2.2-2138 Tahun 2025) melalui dataset
[cahyadsn/wilayah](https://github.com/cahyadsn/wilayah). Dokumentasi BMKG merujuk
Kepmendagri terbitan 2022, jadi bila ada desa yang kodenya ditolak API, aplikasi akan
jatuh ke cache atau data sampel dan menampilkan statusnya di layar.
