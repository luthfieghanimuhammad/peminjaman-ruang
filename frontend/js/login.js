// Kalau sudah login, langsung ke dashboard
if (ambilUser()) window.location.href = "dashboard.html";

const form = document.getElementById("loginForm");
const pesan = document.getElementById("pesan");

// Tampilkan pesan sukses setelah register
if (new URLSearchParams(location.search).get("registered")) {
  tampilkanPesan(pesan, "Registrasi berhasil, silakan login.", "success");
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  try {
    const hasil = await api("/login", "POST", {
      identitas: document.getElementById("identitas").value.trim(),
      password: document.getElementById("password").value,
    });
    simpanUser(hasil.user, document.getElementById("ingat").checked);
    window.location.href = "dashboard.html";
  } catch (err) {
    tampilkanPesan(pesan, err.message);
  }
});
