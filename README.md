# 🕌 Ma'had Tahfizhul Qur'an Tarbiyah Sunnah — School Management System

Sistem manajemen sekolah berbasis web yang komprehensif, dibangun dengan Python, Streamlit, Pandas, dan SQLite.

---

## 🚀 Cara Menjalankan

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Jalankan Aplikasi
```bash
streamlit run app.py
```

### 3. Buka Browser
Aplikasi akan terbuka otomatis di `http://localhost:8501`

---

## 🔑 Akun Demo

| Role | Username | Password | Keterangan |
|------|----------|----------|------------|
| Super Admin | `admin` | `admin123` | Akses penuh ke semua fitur |
| Petugas Piket | `piket01` | `piket123` | Verifikasi kehadiran guru |
| Pengajar Diniyah | `ustadzah_rina` | `rina123` | Jurnal, absensi, nilai |
| Pengajar Diniyah | `ustadz_hasan` | `hasan123` | Jurnal, absensi, nilai |
| Halaqah Tahfizh | `ustadz_tahfizh` | `tahfizh123` | Evaluasi tahfizh/tahsin |
| Wali Kelas 7A | `walikelas_7a` | `wali123` | Catatan santri kelas 7A |
| Wali Kelas 7B | `walikelas_7b` | `wali456` | Catatan santri kelas 7B |
| Wali Santri | `2024001` | `wali001` | Portal orang tua santri |

---

## 📁 Struktur File

```
mahad_app/
├── app.py              # Entry point, routing, CSS
├── database.py         # Schema SQLite, seed data, query helpers
├── auth.py             # Login, logout, navbar
├── components.py       # Reusable UI components
├── dashboards.py       # 6 role dashboards
├── requirements.txt    # Python dependencies
└── mahad.db            # Database SQLite (auto-generated)
```

---

## 🏗️ Arsitektur Sistem

### Database (SQLite)
- **Users** — Pengguna sistem semua role
- **Students** — Data santri (NIS, kelas, status Tahsin/Tahfizh)
- **Diniyah_Journal** — Jurnal mengajar harian pengajar
- **Attendance_Student** — Absensi santri
- **Piket_Log** — Log kehadiran guru oleh piket
- **Tahfizh_Record** — Evaluasi hafalan/tahsin
- **Grades** — Nilai akademik (Tugas/PTS/PAS/PAT)
- **Homeroom_Notes** — Catatan Wali Kelas
- **Announcements** — Pengumuman global

### Role-Based Access Control (RBAC)
- **A. Super Admin** — CRUD semua data, pengumuman, ekspor CSV/Excel
- **B. Petugas Piket** — Verifikasi kehadiran guru, backup absensi santri
- **C. Pengajar Diniyah** — Jurnal, absensi, nilai dengan check-in/out otomatis
- **D. Halaqah Tahfizh** — Evaluasi tahfizh (numerik) & tahsin (kualitatif)
- **E. Wali Kelas** — Catatan perkembangan santri di kelas mereka saja
- **F. Wali Santri** — Portal orang tua: nilai, kehadiran, hafalan, rapor digital

---

## ✨ Fitur Utama

1. **Auto-seed database** — Data dummy lengkap saat pertama kali dijalankan
2. **Rapor Digital** — Wali Santri dapat mencetak rapor dalam format siap cetak
3. **Tracking Tahfizh** — Kalkulasi otomatis delta perkembangan hafalan bulanan
4. **Backup Piket** — Jika guru absen, piket dapat input absensi santri
5. **Tugas Guru Absen** — Ditampilkan ke piket dan wali santri secara otomatis
6. **Ekspor Data** — Admin dapat export semua tabel ke CSV/Excel
7. **Desain Responsif** — UI modern dengan tema hijau islami yang elegan
