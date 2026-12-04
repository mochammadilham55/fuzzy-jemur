const $ = (id) => document.getElementById(id);
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const cls = (l) => l.replace(" ", "");
const barColor = (s) => (s >= 65 ? "var(--ok)" : s >= 40 ? "var(--mid)" : "var(--bad)");
const NAMES = { hujan: "Hujan", kelembapan: "Lembap", awan: "Awan" };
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
  const rules = s.aturan_aktif.map((r) => `<div class="r">R${r.no} (α=${r.alpha}) → ${esc(r.maka)}<br><span class="muted">${esc(r.teks)}</span></div>`).join("");
  const mu = Object.entries(s.derajat).map(([v, d]) => `${NAMES[v]}: ` + Object.entries(d).filter(([, x]) => x > 0).map(([n, x]) => `${n} ${x}`).join(", ")).join(" | ");
  return `<div class="slot${isBest ? " best" : ""}">
    <button type="button" class="slot-head" aria-expanded="false" aria-controls="det-${i}">
      <span class="top"><span class="when">${esc(fmtTime(s.local))}${isBest ? '<span class="tag-best">Terbaik</span>' : ""}</span>
        <span class="badge ${cls(s.label)}">${esc(s.label)} · ${s.skor}</span></span>
      ${bar(s.skor, barColor(s.skor))}
      <span class="vals"><span>${esc(s.desc)}</span><span>RH ${s.hu}%</span><span>Hujan ${s.tp} mm</span><span>Awan ${s.tcc}%</span></span>
      <span class="more">Detail fuzzy</span>
    </button>
    <div class="det" id="det-${i}" hidden><div class="mu">Derajat keanggotaan: ${esc(mu)}</div>
      <div>Skor Mamdani (centroid): <b>${s.skor}</b></div>
      <div>Aturan aktif:</div>${rules}</div></div>`;
}

function bestHTML(best, jendela) {
  const jw = jendela.map((h) => `${String(h).padStart(2, "0")}:00`).join(" sampai ");
  return `<h2 id="best-h">Waktu jemur terbaik (${jw})</h2>
    <div class="when">${esc(fmtTime(best.local))}</div>
    <span class="badge ${cls(best.label)}">${esc(best.label)} · skor ${best.skor}</span>
    <p class="muted">${esc(best.desc)}, kelembapan ${best.hu}%, hujan ${best.tp} mm, awan ${best.tcc}%</p>`;
}

function namaHari(t) {
  const d = new Date(t + "T00:00");
  return d.toLocaleDateString("id-ID", { weekday: "long", day: "numeric", month: "long" });
}

function lamaHari(n) {
  const x = Math.max(0.5, Math.round(n * 2) / 2);
  const utuh = Math.floor(x);
  const kata = ["", "satu", "dua", "tiga", "empat"][utuh] || utuh;
  if (utuh === 0) return "setengah hari";
  return x > utuh ? `${kata} setengah hari` : `${kata} hari`;
}

