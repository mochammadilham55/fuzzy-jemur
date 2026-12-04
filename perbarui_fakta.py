import glob
import json
import os
import re
import sys

import fuzzy
from bmkg import parse

AKAR = os.path.dirname(os.path.abspath(__file__))
DOKUMEN = os.path.join(AKAR, "FAKTA_ASUMSI.md")
DATA_UJI = os.path.join(AKAR, "laporan", "data-uji")

TINJAUAN = {
    "Curah hujan Tidak": ("(0; 0; 0,6; 1,2)", "Asumsi", "Sekitar 1 mm dari BMKG (per hari [4], per jam [7]), bukan per tiga jam; 0,6 dan 1,2 asumsi"),
    "Curah hujan Hujan": ("(0,8; 1,5; 50; 50)", "Asumsi", "Sama seperti himpunan Tidak; 0,8 dan 1,5 asumsi"),
    "Kelembapan Kering": ("(0; 0; 55; 68)", "Asumsi", "Tidak ada sumber"),
    "Kelembapan Sedang": ("(60; 72; 72; 85)", "Asumsi", "Tidak ada sumber"),
    "Kelembapan Lembap": ("(78; 90; 100; 100)", "Fakta + asumsi", "Sekitar 80% dihitung dari model Mousa [2] pada 30 °C; pada 90% gabah hanya bisa kering sampai 16,7% [10]; 78 asumsi"),
    "Awan Cerah": ("rumus; μ(50) = 0,905; μ(80) = 0,532; μ(100) = 0", "Fakta", "1 − (awan/100)^3,4, yaitu bagian radiasi yang tersisa menurut Kasten dan Czeplak [8]"),
    "Awan Berawan": ("rumus; μ(50) = 0,095; μ(80) = 0,468; μ(100) = 1", "Fakta", "(awan/100)^3,4, yaitu bagian dari penurunan radiasi terbesar (75%) menurut Kasten dan Czeplak [8]"),
    "Keluaran Rendah": ("(0; 0; 20; 40)", "Asumsi", "Tidak ada sumber"),
    "Keluaran Sedang": ("(30; 50; 50; 70)", "Asumsi", "Tidak ada sumber"),
    "Keluaran Tinggi": ("(60; 80; 100; 100)", "Asumsi", "Tidak ada sumber"),
    "Aturan R1": ("hujan Hujan → Rendah", "Fakta + asumsi", "Fakta: saat hujan gabah ditutup [1]. Asumsi: tingkat Rendah"),
    "Aturan R2": ("kelembapan Lembap → Rendah", "Fakta + asumsi", "Fakta: makin lembap, makin tinggi kadar air keseimbangan [2]. Asumsi: penerapannya pada penjemuran dan tingkat Rendah"),
    "Aturan R3": ("hujan Tidak, kelembapan Kering, awan Cerah → Tinggi", "Fakta + asumsi", "Fakta: radiasi lebih besar saat langit kurang berawan [3]. Asumsi: tingkat Tinggi"),
    "Aturan R4": ("hujan Tidak, kelembapan Sedang, awan Cerah → Tinggi", "Fakta + asumsi", "Fakta: arah pengaruh [2][3]. Asumsi: tingkat Tinggi"),
    "Aturan R5": ("hujan Tidak, kelembapan Kering, awan Berawan → Rendah", "Fakta + asumsi", "Fakta: langit tertutup penuh hanya meneruskan sekitar 25% radiasi langit cerah [8]. Asumsi: tingkat Rendah"),
    "Aturan R6": ("hujan Tidak, kelembapan Sedang, awan Berawan → Rendah", "Fakta + asumsi", "Sama seperti R5"),
    "Batas label Cukup": ("40", "Asumsi", "Tidak ada sumber"),
    "Batas label Layak": ("65", "Asumsi", "Tidak ada sumber"),
    "Target lama jemur (hari)": ("3,5", "Asumsi", "Titik tengah 3–4 hari [5]"),
    "Kadar air target": ("14% (SNI 224:2023)", "Fakta", "Kadar air maksimum gabah kering giling mutu Premium dan Medium I [9]"),
    "Ambang tunda": ("0,5", "Asumsi", "Tidak ada sumber"),
    "Skor bernilai 0 hari": ("15,5", "Asumsi", "Konversi skor ke hari tidak punya sumber"),
    "Skor bernilai 1 hari": ("50", "Asumsi", "Konversi skor ke hari tidak punya sumber"),
    "Batas atas hari tipikal per slot": ("2", "Asumsi", "Tidak ada sumber"),
    "Jam mulai jemur": ("8", "Asumsi", "Praktik gabah benih di Banyuwangi [6], diterapkan ke gabah di Jember"),
    "Jam selesai jemur": ("17", "Asumsi", "Tidak ada sumber"),
}


def angka(nilai):
    return f"{nilai:.10g}".replace(".", ",")


def titik(nilai):
    if callable(nilai):
        return "rumus; " + "; ".join(f"μ({x}) = {angka(round(nilai(x), 3))}" for x in (50, 80, 100))
    return "(" + "; ".join(angka(n) for n in nilai) + ")"


def batas_label(label):
    for i in range(1001):
        if fuzzy.label_skor(i / 10) == label:
            return angka(i / 10)
    return "-"


def jam(nama):
    with open(os.path.join(AKAR, "app.py"), encoding="utf-8") as f:
        return re.search(rf"^{nama}\s*=\s*(\d+)", f.read(), re.M).group(1)


