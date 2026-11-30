import json
import os

from flask import Flask, jsonify, render_template, request

import bmkg
import fuzzy

app = Flask(__name__)

JAM_MULAI = 8
JAM_SELESAI = 17

FOLDER = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(FOLDER, "data", "wilayah-jember.json"), encoding="utf-8") as f:
    WILAYAH = json.load(f)


def hitung_semua_slot(adm4):
    data = bmkg.get_forecast(adm4)
    slots = []
    for slot in data["slots"]:
        if JAM_MULAI <= slot["hour"] <= JAM_SELESAI:
            hasil = fuzzy.hitung(slot["tp"], slot["hu"], slot["tcc"])
            slot.update(hasil)
            slots.append(slot)
    return data, slots


@app.get("/")
def index():
    return render_template("index.html", default_adm4=bmkg.DEFAULT_ADM4)


@app.get("/api/wilayah")
def wilayah():
    return jsonify(WILAYAH)


@app.get("/api/forecast")
def forecast():
    adm4 = request.args.get("adm4", "").strip() or bmkg.DEFAULT_ADM4
    if not bmkg.valid_adm4(adm4):
        return jsonify({"error": "Kode adm4 tidak valid. Format: 35.09.21.1002"}), 400

    try:
        data, slots = hitung_semua_slot(adm4)
    except RuntimeError as e:
        return jsonify({"error": str(e)}), 503
    if not slots:
        return jsonify({"error": "Tidak ada slot cuaca pada jam jemur"}), 503

    terbaik = max(slots, key=lambda slot: slot["skor"])
    return jsonify({
        "lokasi": data["lokasi"],
        "source": data["source"],
        "note": data.get("note"),
        "best": terbaik["local"],
        "jendela": [JAM_MULAI, JAM_SELESAI],
        "estimasi": fuzzy.estimasi_kering(slots),
        "slots": slots,
    })


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
