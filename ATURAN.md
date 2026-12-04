# Basis Aturan Fuzzy Penjemuran Gabah

Dokumen ini mencatat variabel, himpunan fuzzy, dan 6 aturan yang dipakai `fuzzy.py`, beserta rujukan ilmiahnya.

## Variabel masukan

Ketiga variabel diambil dari prakiraan cuaca BMKG per 3 jam.

| Variabel | Kode BMKG | Himpunan (a; b; c; d) | Dasar pemilihan |
|---|---|---|---|
| Curah hujan (mm) | `tp` | Tidak (0; 0; 0,6; 1,2), Hujan (0,8; 1,5; 50; 50) | Saat hujan, gabah harus ditutup dan penjemuran dihentikan [1]. Peralihan di sekitar 1 mm mengikuti definisi hari hujan BMKG (≥ 1 mm per hari) [4] dan hujan ringan (1–5 mm/jam) [7], sebagai pendekatan untuk slot 3 jam |
| Kelembapan (%) | `hu` | Kering (0; 0; 55; 68), Sedang (60; 72; 72; 85), Lembap (78; 90; 100; 100) | Kelembapan udara menentukan kadar air akhir yang bisa dicapai gabah [2]. Pada kelembapan 90% gabah hanya bisa kering sampai 16,7% [10] |
| Tutupan awan (%) | `tcc` | Berawan = (awan/100)^3,4; Cerah = 1 − Berawan | Pengganti data radiasi matahari, yang tidak tersedia dari BMKG [3]. Rumus mengikuti hubungan Kasten dan Czeplak antara tutupan awan dan radiasi [8] |

Suhu dan kecepatan angin tidak dipakai:
- **Suhu:** saat matahari sangat terik, panduan Kementan hanya menyarankan menebalkan tumpukan gabah menjadi 6–10 cm, bukan berhenti menjemur [1]. Suhu udara siang hari juga naik-turun bersama cerah atau tidaknya langit, yang sudah diwakili oleh tutupan awan.
- **Angin:** bukti bahwa aliran udara mempercepat pengeringan gabah yang ditemukan hanya berasal dari pengering mekanis dengan blower, bukan dari penjemuran terbuka.

Himpunan tutupan awan diturunkan dari rumus Kasten dan Czeplak (1980), seperti dimuat Smith dkk. [8]: radiasi saat berawan = radiasi langit cerah × (1 − 0,75 (N/8)^3,4), dengan N tutupan awan dalam okta. Dengan awan dalam persen, (awan/100)^3,4 adalah bagian dari penurunan radiasi terbesar (75%) yang sedang terjadi, sehingga dipakai sebagai derajat Berawan. Akibatnya:

| Tutupan awan | 20% | 45% | 60% | 80% | 90% | 100% |
|---|---|---|---|---|---|---|
| Radiasi dibanding langit cerah | 100% | 95% | 87% | 65% | 48% | 25% |
| Derajat Berawan | 0,004 | 0,066 | 0,176 | 0,468 | 0,699 | 1 |

Riwayat: rancangan awal memakai tiga himpunan trapesium (Cerah, Berawan, Mendung), lalu Mendung digabung ke Berawan (30; 60; 100; 100) dengan aturan Berawan → Sedang. Bentuk itu menilai awan 60% dan 100% sama, padahal menurut [8] radiasinya 87% dan 25%. Karena itu himpunan diganti rumus di atas dan R5–R6 diubah menjadi Rendah.

## Variabel keluaran

| Himpunan | Parameter (a; b; c; d) | Skor bila aktif penuh |
|---|---|---|
| Rendah | (0; 0; 20; 40) | 15,5 |
| Sedang | (30; 50; 50; 70) | 50 |
| Tinggi | (60; 80; 100; 100) | 84,5 |

Label: skor < 40 = Tidak Layak, 40–64,9 = Cukup, ≥ 65 = Layak.

Setelah R5 dan R6 diubah menjadi Rendah, tidak ada aturan yang menuju himpunan Sedang. Himpunan ini tetap ada karena centroid-nya (50) dipakai sebagai acuan satu hari tipikal pada estimasi lama jemur.

