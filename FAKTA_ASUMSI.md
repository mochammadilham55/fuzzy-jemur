# Fakta dan Asumsi Fuzzy Jemur

- **Fakta:** didukung sumber, atau hasil hitung yang bisa diulang.
- **Asumsi:** ditetapkan perancang dan belum dibuktikan di lapangan.

Nomor rujukan [1]–[10] mengikuti daftar di `ATURAN.md`.

## Cara memperbarui

Jalankan perintah ini setiap kali `fuzzy.py`, `app.py`, atau data uji diubah:

```
python perbarui_fakta.py
```

- Tabel **Parameter** dan **Hasil hitung** ditulis ulang dari kode, jadi jangan diedit manual.
- Bila suatu nilai berubah, statusnya menjadi **PERLU DITINJAU**. Periksa apakah dasarnya masih berlaku, lalu ubah nilai dan dasarnya di `TINJAUAN` dalam `perbarui_fakta.py`, kemudian jalankan lagi.
- `python perbarui_fakta.py --cek` hanya memeriksa tanpa menulis.
- Bagian lain (fakta dari sumber dan asumsi umum) diperbarui manual bila rujukan atau rancangan berubah.

## Parameter

<!-- parameter:mulai -->
| Parameter | Nilai di kode | Jenis | Dasar | Status |
|---|---|---|---|---|
| Curah hujan Tidak | (0; 0; 0,6; 1,2) | Asumsi | Sekitar 1 mm dari BMKG (per hari [4], per jam [7]), bukan per tiga jam; 0,6 dan 1,2 asumsi | Sesuai |
| Curah hujan Hujan | (0,8; 1,5; 50; 50) | Asumsi | Sama seperti himpunan Tidak; 0,8 dan 1,5 asumsi | Sesuai |
| Kelembapan Kering | (0; 0; 55; 68) | Asumsi | Tidak ada sumber | Sesuai |
| Kelembapan Sedang | (60; 72; 72; 85) | Asumsi | Tidak ada sumber | Sesuai |
| Kelembapan Lembap | (78; 90; 100; 100) | Fakta + asumsi | Sekitar 80% dihitung dari model Mousa [2] pada 30 °C; pada 90% gabah hanya bisa kering sampai 16,7% [10]; 78 asumsi | Sesuai |
| Awan Cerah | rumus; μ(50) = 0,905; μ(80) = 0,532; μ(100) = 0 | Fakta | 1 − (awan/100)^3,4, yaitu bagian radiasi yang tersisa menurut Kasten dan Czeplak [8] | Sesuai |
| Awan Berawan | rumus; μ(50) = 0,095; μ(80) = 0,468; μ(100) = 1 | Fakta | (awan/100)^3,4, yaitu bagian dari penurunan radiasi terbesar (75%) menurut Kasten dan Czeplak [8] | Sesuai |
| Keluaran Rendah | (0; 0; 20; 40) | Asumsi | Tidak ada sumber | Sesuai |
| Keluaran Sedang | (30; 50; 50; 70) | Asumsi | Tidak ada sumber | Sesuai |
| Keluaran Tinggi | (60; 80; 100; 100) | Asumsi | Tidak ada sumber | Sesuai |
| Aturan R1 | hujan Hujan → Rendah | Fakta + asumsi | Fakta: saat hujan gabah ditutup [1]. Asumsi: tingkat Rendah | Sesuai |
| Aturan R2 | kelembapan Lembap → Rendah | Fakta + asumsi | Fakta: makin lembap, makin tinggi kadar air keseimbangan [2]. Asumsi: penerapannya pada penjemuran dan tingkat Rendah | Sesuai |
| Aturan R3 | hujan Tidak, kelembapan Kering, awan Cerah → Tinggi | Fakta + asumsi | Fakta: radiasi lebih besar saat langit kurang berawan [3]. Asumsi: tingkat Tinggi | Sesuai |
| Aturan R4 | hujan Tidak, kelembapan Sedang, awan Cerah → Tinggi | Fakta + asumsi | Fakta: arah pengaruh [2][3]. Asumsi: tingkat Tinggi | Sesuai |
| Aturan R5 | hujan Tidak, kelembapan Kering, awan Berawan → Rendah | Fakta + asumsi | Fakta: langit tertutup penuh hanya meneruskan sekitar 25% radiasi langit cerah [8]. Asumsi: tingkat Rendah | Sesuai |
| Aturan R6 | hujan Tidak, kelembapan Sedang, awan Berawan → Rendah | Fakta + asumsi | Sama seperti R5 | Sesuai |
| Batas label Cukup | 40 | Asumsi | Tidak ada sumber | Sesuai |
| Batas label Layak | 65 | Asumsi | Tidak ada sumber | Sesuai |
| Target lama jemur (hari) | 3,5 | Asumsi | Titik tengah 3–4 hari [5] | Sesuai |
| Kadar air target | 14% (SNI 224:2023) | Fakta | Kadar air maksimum gabah kering giling mutu Premium dan Medium I [9] | Sesuai |
| Ambang tunda | 0,5 | Asumsi | Tidak ada sumber | Sesuai |
| Skor bernilai 0 hari | 15,5 | Asumsi | Konversi skor ke hari tidak punya sumber | Sesuai |
| Skor bernilai 1 hari | 50 | Asumsi | Konversi skor ke hari tidak punya sumber | Sesuai |
| Batas atas hari tipikal per slot | 2 | Asumsi | Tidak ada sumber | Sesuai |
| Jam mulai jemur | 8 | Asumsi | Praktik gabah benih di Banyuwangi [6], diterapkan ke gabah di Jember | Sesuai |
| Jam selesai jemur | 17 | Asumsi | Tidak ada sumber | Sesuai |
<!-- parameter:selesai -->

