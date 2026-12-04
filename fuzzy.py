def berawan(awan):
    return (awan / 100) ** 3.4


def cerah(awan):
    return 1 - berawan(awan)


VARIABEL = {
    "hujan": {
        "nama": "Curah Hujan",
        "satuan": "mm",
        "min": 0,
        "max": 50,
        "himpunan": {
            "Tidak": (0, 0, 0.6, 1.2),
            "Hujan": (0.8, 1.5, 50, 50),
        },
    },
    "kelembapan": {
        "nama": "Kelembapan",
        "satuan": "%",
        "min": 0,
        "max": 100,
        "himpunan": {
            "Kering": (0, 0, 55, 68),
            "Sedang": (60, 72, 72, 85),
            "Lembap": (78, 90, 100, 100),
        },
    },
    "awan": {
        "nama": "Tutupan Awan",
        "satuan": "%",
        "min": 0,
        "max": 100,
        "himpunan": {
            "Cerah": cerah,
            "Berawan": berawan,
        },
    },
}

KELUARAN = {
    "Rendah": (0, 0, 20, 40),
    "Sedang": (30, 50, 50, 70),
    "Tinggi": (60, 80, 100, 100),
}

ATURAN = [
    {"no": 1, "jika": {"hujan": "Hujan"}, "maka": "Rendah"},
    {"no": 2, "jika": {"kelembapan": "Lembap"}, "maka": "Rendah"},
    {"no": 3, "jika": {"hujan": "Tidak", "kelembapan": "Kering", "awan": "Cerah"}, "maka": "Tinggi"},
    {"no": 4, "jika": {"hujan": "Tidak", "kelembapan": "Sedang", "awan": "Cerah"}, "maka": "Tinggi"},
    {"no": 5, "jika": {"hujan": "Tidak", "kelembapan": "Kering", "awan": "Berawan"}, "maka": "Rendah"},
    {"no": 6, "jika": {"hujan": "Tidak", "kelembapan": "Sedang", "awan": "Berawan"}, "maka": "Rendah"},
]

TARGET_HARI = 3.5
KADAR_AIR_TARGET = "14% (SNI 224:2023)"
AMBANG_TUNDA = 0.5


def trapesium(x, a, b, c, d):
    if x < a or x > d:
        return 0.0
    if x < b:
        return (x - a) / (b - a)
    if x <= c:
        return 1.0
    return (d - x) / (d - c)


def keanggotaan(bentuk, x):
    if callable(bentuk):
        return bentuk(x)
    return trapesium(x, *bentuk)


def fuzzifikasi(nama_variabel, nilai):
    var = VARIABEL[nama_variabel]
    nilai = max(var["min"], min(var["max"], nilai))
    derajat = {}
    for nama_himpunan, bentuk in var["himpunan"].items():
        derajat[nama_himpunan] = round(keanggotaan(bentuk, nilai), 3)
    return derajat


def teks_aturan(aturan):
    syarat = []
    for nama_variabel, nama_himpunan in aturan["jika"].items():
        syarat.append(VARIABEL[nama_variabel]["nama"] + " " + nama_himpunan)
    return "JIKA " + " DAN ".join(syarat) + " MAKA Kelayakan " + aturan["maka"]


def defuzzifikasi(kekuatan):
    pembilang = 0.0
    penyebut = 0.0
    for i in range(1001):
        z = i / 10
        tinggi = 0.0
        for nama_himpunan, titik in KELUARAN.items():
            terpotong = min(kekuatan[nama_himpunan], trapesium(z, *titik))
            tinggi = max(tinggi, terpotong)
        pembilang += z * tinggi
        penyebut += tinggi
    if penyebut == 0:
        return 50.0
    return pembilang / penyebut


def label_skor(skor):
    if skor < 40:
        return "Tidak Layak"
    if skor < 65:
        return "Cukup"
    return "Layak"


def hitung(hujan, kelembapan, awan):
    derajat = {
        "hujan": fuzzifikasi("hujan", hujan),
        "kelembapan": fuzzifikasi("kelembapan", kelembapan),
        "awan": fuzzifikasi("awan", awan),
    }

    aturan_aktif = []
    kekuatan = {"Rendah": 0.0, "Sedang": 0.0, "Tinggi": 0.0}
    for aturan in ATURAN:
        nilai_syarat = []
        for nama_variabel, nama_himpunan in aturan["jika"].items():
            nilai_syarat.append(derajat[nama_variabel][nama_himpunan])
        alpha = min(nilai_syarat)
        if alpha > 0:
            aturan_aktif.append({"no": aturan["no"], "alpha": alpha,
                                 "maka": aturan["maka"], "teks": teks_aturan(aturan)})
            kekuatan[aturan["maka"]] = max(kekuatan[aturan["maka"]], alpha)

    skor = round(defuzzifikasi(kekuatan), 1)
    return {
        "derajat": derajat,
        "aturan_aktif": aturan_aktif,
        "skor": skor,
        "label": label_skor(skor),
    }


SKOR_RENDAH = defuzzifikasi({"Rendah": 1.0, "Sedang": 0.0, "Tinggi": 0.0})
SKOR_SEDANG = defuzzifikasi({"Rendah": 0.0, "Sedang": 1.0, "Tinggi": 0.0})


def setara_hari(skor):
    nilai = (skor - SKOR_RENDAH) / (SKOR_SEDANG - SKOR_RENDAH)
    return max(0.0, min(2.0, nilai))


def estimasi_kering(slots):
    skor_per_tanggal = {}
    for slot in slots:
        tanggal = slot["local"][:10]
        if tanggal not in skor_per_tanggal:
            skor_per_tanggal[tanggal] = []
        skor_per_tanggal[tanggal].append(setara_hari(slot["skor"]))

    per_hari = []
    total = 0.0
    tanggal_selesai = None
    for tanggal in sorted(skor_per_tanggal):
        daftar = skor_per_tanggal[tanggal]
        rata_hari_ini = sum(daftar) / len(daftar)
        total += rata_hari_ini
        per_hari.append({"tanggal": tanggal, "setara": round(rata_hari_ini, 2), "kumulatif": round(total, 2)})
        if tanggal_selesai is None and total >= TARGET_HARI:
            tanggal_selesai = tanggal

    rata = total / len(per_hari) if per_hari else 0.0
    if tanggal_selesai:
        status = "selesai"
        sisa = 0.0
    elif rata < AMBANG_TUNDA:
        status = "tunda"
        sisa = None
    else:
        status = "lanjut"
        sisa = round(TARGET_HARI - total, 1)

    return {
        "target_hari": TARGET_HARI,
        "ka_target": KADAR_AIR_TARGET,
        "tercapai": round(total, 1),
        "persen": round(min(total / TARGET_HARI, 1) * 100, 1),
        "status": status,
        "selesai": tanggal_selesai,
        "sisa_hari": sisa,
        "per_hari": per_hari,
    }
