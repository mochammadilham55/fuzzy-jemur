import numpy as np


def trapmf(x, a, b, c, d):
    if x < a or x > d:
        return 0.0
    if x < b:
        return (x - a) / (b - a)
    if x <= c:
        return 1.0
    return (d - x) / (d - c)


BASE_VARS = {
    "t": {"nama": "Suhu", "satuan": "°C", "min": 15, "max": 40, "plot_max": 40,
          "sets": {"Sejuk": (15, 15, 26, 29), "Hangat": (27, 30, 30, 33), "Panas": (31, 34, 40, 40)}},
    "hu": {"nama": "Kelembapan", "satuan": "%", "min": 0, "max": 100, "plot_max": 100,
           "sets": {"Kering": (0, 0, 55, 68), "Sedang": (60, 72, 72, 85), "Lembap": (78, 90, 100, 100)}},
    "tp": {"nama": "Curah Hujan", "satuan": "mm", "min": 0, "max": 50, "plot_max": 10,
           "sets": {"Tidak": (0, 0, 0.6, 1.2), "Ringan": (0.8, 1.5, 3, 5), "Lebat": (3, 6, 50, 50)}},
    "tcc": {"nama": "Tutupan Awan", "satuan": "%", "min": 0, "max": 100, "plot_max": 100,
            "sets": {"Cerah": (0, 0, 20, 45), "Berawan": (30, 60, 60, 88), "Mendung": (80, 92, 100, 100)}},
    "ws": {"nama": "Angin", "satuan": "km/jam", "min": 0, "max": 60, "plot_max": 40,
           "sets": {"Tenang": (0, 0, 5, 10), "Sedang": (6, 12, 12, 20), "Kencang": (15, 25, 60, 60)}},
}

PROFIL = {
    "gabah": {"nama": "Gabah", "hu_shift": 0, "tp_scale": 1.0, "target_hari": 3.5, "ka_target": "14% (SNI 6128:2015)",
              "sumber": "Sihombing dkk. (2024), MeKanik 17(1): penjemuran matahari biasanya 3-4 hari",
              "catatan": "Relatif toleran kelembapan; hujan menyebabkan butir retak/menguning."},
    "kopi": {"nama": "Kopi", "hu_shift": -3, "tp_scale": 0.8, "target_hari": 17.5, "ka_target": "12,5% (SNI 01-2907-2008)",
             "sumber": "Sirappa dkk. (2024), Warta BSIP Perkebunan 2(1): buah kopi dijemur 2-3 minggu",
             "catatan": "Lembap tinggi memicu jamur; pengeringan lama dan bertahap. "
                        "Kadar air setimbang 12,5% tercapai pada kelembapan udara 70% (Sirappa dkk., 2024)."},
    "kakao": {"nama": "Kakao", "hu_shift": -5, "tp_scale": 0.6, "target_hari": 3, "ka_target": "7,5% (SNI 2323:2008)",
              "sumber": "Pitaloka dkk. (2025), JIMA Agrokomplek 4(3): dijemur 3 hari hingga kadar air 7,1%",
              "catatan": "Sangat sensitif hujan dan kelembapan (risiko jamur)."},
    "tembakau": {"nama": "Tembakau", "hu_shift": -4, "tp_scale": 0.6, "target_hari": 5, "ka_target": "13-20% (SNI 01-0612-1989)",
                 "sumber": "Ramadhanti dkk. (2023), Technologica 1(2): rajangan, penurunan kadar air terbaik pada 5 hari",
                 "catatan": "Basah/embun menurunkan mutu daun; butuh udara kering."},
}
DEFAULT_KOM = "gabah"


def _adjust(spec, shift=0.0, scale=1.0):
    lo, hi = spec["min"], spec["max"]

    def f(v):
        if v <= lo or v >= hi:
            return v
        return round(v * scale + shift, 3)

    new = dict(spec)
    new["sets"] = {n: tuple(f(v) for v in pts) for n, pts in spec["sets"].items()}
    return new


_cache = {}


def get_vars(kom=DEFAULT_KOM):
    kom = kom if kom in PROFIL else DEFAULT_KOM
    if kom not in _cache:
        p = PROFIL[kom]
        v = dict(BASE_VARS)
        v["hu"] = _adjust(BASE_VARS["hu"], shift=p["hu_shift"])
        v["tp"] = _adjust(BASE_VARS["tp"], scale=p["tp_scale"])
        _cache[kom] = v
    return _cache[kom]


OUT_SETS = {"Rendah": (0, 0, 20, 40), "Sedang": (30, 50, 50, 70), "Tinggi": (60, 80, 100, 100)}
Z = np.linspace(0, 100, 1001)
OUT_CURVES = {k: np.array([trapmf(z, *p) for z in Z]) for k, p in OUT_SETS.items()}
CENTROID = {k: float((Z * c).sum() / c.sum()) for k, c in OUT_CURVES.items()}

