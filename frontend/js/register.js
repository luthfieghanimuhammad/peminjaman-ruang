const form = document.getElementById("registerForm");
const pesan = document.getElementById("pesan");

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const password = document.getElementById("password").value;
  const konfirmasi = document.getElementById("konfirmasi").value;

  if (password.length < 8) return tampilkanPesan(pesan, "Password minimal 8 karakter.");
  if (password !== konfirmasi) return tampilkanPesan(pesan, "Konfirmasi password tidak sama.");

  try {
    await api("/register", "POST", {
      nama: document.getElementById("nama").value.trim(),
      nim_nip: document.getElementById("nim").value.trim(),
      email: document.getElementById("email").value.trim(),
      peran: document.getElementById("peran").value,
      password: password,
    });
    window.location.href = "login.html?registered=1";
  } catch (err) {
    tampilkanPesan(pesan, err.message);
  }
});
