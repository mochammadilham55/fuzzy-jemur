import json
import os

from flask import Flask, jsonify, render_template, request

import bmkg
import fuzzy

app = Flask(__name__)

JEMUR_START, JEMUR_END = 6, 17
TAMPIL_START, TAMPIL_END = 6, 17

BASE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(BASE, "data", "wilayah-jember.json"), encoding="utf-8") as _f:
    WILAYAH = json.load(_f)


def get_kom():
    k = request.args.get("komoditas", fuzzy.DEFAULT_KOM)
    return k if k in fuzzy.PROFIL else fuzzy.DEFAULT_KOM


def build_slots(adm4, kom):
    data = bmkg.get_forecast(adm4)
    slots = []
    for s in data["slots"]:
        if not TAMPIL_START <= s["hour"] <= TAMPIL_END:
            continue
        r = fuzzy.infer(s["t"], s["hu"], s["tp"], s["tcc"], s["ws"], kom)
        slots.append({**s, **r, "is_jemur": JEMUR_START <= s["hour"] <= JEMUR_END})
    return data, slots


@app.get("/")
def index():
    return render_template("index.html", default_adm4=bmkg.DEFAULT_ADM4)


@app.get("/api/wilayah")
def wilayah():
    return jsonify(WILAYAH)


@app.get("/api/forecast")
def forecast():
    adm4 = request.args.get("adm4", bmkg.DEFAULT_ADM4).strip() or bmkg.DEFAULT_ADM4
    if not bmkg.valid_adm4(adm4):
        return jsonify({"error": "Kode adm4 tidak valid. Format: 35.09.21.1002"}), 400
    kom = get_kom()
    try:
        data, slots = build_slots(adm4, kom)
    except RuntimeError as e:
        return jsonify({"error": str(e)}), 503
    if not slots:
        return jsonify({"error": "Tidak ada slot cuaca pada jendela jemur"}), 503
    window = [s for s in slots if s["is_jemur"]]
    best = max(window or slots, key=lambda s: s["skor"])
    return jsonify({"lokasi": data["lokasi"], "source": data["source"], "note": data.get("note"),
                    "komoditas": kom, "profil": fuzzy.PROFIL[kom], "best": best["local"],
                    "jendela": [JEMUR_START, JEMUR_END], "estimasi": fuzzy.estimasi_kering(window or slots, kom),
                    "slots": slots})


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
