import json
import os
import re
import tempfile
import time

import requests

BASE = os.path.dirname(os.path.abspath(__file__))
API = "https://api.bmkg.go.id/publik/prakiraan-cuaca"
DEFAULT_ADM4 = "35.09.21.1002"
TTL = 600
TTL_FALLBACK = 120
MEM_MAX = 500
ADM4_RE = re.compile(r"^\d{2}\.\d{2}\.\d{2}\.\d{4}$")
_mem = {}


def valid_adm4(adm4):
    return bool(ADM4_RE.match(adm4 or ""))


def _remember(adm4, now, result, ttl):
    if len(_mem) >= MEM_MAX and adm4 not in _mem:
        _mem.clear()
    _mem[adm4] = (now, result, ttl)


def parse(raw):
    d = raw["data"][0]
    lok = d.get("lokasi") or raw.get("lokasi") or {}
    slots = []
    for day in d["cuaca"]:
        for s in day:
            need = [s.get(k) for k in ("t", "hu", "tp", "tcc", "ws")]
            if any(v is None for v in need):
                continue
            local = s.get("local_datetime", "")
            hour = int(local[11:13]) if len(local) >= 13 else 12
            slots.append({
                "local": local[:16], "hour": hour, "is_day": 6 <= hour <= 18,
                "t": s["t"], "hu": s["hu"], "tp": s["tp"], "tcc": s["tcc"], "ws": s["ws"],
                "desc": s.get("weather_desc", "-"), "icon": s.get("image", ""),
            })
    place = ", ".join(x for x in (lok.get("desa"), lok.get("kecamatan"), lok.get("kotkab")) if x)
    return {"lokasi": place or "-", "slots": slots}


def _read(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def get_forecast(adm4):
    if not valid_adm4(adm4):
        raise ValueError(f"Kode adm4 tidak valid: {adm4!r}")
    now = time.time()
    if adm4 in _mem:
        ts, cached, ttl = _mem[adm4]
        if now - ts < ttl:
            return cached

    cache_dir = os.path.join(tempfile.gettempdir() if os.environ.get("VERCEL") else BASE, "data", "cache")
    cache_file = os.path.join(cache_dir, f"{adm4}.json")
    try:
        r = requests.get(API, params={"adm4": adm4}, timeout=8)
        r.raise_for_status()
        raw = r.json()
        result = parse(raw)
        if not result["slots"]:
            raise ValueError("data kosong")
        result["source"] = "live"
        try:
            os.makedirs(cache_dir, exist_ok=True)
            with open(cache_file, "w", encoding="utf-8") as f:
                json.dump(raw, f)
        except OSError:
            pass
        _remember(adm4, now, result, TTL)
        return result
    except Exception as e:
        err = str(e)[:120]
    for path, src in ((cache_file, "cache"), (os.path.join(BASE, "data", "sample.json"), "sample")):
        if os.path.exists(path):
            try:
                result = parse(_read(path))
                result["source"] = src
                result["note"] = f"API BMKG tidak terjangkau ({err}). Memakai data {src}."
                _remember(adm4, now, result, TTL_FALLBACK)
                return result
            except Exception:
                continue
    raise RuntimeError("Tidak ada data cuaca tersedia")
