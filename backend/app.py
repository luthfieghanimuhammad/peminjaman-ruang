from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # izinkan frontend (beda port/server) memanggil backend ini

# =====================================================================
# DATA (hardcoded, tanpa database - sesuai ketentuan tugas)
# Data akan kembali ke kondisi awal setiap server di-restart.
# =====================================================================
users = [
    {"id": 1, "nama": "Admin Kampus", "nim_nip": "ADM001", "email": "admin@telkomuniversity.ac.id",
     "peran": "admin", "password": "admin123"},
    {"id": 2, "nama": "Budi Santoso", "nim_nip": "103012400001", "email": "budi@student.telkomuniversity.ac.id",
     "peran": "mahasiswa", "password": "budi1234"},
    {"id": 3, "nama": "Siti Rahma", "nim_nip": "19850101", "email": "siti@telkomuniversity.ac.id",
     "peran": "dosen", "password": "siti1234"},
]

rooms = [
    {"id": 1, "nama": "Lab 3.1", "gedung": "Gedung A", "kapasitas": 30, "fasilitas": "Proyektor, AC, 30 PC"},
    {"id": 2, "nama": "R. 2.04", "gedung": "Gedung B", "kapasitas": 40, "fasilitas": "Proyektor, AC"},
    {"id": 3, "nama": "R. 1.02", "gedung": "Gedung B", "kapasitas": 30, "fasilitas": "Proyektor, AC"},
    {"id": 4, "nama": "Aula Utama", "gedung": "Gedung C", "kapasitas": 50, "fasilitas": "Sound system, Proyektor"},
]

bookings = [
    {"id": 1, "user_id": 2, "room_id": 1, "tanggal": "2026-11-24", "jam_mulai": "09:00", "jam_selesai": "11:00",
     "keperluan": "Rapat himpunan", "status": "Menunggu"},
    {"id": 2, "user_id": 2, "room_id": 2, "tanggal": "2026-11-26", "jam_mulai": "13:00", "jam_selesai": "15:00",
     "keperluan": "Kerja kelompok", "status": "Disetujui"},
    {"id": 3, "user_id": 3, "room_id": 4, "tanggal": "2026-11-30", "jam_mulai": "08:00", "jam_selesai": "12:00",
     "keperluan": "Seminar", "status": "Ditolak"},
]


# =====================================================================
# FUNGSI BANTUAN
# =====================================================================
def cari(data, item_id):
    """Cari satu item berdasarkan id. Kembalikan None kalau tidak ada."""
    return next((x for x in data if x["id"] == item_id), None)


def id_baru(data):
    return max((x["id"] for x in data), default=0) + 1


def user_publik(user):
    """Data user tanpa password, untuk dikirim ke frontend."""
    return {k: v for k, v in user.items() if k != "password"}


def booking_lengkap(b):
    """Booking + nama ruangan + nama peminjam (gabungan entitas Booking, Room, User)."""
    room = cari(rooms, b["room_id"])
    user = cari(users, b["user_id"])
    return {**b,
            "nama_ruangan": room["nama"] if room else "-",
            "nama_peminjam": user["nama"] if user else "-"}


def bentrok(room_id, tanggal, jam_mulai, jam_selesai, kecuali_id=None):
    """
    Cek apakah ruangan sudah dipakai di tanggal & jam yang bertabrakan.
    Dua jadwal bentrok kalau: mulai_baru < selesai_lama DAN selesai_baru > mulai_lama.
    Booking yang Ditolak tidak dihitung.
    """
    for b in bookings:
        if b["id"] == kecuali_id or b["status"] == "Ditolak":
            continue
        if b["room_id"] == room_id and b["tanggal"] == tanggal:
            if jam_mulai < b["jam_selesai"] and jam_selesai > b["jam_mulai"]:
                return True
    return False


def wajib_ada(body, fields):
    """Kembalikan daftar field yang kosong / tidak dikirim."""
    return [f for f in fields if not body.get(f)]