def nilai_sekarang():
    hasil = {}
    for kunci, nama in (("hujan", "Curah hujan"), ("kelembapan", "Kelembapan"), ("awan", "Awan")):
        for himpunan, nilai in fuzzy.VARIABEL[kunci]["himpunan"].items():
            hasil[f"{nama} {himpunan}"] = titik(nilai)
    for himpunan, nilai in fuzzy.KELUARAN.items():
        hasil[f"Keluaran {himpunan}"] = titik(nilai)
    for aturan in fuzzy.ATURAN:
        syarat = ", ".join(f"{v} {h}" for v, h in aturan["jika"].items())
        hasil[f"Aturan R{aturan['no']}"] = f"{syarat} → {aturan['maka']}"
    hasil["Batas label Cukup"] = batas_label("Cukup")
    hasil["Batas label Layak"] = batas_label("Layak")
    hasil["Target lama jemur (hari)"] = angka(fuzzy.TARGET_HARI)
    hasil["Kadar air target"] = fuzzy.KADAR_AIR_TARGET
    hasil["Ambang tunda"] = angka(fuzzy.AMBANG_TUNDA)
    hasil["Skor bernilai 0 hari"] = angka(round(fuzzy.SKOR_RENDAH, 1))
    hasil["Skor bernilai 1 hari"] = angka(round(fuzzy.SKOR_SEDANG, 1))
    hasil["Batas atas hari tipikal per slot"] = angka(fuzzy.setara_hari(1000))
    hasil["Jam mulai jemur"] = jam("JAM_MULAI")
    hasil["Jam selesai jemur"] = jam("JAM_SELESAI")
    return hasil


def tabel_parameter():
    sekarang = nilai_sekarang()
    baris = ["| Parameter | Nilai di kode | Jenis | Dasar | Status |", "|---|---|---|---|---|"]
    masalah = []
    for nama in list(sekarang) + [n for n in TINJAUAN if n not in sekarang]:
        nilai = sekarang.get(nama, "sudah dihapus")
        lama, jenis, dasar = TINJAUAN.get(nama, ("belum ada", "Belum dinilai", "-"))
        status = "Sesuai" if nilai == lama else f"**PERLU DITINJAU** (nilai saat dinilai: {lama})"
        if nilai != lama:
            masalah.append(f"{nama}: {lama} -> {nilai}")
        baris.append(f"| {nama} | {nilai} | {jenis} | {dasar} | {status} |")
    return "\n".join(baris), masalah


def tabel_pengujian():
    sah = 0
    total = 0
    for h in range(30):
        for k in range(0, 101, 2):
            for a in range(0, 101, 2):
                d = {"hujan": fuzzy.fuzzifikasi("hujan", h / 5),
                     "kelembapan": fuzzy.fuzzifikasi("kelembapan", k),
                     "awan": fuzzy.fuzzifikasi("awan", a)}
                total += 1
                sah += any(min(d[v][s] for v, s in r["jika"].items()) > 0 for r in fuzzy.ATURAN)
    rendah = fuzzy.defuzzifikasi({"Rendah": 1.0, "Sedang": 0.0, "Tinggi": 0.0})
    tinggi = fuzzy.defuzzifikasi({"Rendah": 0.0, "Sedang": 0.0, "Tinggi": 1.0})
    contoh = fuzzy.hitung(0, 64, 40)
    jumlah = {"Tidak Layak": 0, "Cukup": 0, "Layak": 0}
    mulai, selesai = int(jam("JAM_MULAI")), int(jam("JAM_SELESAI"))
    berkas = sorted(glob.glob(os.path.join(DATA_UJI, "*.json")))
    for nama in berkas:
        with open(nama, encoding="utf-8") as f:
            for s in parse(json.load(f))["slots"]:
                if mulai <= s["hour"] <= selesai:
                    jumlah[fuzzy.hitung(s["tp"], s["hu"], s["tcc"])["label"]] += 1
    return "\n".join([
        "| Hasil hitung | Nilai sekarang |", "|---|---|",
        f"| Titik kisi yang mengaktifkan minimal satu aturan | {sah} dari {total} |",
        f"| Centroid Rendah dan Tinggi | {angka(round(rendah, 1))} dan {angka(round(tinggi, 1))} |",
        f"| Contoh hujan 0 mm, kelembapan 64%, awan 40% | {angka(contoh['skor'])} ({contoh['label']}) |",
        f"| Data uji beku: {len(berkas)} desa, {sum(jumlah.values())} slot | "
        f"Tidak Layak {jumlah['Tidak Layak']}, Cukup {jumlah['Cukup']}, Layak {jumlah['Layak']} |",
    ]), berkas


def ganti(teks, nama, isi):
    pola = rf"(<!-- {nama}:mulai -->\n).*?(<!-- {nama}:selesai -->)"
    baru, n = re.subn(pola, lambda m: m.group(1) + isi + "\n" + m.group(2), teks, flags=re.S)
    if n != 1:
        raise SystemExit(f"Penanda {nama} tidak ditemukan di FAKTA_ASUMSI.md")
    return baru


def main():
    with open(DOKUMEN, encoding="utf-8") as f:
        lama = f.read()
    tabel, masalah = tabel_parameter()
    baru = ganti(lama, "parameter", tabel)
    uji, berkas = tabel_pengujian()
    if berkas:
        baru = ganti(baru, "pengujian", uji)
    else:
        print("Folder laporan/data-uji tidak ada, tabel pengujian tidak diubah.")
    if "--cek" in sys.argv:
        print("Sudah mutakhir." if baru == lama else "FAKTA_ASUMSI.md belum diperbarui.")
    else:
        with open(DOKUMEN, "w", encoding="utf-8", newline="\n") as f:
            f.write(baru)
        print("FAKTA_ASUMSI.md diperbarui." if baru != lama else "Tidak ada perubahan.")
    for m in masalah:
        print("PERLU DITINJAU:", m)
    if masalah or ("--cek" in sys.argv and baru != lama):
        sys.exit(1)


if __name__ == "__main__":
    main()
