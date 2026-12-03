# Peminjaman Ruang Kampus

Aplikasi web peminjaman ruang kelas, laboratorium, dan ruang rapat kampus.
Tugas Komputasi Awan dan Terdistribusi (CAK3EAB3) - Kelompok Bismillah A, IF-48-03.

## Struktur
- `backend/` - REST API Flask (Python), data JSON/dict tanpa database
- `frontend/` - HTML, CSS, JavaScript statis, berkomunikasi dengan backend lewat HTTP

## Entitas
User, Room, Booking (masing-masing mendukung CRUD)

## Cara menjalankan
Backend:
```
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
Backend berjalan di http://localhost:5000

Frontend (terminal lain):
```
cd frontend
python -m http.server 8000
```
Buka http://localhost:8000/login.html

## Akun demo
- Mahasiswa: 103012400001 / budi1234
- Admin: ADM001 / admin123