# =====================================================================
# AUTH: REGISTER & LOGIN
# =====================================================================
@app.route("/api/register", methods=["POST"])
def register():
    body = request.get_json() or {}
    kurang = wajib_ada(body, ["nama", "nim_nip", "email", "peran", "password"])
    if kurang:
        return jsonify({"message": f"Field wajib diisi: {', '.join(kurang)}"}), 400
    if body["peran"] not in ("mahasiswa", "dosen"):
        return jsonify({"message": "Peran harus mahasiswa atau dosen"}), 400
    if any(u["email"] == body["email"] or u["nim_nip"] == body["nim_nip"] for u in users):
        return jsonify({"message": "Email atau NIM/NIP sudah terdaftar"}), 409

    user = {"id": id_baru(users), "nama": body["nama"], "nim_nip": body["nim_nip"],
            "email": body["email"], "peran": body["peran"], "password": body["password"]}
    users.append(user)
    return jsonify({"message": "Registrasi berhasil", "user": user_publik(user)}), 201


@app.route("/api/login", methods=["POST"])
def login():
    body = request.get_json() or {}
    identitas = body.get("identitas", "")  # boleh NIM, NIP, atau email
    password = body.get("password", "")
    user = next((u for u in users
                 if (u["email"] == identitas or u["nim_nip"] == identitas) and u["password"] == password), None)
    if not user:
        return jsonify({"message": "NIM/NIP/email atau password salah"}), 401
    return jsonify({"message": "Login berhasil", "user": user_publik(user)})


# =====================================================================
# CRUD ROOM
# =====================================================================
@app.route("/api/rooms", methods=["GET"])
def get_rooms():
    q = request.args.get("q", "").lower()  # fitur search bar
    hasil = [r for r in rooms if q in r["nama"].lower() or q in r["gedung"].lower()]
    return jsonify(hasil)


@app.route("/api/rooms/<int:room_id>", methods=["GET"])
def get_room(room_id):
    room = cari(rooms, room_id)
    if not room:
        return jsonify({"message": "Ruangan tidak ditemukan"}), 404
    return jsonify(room)


@app.route("/api/rooms", methods=["POST"])
def create_room():
    body = request.get_json() or {}
    kurang = wajib_ada(body, ["nama", "gedung", "kapasitas"])
    if kurang:
        return jsonify({"message": f"Field wajib diisi: {', '.join(kurang)}"}), 400
    room = {"id": id_baru(rooms), "nama": body["nama"], "gedung": body["gedung"],
            "kapasitas": int(body["kapasitas"]), "fasilitas": body.get("fasilitas", "")}
    rooms.append(room)
    return jsonify({"message": "Ruangan ditambahkan", "room": room}), 201


@app.route("/api/rooms/<int:room_id>", methods=["PUT"])
def update_room(room_id):
    room = cari(rooms, room_id)
    if not room:
        return jsonify({"message": "Ruangan tidak ditemukan"}), 404
    body = request.get_json() or {}
    for f in ["nama", "gedung", "fasilitas"]:
        if f in body:
            room[f] = body[f]
    if "kapasitas" in body:
        room["kapasitas"] = int(body["kapasitas"])
    return jsonify({"message": "Ruangan diperbarui", "room": room})


@app.route("/api/rooms/<int:room_id>", methods=["DELETE"])
def delete_room(room_id):
    room = cari(rooms, room_id)
    if not room:
        return jsonify({"message": "Ruangan tidak ditemukan"}), 404
    rooms.remove(room)
    bookings[:] = [b for b in bookings if b["room_id"] != room_id]  # hapus booking ruangan ini juga
    return jsonify({"message": "Ruangan dihapus"})


# =====================================================================
# CRUD USER
# =====================================================================
@app.route("/api/users", methods=["GET"])
def get_users():
    return jsonify([user_publik(u) for u in users])


@app.route("/api/users/<int:user_id>", methods=["GET"])
def get_user(user_id):
    user = cari(users, user_id)
    if not user:
        return jsonify({"message": "Pengguna tidak ditemukan"}), 404
    return jsonify(user_publik(user))