RULES = [
    (1, {"tp": "Lebat"}, "Rendah"),
    (2, {"tp": "Ringan"}, "Rendah"),
    (3, {"tp": "Tidak", "tcc": "Cerah", "t": "Panas"}, "Tinggi"),
    (4, {"tp": "Tidak", "tcc": "Cerah", "t": "Hangat"}, "Tinggi"),
    (5, {"tp": "Tidak", "tcc": "Cerah", "t": "Sejuk"}, "Sedang"),
    (6, {"tp": "Tidak", "tcc": "Berawan", "t": "Panas"}, "Sedang"),
    (7, {"tp": "Tidak", "tcc": "Berawan", "t": "Hangat"}, "Sedang"),
    (8, {"tp": "Tidak", "tcc": "Berawan", "t": "Sejuk"}, "Rendah"),
    (9, {"tp": "Tidak", "tcc": "Mendung", "hu": "Lembap"}, "Rendah"),
    (10, {"tp": "Tidak", "tcc": "Mendung", "hu": "Sedang"}, "Sedang"),
    (11, {"tp": "Tidak", "tcc": "Mendung", "hu": "Kering"}, "Sedang"),
    (12, {"tp": "Tidak", "tcc": "Cerah", "hu": "Kering"}, "Tinggi"),
    (13, {"tp": "Tidak", "tcc": "Cerah", "hu": "Lembap"}, "Sedang"),
    (14, {"tcc": "Berawan", "hu": "Lembap"}, "Rendah"),
    (15, {"tp": "Tidak", "tcc": "Cerah", "ws": "Sedang"}, "Tinggi"),
    (16, {"tp": "Tidak", "ws": "Kencang"}, "Sedang"),
    (17, {"hu": "Lembap", "t": "Sejuk"}, "Rendah"),
]


def rule_text(cond, out):
    jika = " DAN ".join(f"{BASE_VARS[v]['nama']}={s}" for v, s in cond.items())
    return f"JIKA {jika} MAKA Kelayakan Jemur={out}"


def label_from_score(score):
    if score < 40:
        return "Tidak Layak"
    if score < 65:
        return "Cukup"
    return "Layak"


def infer(t, hu, tp, tcc, ws, komoditas=DEFAULT_KOM):
    VARS = get_vars(komoditas)
    raw = {"t": t, "hu": hu, "tp": tp, "tcc": tcc, "ws": ws}
    vals = {k: min(max(float(v), VARS[k]["min"]), VARS[k]["max"]) for k, v in raw.items()}

    mu = {k: {n: trapmf(vals[k], *p) for n, p in VARS[k]["sets"].items()} for k in VARS}

    fired = []
    for rid, cond, out in RULES:
        w = min(mu[v][s] for v, s in cond.items())
        if w > 0:
            fired.append({"id": rid, "w": round(w, 3), "out": out, "text": rule_text(cond, out)})
    fired.sort(key=lambda f: -f["w"])

    clip = {k: 0.0 for k in OUT_SETS}
    for f in fired:
        clip[f["out"]] = max(clip[f["out"]], f["w"])
    agg = np.zeros_like(Z)
    for k, c in clip.items():
        agg = np.maximum(agg, np.minimum(c, OUT_CURVES[k]))
    total = agg.sum()
    skor = float((Z * agg).sum() / total) if total > 0 else 50.0

    return {
        "input": vals,
        "mu": {k: {n: round(v, 3) for n, v in d.items()} for k, d in mu.items()},
        "rules": fired,
        "skor": round(skor, 1),
        "label": label_from_score(skor),
    }


AMBANG_TUNDA = 0.5


def estimasi_kering(slots, komoditas=DEFAULT_KOM):
    p = PROFIL.get(komoditas, PROFIL[DEFAULT_KOM])
    rendah, tipikal = CENTROID["Rendah"], CENTROID["Sedang"]
    per_hari = {}
    for s in slots:
        f = (s["skor"] - rendah) / (tipikal - rendah)
        per_hari.setdefault(s["local"][:10], []).append(min(max(f, 0.0), 2.0))

    hari, total = [], 0.0
    for tgl in sorted(per_hari):
        f = sum(per_hari[tgl]) / len(per_hari[tgl])
        total += f
        hari.append({"tanggal": tgl, "setara": round(f, 2), "kumulatif": round(total, 2)})

    target = p["target_hari"]
    selesai = next((h["tanggal"] for h in hari if h["kumulatif"] >= target), None)
    rata = total / len(hari) if hari else 0.0
    if selesai:
        status, sisa = "selesai", 0.0
    elif rata < AMBANG_TUNDA:
        status, sisa = "tunda", None
    else:
        status, sisa = "lanjut", round(target - total, 1)
    return {
        "target_hari": target, "ka_target": p["ka_target"], "sumber": p["sumber"],
        "tercapai": round(total, 1), "persen": round(min(total / target, 1) * 100, 1),
        "rata": round(rata, 2), "status": status, "selesai": selesai, "sisa_hari": sisa, "per_hari": hari,
    }
