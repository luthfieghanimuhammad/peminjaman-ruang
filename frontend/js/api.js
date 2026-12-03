// Fungsi bantuan untuk komunikasi HTTP dengan backend
async function api(path, method = "GET", body = null) {
  const options = { method, headers: { "Content-Type": "application/json" } };
  if (body) options.body = JSON.stringify(body);

  let res;
  try {
    res = await fetch(API_URL + path, options);
  } catch (e) {
    throw new Error("Tidak bisa terhubung ke server. Pastikan backend sudah berjalan.");
  }
  const data = await res.json();
  if (!res.ok) throw new Error(data.message || "Terjadi kesalahan");
  return data;
}

// Simpan / ambil data user yang sedang login
function simpanUser(user, ingat) {
  const storage = ingat ? localStorage : sessionStorage;
  storage.setItem("user", JSON.stringify(user));
}

function ambilUser() {
  const data = localStorage.getItem("user") || sessionStorage.getItem("user");
  return data ? JSON.parse(data) : null;
}

function logout() {
  localStorage.removeItem("user");
  sessionStorage.removeItem("user");
  window.location.href = "login.html";
}

function tampilkanPesan(el, teks, jenis = "error") {
  el.textContent = teks;
  el.className = "alert alert-" + jenis;
}

// "2026-11-24" -> "24 Nov 2026"
function formatTanggal(iso) {
  const bulan = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"];
  const [y, m, d] = iso.split("-");
  return `${parseInt(d)} ${bulan[parseInt(m) - 1]} ${y}`;
}

function hariIni() {
  const t = new Date();
  const pad = (n) => String(n).padStart(2, "0");
  return `${t.getFullYear()}-${pad(t.getMonth() + 1)}-${pad(t.getDate())}`;
}

function badgeStatus(status) {
  const warna = { Menunggu: "badge-yellow", Disetujui: "badge-green", Ditolak: "badge-red" };
  return `<span class="badge ${warna[status] || ""}">${status}</span>`;
}