## Aturan

| No | JIKA | MAKA | Rujukan |
|---|---|---|---|
| R1 | Curah Hujan Hujan | Rendah | [1] |
| R2 | Kelembapan Lembap | Rendah | [2] |
| R3 | Curah Hujan Tidak DAN Kelembapan Kering DAN Tutupan Awan Cerah | Tinggi | [3] |
| R4 | Curah Hujan Tidak DAN Kelembapan Sedang DAN Tutupan Awan Cerah | Tinggi | [2][3] |
| R5 | Curah Hujan Tidak DAN Kelembapan Kering DAN Tutupan Awan Berawan | Rendah | [8] |
| R6 | Curah Hujan Tidak DAN Kelembapan Sedang DAN Tutupan Awan Berawan | Rendah | [8] |

Alasan tiap aturan:
- **R1:** gabah yang kehujanan harus ditutup plastik atau terpal, dan penjemuran baru dilanjutkan saat cuaca cerah [1]. Karena hujan menghentikan penjemuran, kondisi cuaca lain tidak perlu diperiksa.
- **R2:** model Oswin dari Mousa dkk. [2] pada suhu 30 °C memberi kadar air keseimbangan gabah sekitar 14% basis basah pada kelembapan sekitar 80%. Selama kelembapan tetap di atas itu, gabah diperkirakan tidak dapat mencapai batas aman 14%. Penerapannya pada penjemuran adalah asumsi perancang, karena suhu dan kelembapan di permukaan gabah yang terkena matahari dapat berbeda dari udara sekitarnya. Angka 80% adalah hasil perhitungan dari persamaan di jurnal tersebut, bukan angka yang ditulis langsung oleh penulisnya. Titik penuh 90% didukung FAO [10]: pada 25 °C dan kelembapan 90%, gabah hanya bisa kering sampai 16,7%.
- **R3 dan R4:** tidak hujan dan langit cerah berarti radiasi matahari penuh. Pada puncak himpunan Sedang (72%), kadar air keseimbangan gabah masih di bawah 14% [2], jadi gabah tetap bisa kering.
- **R5 dan R6:** langit yang tertutup penuh hanya meneruskan sekitar 25% radiasi langit cerah [8], sehingga pengeringan sangat lambat. Karena derajat Berawan mengikuti besarnya penurunan radiasi, aturan ini baru kuat saat awan mendekati 100%. Tingkat Rendah adalah asumsi perancang; sumber hanya memberi besar radiasinya.

Kelengkapan: kombinasi lengkap ketiga variabel ada 2 × 3 × 2 = 12. Keenam aturan sudah mencakup semuanya, karena R1 berlaku untuk semua kondisi hujan dan R2 untuk semua kondisi lembap. Pengujian pada kisi nilai hujan 0–5,8 mm (langkah 0,2) serta kelembapan dan tutupan awan 0–100% (langkah 2) menunjukkan setiap titik menyalakan minimal satu aturan.

## Metode inferensi

- **Fuzzifikasi:** fungsi keanggotaan trapesium untuk curah hujan dan kelembapan, serta rumus Kasten dan Czeplak untuk tutupan awan.
- **Operator DAN:** min. Kekuatan aturan (α) = derajat terkecil dari semua syaratnya.
- **Implikasi:** min. Kurva himpunan keluaran dipotong setinggi α.
- **Agregasi:** max. Bila beberapa aturan menuju himpunan yang sama, dipakai α terbesar.
- **Defuzzifikasi:** centroid pada titik 0; 0,1; …; 100.

## Estimasi lama jemur

Target lama jemur gabah 3,5 hari sampai kadar air 14% (kadar air maksimum gabah kering giling mutu Premium dan Medium I menurut SNI 224:2023 [9]) berasal dari Sihombing dkk. (2024) [5]: penjemuran "biasanya 3-4 hari". Jurnal yang sama juga menyebut 1-3 hari tergantung cuaca, sehingga 3,5 hari adalah pilihan yang lebih hati-hati.

