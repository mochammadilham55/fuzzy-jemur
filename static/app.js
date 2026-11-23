const $ = (id) => document.getElementById(id);
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const cls = (l) => l.replace(" ", "");
const barColor = (s) => (s >= 65 ? "var(--ok)" : s >= 40 ? "var(--mid)" : "var(--bad)");
const NAMES = { t: "Suhu", hu: "Lembap", tp: "Hujan", tcc: "Awan", ws: "Angin" };
const ADM4_RE = /^\d{2}\.\d{2}\.\d{2}\.\d{4}$/;
const SUMBER = { live: "Data langsung BMKG", cache: "Data cache, BMKG tidak terjangkau", sample: "Data sampel, BMKG tidak terjangkau" };
let WILAYAH = [];
let reqId = 0;

async function getJSON(url) {
  const r = await fetch(url);
  if (!r.ok) throw new Error((await r.json().catch(() => ({}))).error || `server membalas ${r.status}`);
  return r.json();
}

function fmtTime(local) {
  const d = new Date(local.replace(" ", "T"));
  const hari = ["Min", "Sen", "Sel", "Rab", "Kam", "Jum", "Sab"][d.getDay()];
  return `${hari} ${local.slice(8, 10)}/${local.slice(5, 7)} · ${local.slice(11, 16)}`;
}

function bar(pct, color) {
  return `<span class="bar" aria-hidden="true"><i style="width:${pct}%;background:${color}"></i></span>`;
}

function slotHTML(s, i, best) {
  const isBest = s.local === best;
  const rules = s.rules.slice(0, 6).map((r) => `<div class="r">R${r.id} (α=${r.w}) → ${esc(r.out)}<br><span class="muted">${esc(r.text)}</span></div>`).join("");
  const mu = Object.entries(s.mu).map(([v, d]) => `${NAMES[v]}: ` + Object.entries(d).filter(([, x]) => x > 0).map(([n, x]) => `${n} ${x}`).join(", ")).join(" | ");
  return `<div class="slot${isBest ? " best" : ""}">
    <button type="button" class="slot-head" aria-expanded="false" aria-controls="det-${i}">
      <span class="top"><span class="when">${esc(fmtTime(s.local))}${isBest ? '<span class="tag-best">Terbaik</span>' : ""}</span>
        <span class="badge ${cls(s.label)}">${esc(s.label)} · ${s.skor}</span></span>
      ${bar(s.skor, barColor(s.skor))}
      <span class="vals"><span>${esc(s.desc)}</span><span>${s.t}°C</span><span>RH ${s.hu}%</span><span>Hujan ${s.tp} mm</span><span>Awan ${s.tcc}%</span><span>Angin ${s.ws} km/j</span></span>
      <span class="more">Detail fuzzy</span>
    </button>
    <div class="det" id="det-${i}" hidden><div class="mu">Derajat keanggotaan: ${esc(mu)}</div>
      <div>Skor Mamdani (centroid): <b>${s.skor}</b></div>
      <div>Aturan aktif (6 teratas):</div>${rules}</div></div>`;
}

function bestHTML(best, jendela) {
  const jw = jendela.map((h) => `${String(h).padStart(2, "0")}:00`).join(" sampai ");
  return `<h2 id="best-h">Waktu jemur terbaik (${jw})</h2>
    <div class="when">${esc(fmtTime(best.local))}</div>
    <span class="badge ${cls(best.label)}">${esc(best.label)} · skor ${best.skor}</span>
    <p class="muted">${esc(best.desc)}, ${best.t}°C, kelembapan ${best.hu}%, hujan ${best.tp} mm, awan ${best.tcc}%, angin ${best.ws} km/jam</p>`;
}

function estimasiHTML(e, nama) {
  const tgl = (t) => `${t.slice(8, 10)}/${t.slice(5, 7)}`;
  const hasil = {
    selesai: `Diperkirakan kering pada <b>${esc(tgl(e.selesai || ""))}</b>.`,
    lanjut: `Belum kering dalam 3 hari prakiraan. Sisa sekitar <b>${e.sisa_hari} hari lagi</b> bila cuaca sesudahnya normal.`,
    tunda: `<b>Cuaca 3 hari ke depan buruk untuk menjemur.</b> Tunda penjemuran sampai cuaca membaik, atau gunakan pengering buatan.`,
  }[e.status];
  const rows = e.per_hari.map((h) => `<div class="vals"><span>${esc(tgl(h.tanggal))}</span>
    <span>setara ${h.setara} hari tipikal</span><span>kumulatif ${h.kumulatif} dari ${e.target_hari} hari</span></div>`).join("");
  return `<h2 id="est-h">Estimasi lama penjemuran ${esc(nama)}</h2>
    <p>Pada cuaca tipikal, ${esc(nama.toLowerCase())} kering dalam sekitar ${e.target_hari} hari sampai kadar air ${esc(e.ka_target)}.
      Prakiraan 3 hari setara <b>${e.tercapai} hari tipikal</b> (${e.persen}%). ${hasil}</p>
    ${bar(e.persen, e.status === "tunda" ? "var(--bad)" : barColor(e.persen))}
    <div class="days">${rows}</div>`;
}