## Hasil hitung

Angka berikut fakta tentang program, bukan bukti bahwa sarannya benar di lapangan.

<!-- pengujian:mulai -->
| Hasil hitung | Nilai sekarang |
|---|---|
| Titik kisi yang mengaktifkan minimal satu aturan | 78030 dari 78030 |
| Centroid Rendah dan Tinggi | 15,5 dan 84,5 |
| Contoh hujan 0 mm, kelembapan 64%, awan 40% | 73,9 (Layak) |
| Data uji beku: 10 desa, 75 slot | Tidak Layak 45, Cukup 22, Layak 8 |
<!-- pengujian:selesai -->

## Fakta dari sumber

| Fakta | Sumber | Catatan |
|---|---|---|
| Kadar air gabah setelah panen 20–27% basis basah | Maharani dkk. (2023) | |
| Kadar air maksimum gabah kering giling 14% (Premium dan Medium I), 15% (Medium II) | SNI 224:2023, dimuat BBPMP Bangka Belitung (2023) [9] | Teks resmi SNI belum dibaca |
| Penjemuran biasanya 3–4 hari; sumber yang sama juga menyebut 1–3 hari | Sihombing dkk. (2024) [5] | |
| Penjemuran dapat mencapai satu minggu | Kurniawan dkk. (2023) | |
| Saat hujan gabah ditutup; tebal hamparan 2–6 cm; dibalik tiap 2 jam | Kementan (2024) [1] | |
| Makin lembap udara, makin tinggi kadar air keseimbangan gabah | Mousa dkk. (2014) [2] | |
| Kadar air keseimbangan sekitar 14% pada kelembapan sekitar 80% dan suhu 30 °C | Dihitung dari model Oswin [2] | Bukan angka yang ditulis penulisnya |
| Pada 25 °C dan kelembapan 90%, gabah hanya bisa kering sampai 16,7% | FAO (Proctor, 1994) [10] | |
| Radiasi 4–5 kWh/m² (kemarau) dan sekitar 3 kWh/m² (hujan) per hari | Salvatierra-Rojas dkk. (2020) [3] | Filipina, rata-rata musim; naskah asli belum dibaca |
| Radiasi saat berawan = radiasi langit cerah × (1 − 0,75 (N/8)^3,4); langit tertutup penuh meneruskan 25% | Kasten dan Czeplak (1980), dimuat Smith dkk. (2017) [8] | Data per jam di Hamburg, Jerman; bukan pengukuran di Jember |
| Hari hujan dihitung sejak 1 mm per hari | BMKG (t.t.) [4] | |
| Hujan ringan 1–5 mm/jam atau 5–20 mm/hari | BMKG (2024) [7] | |
| Penjemuran gabah benih di Banyuwangi dimulai pukul 08.00 | Damayanti dkk. (2022) [6] | Gabah benih; nomor halaman belum ada |
| Jember salah satu penghasil padi di Jawa Timur | BPS Jember (2025) | Naskah asli belum dibaca |

## Asumsi umum

Asumsi yang tidak berupa angka di kode:

| Asumsi | Yang didukung sumber |
|---|---|
| Tutupan awan mewakili radiasi matahari | Rumus Kasten dan Czeplak [8] |
| Rumus Kasten dan Czeplak dari Hamburg berlaku untuk Jember | Tidak ada |
| Langit tertutup penuh dinilai Rendah | Radiasinya 25% dari langit cerah [8], tetapi tidak nol |
| Batas kadar air keseimbangan berlaku untuk penjemuran di bawah matahari | Diukur pada suhu dan kelembapan terkendali; permukaan gabah dapat berbeda dari udara |
| Suhu dan angin boleh diabaikan | Panduan hanya menyarankan menebalkan hamparan saat terik [1] |
| Definisi hujan per hari dan per jam dapat dipakai untuk slot tiga jam | Tidak ada |
| Cuaca setelah tiga hari prakiraan bersifat tipikal | Tidak ada |
| Prakiraan BMKG benar | Belum dibandingkan dengan cuaca sebenarnya |
| Data radiasi Filipina dapat dipakai untuk Jember | Tidak ada |
| Tiga variabel ini cukup untuk menilai kelayakan | Dipilih perancang berdasarkan rujukan [1][2][3] |
