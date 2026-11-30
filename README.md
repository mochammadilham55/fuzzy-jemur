# Fuzzy Jemur – Penentuan Waktu Penjemuran Hasil Panen

Web sederhana berbasis **Fuzzy Logic Mamdani** untuk menentukan waktu terbaik menjemur **gabah**
dari prakiraan cuaca BMKG (curah hujan, kelembapan, tutupan awan). Keluaran: skor kelayakan jemur
0–100 beserta jam jemur terbaik. Tiap slot dapat diketuk untuk melihat derajat keanggotaan dan aturan
fuzzy yang aktif.

## Jalankan lokal
```bash
pip install -r requirements.txt
python app.py        # buka http://localhost:5000
```
Jika API BMKG tidak terjangkau, aplikasi memakai cache terakhir lalu `data/sample.json`.

## Struktur
- `fuzzy.py`  – fungsi keanggotaan, 6 aturan, inferensi Mamdani (centroid), estimasi lama jemur
- `bmkg.py`   – ambil data BMKG (`/publik/prakiraan-cuaca?adm4=...`), cache, fallback
- `app.py`    – Flask, jam jemur 06–17, endpoint `/api/forecast` dan `/api/wilayah`
- `templates/`, `static/` – tampilan web (responsif)
- `ATURAN.md` – variabel, himpunan fuzzy, 6 aturan, dan rujukan ilmiahnya

## Cara kerja singkat
1. Fuzzifikasi 3 input (curah hujan, kelembapan, tutupan awan) menjadi derajat keanggotaan.
2. Evaluasi 6 aturan (DAN = min).
3. Implikasi min, agregasi max, lalu defuzzifikasi centroid (Mamdani).
4. **Estimasi lama jemur**: target 3,5 hari sampai kadar air 14% (Sihombing dkk., 2024). Skor tiap hari
   prakiraan dikonversi ke hari tipikal (skor 50 = 1 hari, 84,5 = sekitar 2 hari, 15,5 = 0). Bila 3 hari
   prakiraan rata-rata di bawah 0,5 hari tipikal, aplikasi menyarankan menunda penjemuran.

## Asumsi yang perlu divalidasi
Konversi skor ke hari tipikal dan ambang tunda 0,5 adalah asumsi model, bukan dari jurnal. Dasar setiap
aturan tercatat di `ATURAN.md`.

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
