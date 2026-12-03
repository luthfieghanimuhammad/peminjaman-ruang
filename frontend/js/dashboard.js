// Wajib login dulu
const user = ambilUser();
if (!user) window.location.href = "login.html";

// ---------- Header & menu ----------
document.getElementById("namaUser").textContent = "Halo, " + user.nama.split(" ")[0];
document.getElementById("peranUser").textContent = user.peran.charAt(0).toUpperCase() + user.peran.slice(1);
document.getElementById("avatar").textContent = user.nama.charAt(0).toUpperCase();
if (user.peran !== "admin") document.getElementById("menuAdmin").style.display = "none";
document.getElementById("btnLogout").addEventListener("click", (e) => { e.preventDefault(); logout(); });

const pesan = document.getElementById("pesan");

// ---------- Ringkasan & tabel peminjaman ----------
async function muatDashboard() {
  // Admin melihat semua peminjaman, mahasiswa/dosen hanya miliknya sendiri
  const filter = user.peran === "admin" ? "" : `&user_id=${user.id}`;
  const data = await api(`/dashboard?tanggal=${hariIni()}${filter}`);

  document.getElementById("statTotal").textContent = data.total_ruangan;
  document.getElementById("statHariIni").textContent = data.peminjaman_hari_ini;
  document.getElementById("statMenunggu").textContent = data.menunggu_persetujuan;

  const tbody = document.getElementById("tabelPeminjaman");
  if (data.peminjaman_mendatang.length === 0) {
    tbody.innerHTML = `<tr><td colspan="6" class="kosong">Belum ada peminjaman.</td></tr>`;
    return;
  }
  tbody.innerHTML = data.peminjaman_mendatang.map((b, i) => `
    <tr>
      <td>${i + 1}</td>
      <td>${b.nama_ruangan}</td>
      <td>${formatTanggal(b.tanggal)}</td>
      <td>${b.jam_mulai} - ${b.jam_selesai}</td>
      <td>${badgeStatus(b.status)}</td>
      <td>${b.status === "Menunggu"
        ? `<button class="btn btn-danger btn-sm" onclick="batalkan(${b.id})">Batalkan</button>`
        : "-"}</td>
    </tr>`).join("");
}

// ---------- Ruangan tersedia (hari ini, 1 jam ke depan) ----------
async function muatRuangan() {
  const now = new Date();
  const jamMulai = String(now.getHours()).padStart(2, "0") + ":00";
  const jamSelesai = String(Math.min(now.getHours() + 1, 23)).padStart(2, "0") + ":59";
  const rooms = await api(`/availability?tanggal=${hariIni()}&jam_mulai=${jamMulai}&jam_selesai=${jamSelesai}`);

  document.getElementById("daftarRuangan").innerHTML = rooms.map((r) => `
    <div class="room-card">
      <div class="top">
        <h4>${r.nama}</h4>
        ${r.tersedia ? '<span class="badge badge-green">Tersedia</span>' : '<span class="badge badge-red">Terpakai</span>'}
      </div>
      <div class="meta"><span><span class="material-icons-round">groups</span> Kapasitas ${r.kapasitas}</span></div>
      <button class="btn btn-primary btn-block" onclick="bukaModal(${r.id})">Pinjam</button>
    </div>`).join("");
}

// ---------- Ajukan peminjaman (modal) ----------
const modal = document.getElementById("modal");
const formPinjam = document.getElementById("formPinjam");
const pesanModal = document.getElementById("pesanModal");

async function bukaModal(roomId = null) {
  const rooms = await api("/rooms");
  const select = document.getElementById("pilihRuangan");
  select.innerHTML = rooms.map((r) => `<option value="${r.id}">${r.nama} (kapasitas ${r.kapasitas})</option>`).join("");
  if (roomId) select.value = roomId;
  document.getElementById("tanggal").value = hariIni();
  document.getElementById("tanggal").min = hariIni();
  pesanModal.className = "alert hidden";
  modal.classList.add("show");
}

function tutupModal() {
  modal.classList.remove("show");
  formPinjam.reset();
}

formPinjam.addEventListener("submit", async (e) => {
  e.preventDefault();
  try {
    await api("/bookings", "POST", {
      user_id: user.id,
      room_id: parseInt(document.getElementById("pilihRuangan").value),
      tanggal: document.getElementById("tanggal").value,
      jam_mulai: document.getElementById("jamMulai").value,
      jam_selesai: document.getElementById("jamSelesai").value,
      keperluan: document.getElementById("keperluan").value.trim(),
    });
    tutupModal();
    tampilkanPesan(pesan, "Peminjaman berhasil diajukan, menunggu persetujuan admin.", "success");
    refresh();
  } catch (err) {
    tampilkanPesan(pesanModal, err.message); // contoh: "Jadwal bentrok..."
  }
});

// ---------- Batalkan peminjaman ----------
async function batalkan(id) {
  if (!confirm("Yakin ingin membatalkan peminjaman ini?")) return;
  try {
    await api(`/bookings/${id}`, "DELETE");
    tampilkanPesan(pesan, "Peminjaman dibatalkan.", "success");
    refresh();
  } catch (err) {
    tampilkanPesan(pesan, err.message);
  }
}

function refresh() {
  muatDashboard().catch((err) => tampilkanPesan(pesan, err.message));
  muatRuangan().catch((err) => tampilkanPesan(pesan, err.message));
}

refresh();