Konversi skor ke hari tipikal adalah asumsi model, bukan dari jurnal:
- Skor 50 dihitung 1 hari tipikal, skor 15,5 dihitung 0, dan skor 84,5 sekitar 2 hari.
- Bila rata-rata 3 hari prakiraan di bawah 0,5 hari tipikal per hari, aplikasi menyarankan menunda penjemuran.

Slot yang dihitung hanya pukul 08.00–17.00. Jam mulai 08.00 mengikuti praktik penjemuran gabah benih di Banyuwangi (08.00–13.00) [6]. Jam selesai 17.00 adalah asumsi model.

## Rujukan

1. Balai Besar Perpustakaan dan Literasi Pertanian, Kementerian Pertanian. (2024, 21 Maret). *Info Teknologi: Pascapanen Padi: Teknologi Pengeringan dan Penyimpanan*. Disarikan dari *Inovasi Budi Daya Padi* (2017). https://pustaka.bppsdmp.pertanian.go.id/info-literasi/info-teknologi-pascapanen-padi-teknologi-pengeringan-dan-penyimpanan
2. Mousa, W., Ghazali, F. M., Jinap, S., Ghazali, H. M., & Radu, S. (2014). Sorption isotherms and isosteric heats of sorption of Malaysian paddy. *Journal of Food Science and Technology*, 51(10), 2656–2663. https://doi.org/10.1007/s13197-012-0799-4
3. Salvatierra-Rojas, A., Torres-Toledo, V., & Müller, J. (2020). Influence of surface reflection (albedo) in simulating the sun drying of paddy rice. *Applied Sciences*, 10(15), 5092. https://www.mdpi.com/2076-3417/10/15/5092
4. Badan Meteorologi, Klimatologi, dan Geofisika. (t.t.). *Laju perubahan curah hujan*. https://www.bmkg.go.id/iklim/analisis-laju-perubahan-curah-hujan
5. Sihombing, R., Basri, H., & Fatmawati, A. (2024). Perhitungan dan analisa konstruksi pada alat pengering gabah berkapasitas 70 kg/proses dengan menggunakan kompor gas dan sel surya sebagai sumber panas. *MeKanik: Jurnal Ilmiah Bidang Teknik Mesin*, 17(1), 28–35.
6. Damayanti, A. G., Ulfa, R., & Setyawan, B. (2022). Proses pengeringan gabah pada industri pembenihan padi di PT. Padi Nusantara Mangir - Rogojampi. *Jurnal Teknologi Pangan dan Ilmu Pertanian*, 4(1). https://ejournal.unibabwi.ac.id/index.php/jipang/article/view/2673
7. Badan Meteorologi, Klimatologi, dan Geofisika. (2024). *Surat Edaran Nomor SE.3/DM/XII/2024*. https://jdih.bmkg.go.id/common/dokumen/2024sedmbmkg003.pdf
8. Smith, C. J., Bright, J. M., & Crook, R. (2017). Cloud cover effect of clear-sky index distributions and differences between human and automatic cloud observations. *Solar Energy*, 144, 10–21. https://doi.org/10.1016/j.solener.2016.12.055 (memuat persamaan Kasten, F., & Czeplak, G. (1980). *Solar Energy*, 24(2), 177–189)
9. Balai Besar Penerapan Modernisasi Pertanian Bangka Belitung. (2023, 31 Agustus). *Standar mutu gabah SNI 224-2023*. https://babel.brmp.pertanian.go.id/berita/standar-mutu-gabah-sni-224-2023
10. Proctor, D. L. (Ed.). (1994). *Grain storage techniques: Evolution and trends in developing countries* (FAO Agricultural Services Bulletin No. 109). FAO. https://www.fao.org/4/T1838E/T1838E0u.htm

Catatan:
- Rujukan [2] terbit lebih dari 5 tahun lalu, tetapi yang dipakai adalah sifat fisik gabah (isoterm sorpsi), yang tidak berubah.
- Rujukan [3] dibaca dari ringkasan hasil pencarian karena situsnya menolak akses otomatis. Sebelum dikutip di laporan, periksa kalimat dan nomor halamannya di PDF aslinya.