function showError(msg) {
  $("hasil").hidden = true;
  $("status").className = "status error";
  $("status").innerHTML = `<b>Prakiraan gagal dimuat.</b> ${esc(msg)}
    <br><button type="button" class="retry">Coba lagi</button>`;
  $("status").querySelector(".retry").addEventListener("click", loadForecast);
}

function validAdm4() {
  const ok = ADM4_RE.test($("adm4").value.trim());
  $("adm4").setAttribute("aria-invalid", String(!ok));
  $("adm4-err").hidden = ok;
  $("adm4-err").textContent = ok ? "" : "Format kode wilayah: 35.09.21.1002";
  return ok;
}

async function loadForecast() {
  if (!validAdm4()) { $("adm4").focus(); return; }
  const id = ++reqId;
  const adm4 = $("adm4").value.trim();
  const q = `adm4=${encodeURIComponent(adm4)}&komoditas=${$("kom").value}`;
  $("status").className = "status";
  $("status").textContent = "Memuat prakiraan cuaca dan menghitung skor fuzzy…";
  $("go").disabled = true;
  try {
    const d = await getJSON("/api/forecast?" + q);
    if (id !== reqId) return;
    const best = d.slots.find((s) => s.local === d.best);
    $("status").innerHTML = `${esc(d.lokasi)} · <span class="src">${SUMBER[d.source]}</span>`;
    $("best").innerHTML = bestHTML(best, d.jendela);
    $("estimasi").innerHTML = estimasiHTML(d.estimasi, d.profil.nama);
    $("slots").innerHTML = d.slots.map((s, i) => slotHTML(s, i, d.best)).join("");
    $("hasil").hidden = false;
  } catch (e) {
    if (id === reqId) showError(e.message === "Failed to fetch" ? "Server aplikasi tidak bisa dihubungi. Pastikan app.py masih berjalan." : e.message);
  } finally {
    if (id === reqId) $("go").disabled = false;
  }
}

function isiDesa(pilih) {
  const kec = WILAYAH.find((k) => k.kode === $("kec").value);
  const desa = kec ? kec.desa : [];
  $("desa").innerHTML = desa.map((d) => `<option value="${esc(d.kode)}">${esc(d.nama)}</option>`).join("");
  if (pilih && desa.some((d) => d.kode === pilih)) {
    $("desa").value = pilih;
  } else if (desa.length) {
    $("desa").value = desa[0].kode;
    $("adm4").value = desa[0].kode;
  }
}

async function loadWilayah() {
  try {
    WILAYAH = await getJSON("/api/wilayah");
  } catch (e) {
    $("status").textContent = "Daftar kecamatan gagal dimuat (" + e.message + "). Kode wilayah masih bisa diketik manual.";
    return;
  }
  $("kec").innerHTML = WILAYAH.map((k) => `<option value="${esc(k.kode)}">${esc(k.nama)}</option>`).join("");
  const adm4 = $("adm4").value.trim();
  const kec = WILAYAH.find((k) => adm4.startsWith(k.kode + "."));
  if (kec) {
    $("kec").value = kec.kode;
    isiDesa(adm4);
  } else {
    isiDesa(null);
    $("adm4").value = adm4;
  }
}

$("form").addEventListener("submit", (ev) => { ev.preventDefault(); loadForecast(); });
$("kom").addEventListener("change", loadForecast);
$("kec").addEventListener("change", () => { isiDesa(null); loadForecast(); });
$("desa").addEventListener("change", () => { $("adm4").value = $("desa").value; loadForecast(); });
$("slots").addEventListener("click", (ev) => {
  const head = ev.target.closest(".slot-head");
  if (!head) return;
  const open = head.getAttribute("aria-expanded") !== "true";
  head.setAttribute("aria-expanded", String(open));
  $(head.getAttribute("aria-controls")).hidden = !open;
  head.querySelector(".more").textContent = open ? "Tutup detail" : "Detail fuzzy";
});

(async () => { await loadWilayah(); loadForecast(); })();