@app.route("/api/users", methods=["POST"])
def create_user():
    body = request.get_json() or {}
    kurang = wajib_ada(body, ["nama", "nim_nip", "email", "peran", "password"])
    if kurang:
        return jsonify({"message": f"Field wajib diisi: {', '.join(kurang)}"}), 400
    if body["peran"] not in ("mahasiswa", "dosen", "admin"):
        return jsonify({"message": "Peran tidak valid"}), 400
    user = {"id": id_baru(users), "nama": body["nama"], "nim_nip": body["nim_nip"],
            "email": body["email"], "peran": body["peran"], "password": body["password"]}
    users.append(user)
    return jsonify({"message": "Pengguna ditambahkan", "user": user_publik(user)}), 201


@app.route("/api/users/<int:user_id>", methods=["PUT"])
def update_user(user_id):
    user = cari(users, user_id)
    if not user:
        return jsonify({"message": "Pengguna tidak ditemukan"}), 404
    body = request.get_json() or {}
    for f in ["nama", "nim_nip", "email", "peran", "password"]:
        if f in body:
            user[f] = body[f]
    return jsonify({"message": "Pengguna diperbarui", "user": user_publik(user)})


@app.route("/api/users/<int:user_id>", methods=["DELETE"])
def delete_user(user_id):
    user = cari(users, user_id)
    if not user:
        return jsonify({"message": "Pengguna tidak ditemukan"}), 404
    users.remove(user)
    bookings[:] = [b for b in bookings if b["user_id"] != user_id]
    return jsonify({"message": "Pengguna dihapus"})


# =====================================================================
# CRUD BOOKING (fitur yang melibatkan Booking + Room + User)
# =====================================================================
@app.route("/api/bookings", methods=["GET"])
def get_bookings():
    # Filter opsional: ?user_id=2 (riwayat satu pengguna) atau ?room_id=1 (riwayat satu ruangan)
    hasil = bookings
    if request.args.get("user_id"):
        hasil = [b for b in hasil if b["user_id"] == int(request.args["user_id"])]
    if request.args.get("room_id"):
        hasil = [b for b in hasil if b["room_id"] == int(request.args["room_id"])]
    hasil = sorted(hasil, key=lambda b: (b["tanggal"], b["jam_mulai"]))
    return jsonify([booking_lengkap(b) for b in hasil])


@app.route("/api/bookings/<int:booking_id>", methods=["GET"])
def get_booking(booking_id):
    b = cari(bookings, booking_id)
    if not b:
        return jsonify({"message": "Peminjaman tidak ditemukan"}), 404
    return jsonify(booking_lengkap(b))


@app.route("/api/bookings", methods=["POST"])
def create_booking():
    body = request.get_json() or {}
    kurang = wajib_ada(body, ["user_id", "room_id", "tanggal", "jam_mulai", "jam_selesai"])
    if kurang:
        return jsonify({"message": f"Field wajib diisi: {', '.join(kurang)}"}), 400

    user_id, room_id = int(body["user_id"]), int(body["room_id"])
    if not cari(users, user_id):
        return jsonify({"message": "Pengguna tidak ditemukan"}), 404
    if not cari(rooms, room_id):
        return jsonify({"message": "Ruangan tidak ditemukan"}), 404
    if body["jam_mulai"] >= body["jam_selesai"]:
        return jsonify({"message": "Jam selesai harus setelah jam mulai"}), 400
    if bentrok(room_id, body["tanggal"], body["jam_mulai"], body["jam_selesai"]):
        return jsonify({"message": "Jadwal bentrok: ruangan sudah dipinjam pada jam tersebut"}), 409

    booking = {"id": id_baru(bookings), "user_id": user_id, "room_id": room_id,
               "tanggal": body["tanggal"], "jam_mulai": body["jam_mulai"], "jam_selesai": body["jam_selesai"],
               "keperluan": body.get("keperluan", ""), "status": "Menunggu"}
    bookings.append(booking)
    return jsonify({"message": "Peminjaman diajukan", "booking": booking_lengkap(booking)}), 201