function estimasiHTML(e) {
  const n = e.per_hari.length;
  const awal = namaHari(e.per_hari[0].tanggal);
  const akhir = namaHari(e.selesai || e.per_hari[n - 1].tanggal);
  const batas = e.status === "selesai" ? 100 : 99;
  const persen = (x) => Math.min(Math.floor((x / e.target_hari) * 100), batas);
  const total = persen(e.per_hari[n - 1].kumulatif);
  const hasil = {
    selesai: `<b>Gabah diperkirakan kering hari ${esc(namaHari(e.selesai || awal))}.</b>`,
    lanjut: `<b>Sampai ${esc(akhir)}, gabah diperkirakan belum kering.</b>
      Masih perlu dijemur sekitar <b>${esc(lamaHari(e.sisa_hari))} lagi</b> kalau cuacanya biasa.`,
    tunda: `<b>Sebaiknya jangan menjemur dulu.</b> Cuaca ${n === 1 ? "hari itu" : `${n} hari ke depan`} kurang baik.
      Tunggu cuaca membaik, atau pakai mesin pengering.`,
  }[e.status];
  let lalu = 0;
  const rows = e.per_hari.map((h) => {
    const kini = persen(h.kumulatif);
    const teks = kini > lalu ? `Kemajuan jemur naik dari ${lalu}% ke ${kini}%`
      : lalu >= 100 ? "Target jemur sudah tercapai" : `Hampir tidak ada kemajuan, tetap ${kini}%`;
    lalu = kini;
    return `<li><b>${esc(namaHari(h.tanggal))}</b><span>${teks}</span></li>`;
  }).join("");
  return `<h2 id="est-h">Perkiraan lama menjemur gabah</h2>
    <p class="inti">${hasil}</p>
    <p>Kalau mulai dijemur ${esc(awal)}, kemajuan jemurnya <b>${total}%</b> sampai ${esc(akhir)}.</p>
    ${bar(e.persen, e.status === "tunda" ? "var(--bad)" : barColor(e.persen))}
    <ul class="days">${rows}</ul>
    <p class="muted">100% berarti lama jemur sudah cukup, yaitu sekitar ${esc(lamaHari(e.target_hari))} saat cuaca biasa.
      Angka ini bukan kadar air. Sebelum gabah disimpan, pastikan kadar airnya paling tinggi ${esc(e.ka_target.split(" ")[0])}.</p>`;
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
  const q = `adm4=${encodeURIComponent(adm4)}`;
  $("status").className = "status";
  $("status").textContent = "Memuat prakiraan cuaca dan menghitung skor fuzzy…";
  $("go").disabled = true;
  try {
    const d = await getJSON("/api/forecast?" + q);
    if (id !== reqId) return;
    const best = d.slots.find((s) => s.local === d.best);
    $("status").innerHTML = `${esc(d.lokasi)} · <span class="src">${SUMBER[d.source]}</span>`;
    $("best").innerHTML = bestHTML(best, d.jendela);
    $("estimasi").innerHTML = estimasiHTML(d.estimasi);
    $("slots").innerHTML = d.slots.map((s, i) => slotHTML(s, i, d.best)).join("");
    $("hasil").hidden = false;
  } catch (e) {
    if (id === reqId) showError(e.message === "Failed to fetch" ? "Server aplikasi tidak bisa dihubungi. Pastikan app.py masih berjalan." : e.message);
  } finally {
    if (id === reqId) $("go").disabled = false;
  }
}

function isiDesa() {
  const kec = WILAYAH.find((k) => k.kode === $("kec").value);
  $("desa").disabled = !kec;
  $("desa").innerHTML = kec
    ? '<option value="">Pilih kelurahan</option>' + kec.desa.map((d) => `<option value="${esc(d.kode)}">${esc(d.nama)}</option>`).join("")
    : '<option value="">Pilih kecamatan dulu</option>';
}

async function loadWilayah() {
  try {
    WILAYAH = await getJSON("/api/wilayah");
  } catch (e) {
    $("status").textContent = "Daftar kecamatan gagal dimuat (" + e.message + "). Kode wilayah masih bisa diketik lewat \"Masukkan kode wilayah sendiri\".";
    $("manual").open = true;
    return;
  }
  $("kec").innerHTML = '<option value="">Pilih kecamatan</option>' + WILAYAH.map((k) => `<option value="${esc(k.kode)}">${esc(k.nama)}</option>`).join("");
  isiDesa();
  $("status").textContent = "Pilih kecamatan dan kelurahan untuk melihat perhitungan.";
}

function pindahKeHasil() {
  $("perhitungan").scrollIntoView({ block: "start" });
}

$("form").addEventListener("submit", (ev) => { ev.preventDefault(); loadForecast(); pindahKeHasil(); });
$("kec").addEventListener("change", isiDesa);
$("desa").addEventListener("change", () => {
  if (!$("desa").value) return;
  $("adm4").value = $("desa").value;
  loadForecast();
  pindahKeHasil();
});
$("toggle").addEventListener("click", () => {
  const buka = $("toggle").getAttribute("aria-expanded") !== "true";
  $("toggle").setAttribute("aria-expanded", String(buka));
  $("panel-isi").hidden = !buka;
});
$("slots").addEventListener("click", (ev) => {
  const head = ev.target.closest(".slot-head");
  if (!head) return;
  const open = head.getAttribute("aria-expanded") !== "true";
  head.setAttribute("aria-expanded", String(open));
  $(head.getAttribute("aria-controls")).hidden = !open;
  head.querySelector(".more").textContent = open ? "Tutup detail" : "Detail fuzzy";
});

const MENU = document.querySelectorAll(".nav nav a");
const pengamat = new IntersectionObserver((entri) => {
  entri.filter((e) => e.isIntersecting).forEach((e) => MENU.forEach((a) => {
    const cocok = a.getAttribute("href") === "#" + e.target.id;
    a.classList.toggle("aktif", cocok);
    if (cocok) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current");
  }));
}, { rootMargin: "-45% 0px -50% 0px" });
pengamat.observe($("beranda"));
pengamat.observe($("perhitungan"));

loadWilayah();