@app.route("/api/bookings/<int:booking_id>", methods=["PUT"])
def update_booking(booking_id):
    b = cari(bookings, booking_id)
    if not b:
        return jsonify({"message": "Peminjaman tidak ditemukan"}), 404
    body = request.get_json() or {}

    room_id = int(body.get("room_id", b["room_id"]))
    tanggal = body.get("tanggal", b["tanggal"])
    jam_mulai = body.get("jam_mulai", b["jam_mulai"])
    jam_selesai = body.get("jam_selesai", b["jam_selesai"])

    if not cari(rooms, room_id):
        return jsonify({"message": "Ruangan tidak ditemukan"}), 404
    if jam_mulai >= jam_selesai:
        return jsonify({"message": "Jam selesai harus setelah jam mulai"}), 400
    if bentrok(room_id, tanggal, jam_mulai, jam_selesai, kecuali_id=booking_id):
        return jsonify({"message": "Jadwal bentrok: ruangan sudah dipinjam pada jam tersebut"}), 409

    b.update({"room_id": room_id, "tanggal": tanggal, "jam_mulai": jam_mulai, "jam_selesai": jam_selesai,
              "keperluan": body.get("keperluan", b["keperluan"]), "status": "Menunggu"})
    return jsonify({"message": "Peminjaman diperbarui", "booking": booking_lengkap(b)})


@app.route("/api/bookings/<int:booking_id>", methods=["DELETE"])
def delete_booking(booking_id):
    b = cari(bookings, booking_id)
    if not b:
        return jsonify({"message": "Peminjaman tidak ditemukan"}), 404
    bookings.remove(b)
    return jsonify({"message": "Peminjaman dibatalkan"})


@app.route("/api/bookings/<int:booking_id>/status", methods=["PATCH"])
def ubah_status(booking_id):
    """Admin menyetujui / menolak peminjaman."""
    b = cari(bookings, booking_id)
    if not b:
        return jsonify({"message": "Peminjaman tidak ditemukan"}), 404
    status = (request.get_json() or {}).get("status")
    if status not in ("Disetujui", "Ditolak"):
        return jsonify({"message": "Status harus Disetujui atau Ditolak"}), 400
    b["status"] = status
    return jsonify({"message": f"Peminjaman {status.lower()}", "booking": booking_lengkap(b)})


# =====================================================================
# CEK KETERSEDIAAN & DASHBOARD
# =====================================================================
@app.route("/api/availability", methods=["GET"])
def availability():
    """Contoh: /api/availability?tanggal=2026-11-24&jam_mulai=09:00&jam_selesai=11:00"""
    tanggal = request.args.get("tanggal")
    jam_mulai = request.args.get("jam_mulai")
    jam_selesai = request.args.get("jam_selesai")
    if not (tanggal and jam_mulai and jam_selesai):
        return jsonify({"message": "Parameter tanggal, jam_mulai, jam_selesai wajib diisi"}), 400
    hasil = [{**r, "tersedia": not bentrok(r["id"], tanggal, jam_mulai, jam_selesai)} for r in rooms]
    return jsonify(hasil)


@app.route("/api/dashboard", methods=["GET"])
def dashboard():
    """Ringkasan untuk halaman Dashboard. Opsional: ?user_id=2&tanggal=2026-11-24"""
    tanggal = request.args.get("tanggal")
    user_id = request.args.get("user_id", type=int)
    milik = [b for b in bookings if user_id is None or b["user_id"] == user_id]
    return jsonify({
        "total_ruangan": len(rooms),
        "peminjaman_hari_ini": len([b for b in bookings if b["tanggal"] == tanggal]) if tanggal else 0,
        "menunggu_persetujuan": len([b for b in milik if b["status"] == "Menunggu"]),
        "peminjaman_mendatang": [booking_lengkap(b) for b in sorted(milik, key=lambda b: (b["tanggal"], b["jam_mulai"]))],
    })


@app.route("/")
def home():
    return jsonify({"message": "Backend Peminjaman Ruang Kampus berjalan"})


if __name__ == "__main__":
    # host 0.0.0.0 supaya nanti bisa diakses dari luar saat di-deploy ke EC2
    app.run(host="0.0.0.0", port=5000, debug=True)
