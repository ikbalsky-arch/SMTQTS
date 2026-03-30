"""
database.py — SQLite schema, initialization, and helper queries
"""

import sqlite3
import hashlib
from datetime import date, datetime, timedelta
import random

DB_PATH = "mahad.db"


def get_conn():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def hash_password(pw: str) -> str:
    return hashlib.sha256(pw.encode()).hexdigest()


# ─────────────────────────────────────────────────────────────────────────────
# SCHEMA
# ─────────────────────────────────────────────────────────────────────────────
SCHEMA = """
CREATE TABLE IF NOT EXISTS Users (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    username       TEXT    UNIQUE NOT NULL,
    password       TEXT    NOT NULL,
    role           TEXT    NOT NULL,   -- super_admin | piket | pengajar | tahfizh | wali_kelas | wali_santri
    name           TEXT    NOT NULL,
    assigned_class TEXT                -- for wali_kelas
);

CREATE TABLE IF NOT EXISTS Students (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    NIS                 TEXT    UNIQUE NOT NULL,
    name                TEXT    NOT NULL,
    class               TEXT    NOT NULL,
    status              TEXT    DEFAULT 'Tahsin',   -- Tahsin | Tahfizh
    total_juz_achieved  REAL    DEFAULT 0
);

CREATE TABLE IF NOT EXISTS Diniyah_Journal (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    date            TEXT    NOT NULL,
    teacher_id      INTEGER NOT NULL REFERENCES Users(id),
    mapel           TEXT    NOT NULL,
    class           TEXT    NOT NULL,
    status          TEXT    NOT NULL,  -- Hadir | Absen
    check_in        TEXT,
    check_out       TEXT,
    journal_text    TEXT,
    absence_reason  TEXT,
    assignment_task TEXT
);

CREATE TABLE IF NOT EXISTS Attendance_Student (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    date        TEXT    NOT NULL,
    student_id  INTEGER NOT NULL REFERENCES Students(id),
    status      TEXT    NOT NULL,   -- Hadir | Sakit | Izin | Alfa
    logged_by   INTEGER NOT NULL REFERENCES Users(id),
    notes       TEXT
);

CREATE TABLE IF NOT EXISTS Piket_Log (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    date        TEXT    NOT NULL,
    teacher_id  INTEGER NOT NULL REFERENCES Users(id),
    status      TEXT    NOT NULL,   -- On-Time | Late | Absent-Reason | Absent-NoReason
    reason      TEXT,
    verified_by INTEGER REFERENCES Users(id)
);

CREATE TABLE IF NOT EXISTS Tahfizh_Record (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    date                TEXT    NOT NULL,
    student_id          INTEGER NOT NULL REFERENCES Students(id),
    teacher_id          INTEGER NOT NULL REFERENCES Users(id),
    exam_type           TEXT    NOT NULL,  -- Bulanan | Tengah Semester
    current_juz         REAL    DEFAULT 0,
    tajwid_score        REAL    DEFAULT 0,
    hafalan_score       REAL    DEFAULT 0,
    qualitative_status  TEXT,
    nasihat_ustadz      TEXT
);

CREATE TABLE IF NOT EXISTS Grades (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id  INTEGER NOT NULL REFERENCES Students(id),
    teacher_id  INTEGER NOT NULL REFERENCES Users(id),
    mapel       TEXT    NOT NULL,
    grade_type  TEXT    NOT NULL,   -- Tugas | PTS | PAS | PAT
    score       REAL    NOT NULL,
    date        TEXT    NOT NULL
);

CREATE TABLE IF NOT EXISTS Homeroom_Notes (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    date        TEXT    NOT NULL,
    student_id  INTEGER NOT NULL REFERENCES Students(id),
    teacher_id  INTEGER NOT NULL REFERENCES Users(id),
    note_text   TEXT    NOT NULL
);

CREATE TABLE IF NOT EXISTS Announcements (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    date        TEXT    NOT NULL,
    title       TEXT    NOT NULL,
    content     TEXT    NOT NULL,
    posted_by   INTEGER NOT NULL REFERENCES Users(id)
);
"""


# ─────────────────────────────────────────────────────────────────────────────
# INIT + SEED
# ─────────────────────────────────────────────────────────────────────────────
def init_db():
    conn = get_conn()
    for stmt in SCHEMA.strip().split(";"):
        s = stmt.strip()
        if s:
            conn.execute(s)
    conn.commit()

    # Only seed if Users table is empty
    row = conn.execute("SELECT COUNT(*) FROM Users").fetchone()[0]
    if row == 0:
        _seed(conn)
    conn.close()


def _seed(conn):
    today = date.today().isoformat()

    # ── Users ──
    users = [
        ("admin",       hash_password("admin123"),      "super_admin",  "Super Admin",                None),
        ("piket01",     hash_password("piket123"),      "piket",        "Ust. Fajar Sidiq",           None),
        ("ustadzah_rina",hash_password("rina123"),      "pengajar",     "Ustadzah Rina Wulandari",    None),
        ("ustadz_hasan", hash_password("hasan123"),     "pengajar",     "Ustadz Hasan Al-Banna",      None),
        ("ustadz_tahfizh",hash_password("tahfizh123"),  "tahfizh",      "Ustadz Malik Ibrahim",       None),
        ("walikelas_7a", hash_password("wali123"),      "wali_kelas",   "Ustadzah Siti Aminah",       "7A"),
        ("walikelas_7b", hash_password("wali456"),      "wali_kelas",   "Ustadz Ahmad Fauzi",         "7B"),
    ]
    conn.executemany(
        "INSERT INTO Users (username,password,role,name,assigned_class) VALUES (?,?,?,?,?)",
        users
    )

    # ── Students ──
    students_raw = [
        ("2024001", "Muhammad Zaid Al-Faruqi",    "7A", "Tahfizh", 3.5),
        ("2024002", "Ahmad Naufal Hakim",          "7A", "Tahfizh", 2.0),
        ("2024003", "Ismail Abdurrahman",          "7A", "Tahsin",  0.0),
        ("2024004", "Yahya Fathurrohman",          "7B", "Tahfizh", 5.0),
        ("2024005", "Ibrahim Sholahuddin",         "7B", "Tahsin",  0.0),
        ("2024006", "Umar Farhan Ghifari",         "7B", "Tahfizh", 1.5),
        ("2024007", "Ali Hassan Al-Qudsi",         "7A", "Tahfizh", 4.0),
        ("2024008", "Hasan Mujtaba Ridwan",        "7A", "Tahsin",  0.0),
    ]
    conn.executemany(
        "INSERT INTO Students (NIS,name,class,status,total_juz_achieved) VALUES (?,?,?,?,?)",
        students_raw
    )

    # ── Parent (Wali Santri) logins — NIS as username ──
    parent_users = [
        ("2024001", hash_password("wali001"), "wali_santri", "Wali Zaid Al-Faruqi",    None),
        ("2024002", hash_password("wali002"), "wali_santri", "Wali Ahmad Naufal",       None),
        ("2024003", hash_password("wali003"), "wali_santri", "Wali Ismail",             None),
        ("2024004", hash_password("wali004"), "wali_santri", "Wali Yahya Fathurrohman", None),
    ]
    conn.executemany(
        "INSERT INTO Users (username,password,role,name,assigned_class) VALUES (?,?,?,?,?)",
        parent_users
    )
    conn.commit()

    # Get IDs
    admin_id    = conn.execute("SELECT id FROM Users WHERE username='admin'").fetchone()[0]
    rina_id     = conn.execute("SELECT id FROM Users WHERE username='ustadzah_rina'").fetchone()[0]
    hasan_id    = conn.execute("SELECT id FROM Users WHERE username='ustadz_hasan'").fetchone()[0]
    tahfizh_id  = conn.execute("SELECT id FROM Users WHERE username='ustadz_tahfizh'").fetchone()[0]
    piket_id    = conn.execute("SELECT id FROM Users WHERE username='piket01'").fetchone()[0]
    wk7a_id     = conn.execute("SELECT id FROM Users WHERE username='walikelas_7a'").fetchone()[0]
    wk7b_id     = conn.execute("SELECT id FROM Users WHERE username='walikelas_7b'").fetchone()[0]

    students    = conn.execute("SELECT id,class,status,total_juz_achieved FROM Students").fetchall()

    # ── Announcements ──
    announcements = [
        (today,                    "Selamat Datang di Portal Ma'had",
         "Assalamu'alaikum warahmatullahi wabarakatuh. Selamat datang di portal resmi Ma'had Tahfizhul Qur'an Tarbiyah Sunnah. Semoga portal ini memudahkan komunikasi antara pihak ma'had dan wali santri.", admin_id),
        ((date.today() - timedelta(days=3)).isoformat(),
         "Jadwal Ujian Tengah Semester",
         "Ujian Tengah Semester (UTS) akan dilaksanakan pada tanggal 15-20 bulan ini. Santri diwajibkan hadir tepat waktu dan membawa alat tulis lengkap. Dilarang membawa alat komunikasi ke ruang ujian.", admin_id),
        ((date.today() - timedelta(days=7)).isoformat(),
         "Kunjungan Keluarga (Visitasi)",
         "Jadwal kunjungan keluarga bulan ini adalah setiap Ahad pukul 08.00-12.00. Keluarga diharapkan melapor kepada petugas piket sebelum menemui santri.", admin_id),
    ]
    conn.executemany(
        "INSERT INTO Announcements (date,title,content,posted_by) VALUES (?,?,?,?)",
        announcements
    )

    # ── Diniyah Journal (last 7 days) ──
    mapel_rina  = [("Fiqih", "7A"), ("Nahwu", "7A")]
    mapel_hasan = [("Aqidah", "7B"), ("Hadits", "7B")]

    for i in range(7):
        d = (date.today() - timedelta(days=i)).isoformat()
        for mapel, cls in mapel_rina:
            status = "Hadir" if random.random() > 0.2 else "Absen"
            ci = f"07:{random.randint(25,45):02d}" if status == "Hadir" else None
            co = f"08:{random.randint(50,59):02d}" if status == "Hadir" else None
            jr = f"Pada pertemuan ini membahas materi {mapel} bab ke-{random.randint(1,10)}." if status == "Hadir" else None
            ar = "Sakit" if status == "Absen" else None
            at = "Kerjakan LKS halaman 20-25 dan dikumpulkan besok." if status == "Absen" else None
            conn.execute(
                "INSERT INTO Diniyah_Journal (date,teacher_id,mapel,class,status,check_in,check_out,journal_text,absence_reason,assignment_task) VALUES (?,?,?,?,?,?,?,?,?,?)",
                (d, rina_id, mapel, cls, status, ci, co, jr, ar, at)
            )
        for mapel, cls in mapel_hasan:
            conn.execute(
                "INSERT INTO Diniyah_Journal (date,teacher_id,mapel,class,status,check_in,check_out,journal_text,absence_reason,assignment_task) VALUES (?,?,?,?,?,?,?,?,?,?)",
                (d, hasan_id, mapel, cls, "Hadir", f"07:{random.randint(25,45):02d}", f"08:{random.randint(50,59):02d}",
                 f"Pembelajaran {mapel} berlangsung kondusif.", None, None)
            )

    # ── Piket Log (last 7 days) ──
    statuses = ["On-Time", "On-Time", "On-Time", "Late", "Absent-Reason"]
    for i in range(7):
        d = (date.today() - timedelta(days=i)).isoformat()
        for uid in [rina_id, hasan_id]:
            st_val = random.choice(statuses)
            reason = "Terlambat karena kemacetan." if st_val == "Late" else ("Sakit demam." if st_val == "Absent-Reason" else None)
            conn.execute(
                "INSERT INTO Piket_Log (date,teacher_id,status,reason,verified_by) VALUES (?,?,?,?,?)",
                (d, uid, st_val, reason, piket_id)
            )

    # ── Student Attendance (last 14 days) ──
    att_statuses = ["Hadir", "Hadir", "Hadir", "Hadir", "Sakit", "Izin", "Alfa"]
    for i in range(14):
        d = (date.today() - timedelta(days=i)).isoformat()
        for s in students:
            st_val = random.choice(att_statuses)
            conn.execute(
                "INSERT INTO Attendance_Student (date,student_id,status,logged_by) VALUES (?,?,?,?)",
                (d, s["id"], st_val, rina_id)
            )

    # ── Tahfizh Records (last 3 months) ──
    for s in students:
        if s["status"] == "Tahfizh":
            for month_back in range(3):
                rec_date = (date.today() - timedelta(days=30 * month_back)).isoformat()
                juz = max(0.5, s["total_juz_achieved"] - month_back * 0.5)
                conn.execute(
                    "INSERT INTO Tahfizh_Record (date,student_id,teacher_id,exam_type,current_juz,tajwid_score,hafalan_score,qualitative_status,nasihat_ustadz) VALUES (?,?,?,?,?,?,?,?,?)",
                    (rec_date, s["id"], tahfizh_id, "Bulanan",
                     round(juz, 1),
                     round(random.uniform(72, 96), 1),
                     round(random.uniform(70, 95), 1),
                     None,
                     "Semangat terus dalam menghafal, jaga wudhu dan tilawah malam hari.")
                )
        else:
            conn.execute(
                "INSERT INTO Tahfizh_Record (date,student_id,teacher_id,exam_type,current_juz,tajwid_score,hafalan_score,qualitative_status,nasihat_ustadz) VALUES (?,?,?,?,?,?,?,?,?)",
                (today, s["id"], tahfizh_id, "Bulanan",
                 0, 0, 0,
                 "Perlu perbaikan Makhorijul Huruf pada huruf ع dan غ. Progress cukup baik.",
                 "Terus latihan setiap hari, jangan putus asa dalam belajar tajwid.")
            )

    # ── Grades ──
    mapel_list = ["Fiqih", "Aqidah", "Nahwu", "Hadits", "Bahasa Arab"]
    grade_types = ["Tugas", "PTS", "PAS"]
    for s in students:
        teacher = rina_id if s["class"] == "7A" else hasan_id
        for mapel in mapel_list:
            for gt in grade_types:
                score = round(random.uniform(65, 98), 1)
                conn.execute(
                    "INSERT INTO Grades (student_id,teacher_id,mapel,grade_type,score,date) VALUES (?,?,?,?,?,?)",
                    (s["id"], teacher, mapel, gt, score, today)
                )

    # ── Homeroom Notes ──
    notes_7a = [
        "Zaid menunjukkan perkembangan yang sangat baik dalam kedisiplinan. Pertahankan!",
        "Ahmad perlu lebih aktif dalam kegiatan asrama. Cenderung menyendiri.",
        "Ismail sangat rajin beribadah sunnah, jadikan teladan untuk rekan-rekannya.",
    ]
    notes_7b = [
        "Yahya memiliki hafalan yang kuat, namun perlu menjaga akhlak di asrama.",
        "Ibrahim masih memerlukan bimbingan intensif dalam penyesuaian lingkungan baru.",
    ]
    students_7a = conn.execute("SELECT id FROM Students WHERE class='7A'").fetchall()
    students_7b = conn.execute("SELECT id FROM Students WHERE class='7B'").fetchall()

    for i, s in enumerate(students_7a):
        note = notes_7a[i % len(notes_7a)]
        conn.execute(
            "INSERT INTO Homeroom_Notes (date,student_id,teacher_id,note_text) VALUES (?,?,?,?)",
            (today, s["id"], wk7a_id, note)
        )
    for i, s in enumerate(students_7b):
        note = notes_7b[i % len(notes_7b)]
        conn.execute(
            "INSERT INTO Homeroom_Notes (date,student_id,teacher_id,note_text) VALUES (?,?,?,?)",
            (today, s["id"], wk7b_id, note)
        )

    conn.commit()


# ─────────────────────────────────────────────────────────────────────────────
# QUERY HELPERS
# ─────────────────────────────────────────────────────────────────────────────

def get_user_by_credentials(username: str, password: str):
    conn = get_conn()
    row = conn.execute(
        "SELECT * FROM Users WHERE username=? AND password=?",
        (username, hash_password(password))
    ).fetchone()
    conn.close()
    return row


def get_all_students(class_filter=None):
    conn = get_conn()
    if class_filter:
        rows = conn.execute("SELECT * FROM Students WHERE class=? ORDER BY name", (class_filter,)).fetchall()
    else:
        rows = conn.execute("SELECT * FROM Students ORDER BY class, name").fetchall()
    conn.close()
    return rows


def get_student_by_nis(nis: str):
    conn = get_conn()
    row = conn.execute("SELECT * FROM Students WHERE NIS=?", (nis,)).fetchone()
    conn.close()
    return row


def get_all_users(role=None):
    conn = get_conn()
    if role:
        rows = conn.execute("SELECT * FROM Users WHERE role=? ORDER BY name", (role,)).fetchall()
    else:
        rows = conn.execute("SELECT * FROM Users ORDER BY role,name").fetchall()
    conn.close()
    return rows


def get_announcements(limit=10):
    conn = get_conn()
    rows = conn.execute(
        """SELECT a.*, u.name as poster_name FROM Announcements a
           JOIN Users u ON a.posted_by = u.id
           ORDER BY a.date DESC LIMIT ?""", (limit,)
    ).fetchall()
    conn.close()
    return rows


def get_diniyah_journal(date_filter=None, teacher_id=None):
    conn = get_conn()
    q = """SELECT j.*, u.name as teacher_name FROM Diniyah_Journal j
           JOIN Users u ON j.teacher_id = u.id WHERE 1=1"""
    params = []
    if date_filter:
        q += " AND j.date=?"; params.append(date_filter)
    if teacher_id:
        q += " AND j.teacher_id=?"; params.append(teacher_id)
    q += " ORDER BY j.date DESC"
    rows = conn.execute(q, params).fetchall()
    conn.close()
    return rows


def get_student_attendance(student_id=None, date_filter=None, days=30):
    conn = get_conn()
    since = (date.today() - timedelta(days=days)).isoformat()
    if student_id:
        rows = conn.execute(
            "SELECT * FROM Attendance_Student WHERE student_id=? AND date>=? ORDER BY date DESC",
            (student_id, since)
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT a.*, s.name as student_name FROM Attendance_Student a JOIN Students s ON a.student_id=s.id WHERE a.date>=? ORDER BY a.date DESC",
            (since,)
        ).fetchall()
    conn.close()
    return rows


def get_tahfizh_records(student_id: int, limit=10):
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM Tahfizh_Record WHERE student_id=? ORDER BY date DESC LIMIT ?",
        (student_id, limit)
    ).fetchall()
    conn.close()
    return rows


def get_grades(student_id: int):
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM Grades WHERE student_id=? ORDER BY mapel, grade_type",
        (student_id,)
    ).fetchall()
    conn.close()
    return rows


def get_homeroom_notes(student_id: int):
    conn = get_conn()
    rows = conn.execute(
        """SELECT h.*, u.name as teacher_name FROM Homeroom_Notes h
           JOIN Users u ON h.teacher_id=u.id
           WHERE h.student_id=? ORDER BY h.date DESC""",
        (student_id,)
    ).fetchall()
    conn.close()
    return rows


def get_piket_log(date_filter=None):
    conn = get_conn()
    q = """SELECT p.*, u.name as teacher_name FROM Piket_Log p
           JOIN Users u ON p.teacher_id=u.id WHERE 1=1"""
    params = []
    if date_filter:
        q += " AND p.date=?"; params.append(date_filter)
    q += " ORDER BY p.date DESC"
    rows = conn.execute(q, params).fetchall()
    conn.close()
    return rows


def get_absent_teacher_tasks(date_filter: str, class_filter=None):
    """Return assignment tasks from absent teachers for a given date."""
    conn = get_conn()
    q = """SELECT j.*, u.name as teacher_name FROM Diniyah_Journal j
           JOIN Users u ON j.teacher_id=u.id
           WHERE j.date=? AND j.status='Absen' AND j.assignment_task IS NOT NULL"""
    params = [date_filter]
    if class_filter:
        q += " AND j.class=?"; params.append(class_filter)
    rows = conn.execute(q, params).fetchall()
    conn.close()
    return rows


# ─── INSERT / UPDATE helpers ─────────────────────────────────────────────────

def insert_announcement(title, content, posted_by):
    conn = get_conn()
    conn.execute(
        "INSERT INTO Announcements (date,title,content,posted_by) VALUES (?,?,?,?)",
        (date.today().isoformat(), title, content, posted_by)
    )
    conn.commit(); conn.close()


def insert_diniyah_journal(teacher_id, mapel, cls, status,
                            check_in=None, check_out=None,
                            journal_text=None, absence_reason=None, assignment_task=None):
    conn = get_conn()
    conn.execute(
        """INSERT INTO Diniyah_Journal
           (date,teacher_id,mapel,class,status,check_in,check_out,journal_text,absence_reason,assignment_task)
           VALUES (?,?,?,?,?,?,?,?,?,?)""",
        (date.today().isoformat(), teacher_id, mapel, cls, status,
         check_in, check_out, journal_text, absence_reason, assignment_task)
    )
    conn.commit(); conn.close()


def insert_student_attendance(student_id, status, logged_by, notes=None):
    conn = get_conn()
    conn.execute(
        "INSERT INTO Attendance_Student (date,student_id,status,logged_by,notes) VALUES (?,?,?,?,?)",
        (date.today().isoformat(), student_id, status, logged_by, notes)
    )
    conn.commit(); conn.close()


def insert_piket_log(teacher_id, status, reason, verified_by):
    conn = get_conn()
    conn.execute(
        "INSERT INTO Piket_Log (date,teacher_id,status,reason,verified_by) VALUES (?,?,?,?,?)",
        (date.today().isoformat(), teacher_id, status, reason, verified_by)
    )
    conn.commit(); conn.close()


def insert_tahfizh_record(student_id, teacher_id, exam_type, current_juz,
                           tajwid_score, hafalan_score, qualitative_status, nasihat_ustadz):
    conn = get_conn()
    # Update student's total_juz_achieved
    conn.execute(
        "UPDATE Students SET total_juz_achieved=? WHERE id=?",
        (current_juz, student_id)
    )
    conn.execute(
        """INSERT INTO Tahfizh_Record
           (date,student_id,teacher_id,exam_type,current_juz,tajwid_score,hafalan_score,qualitative_status,nasihat_ustadz)
           VALUES (?,?,?,?,?,?,?,?,?)""",
        (date.today().isoformat(), student_id, teacher_id, exam_type,
         current_juz, tajwid_score, hafalan_score, qualitative_status, nasihat_ustadz)
    )
    conn.commit(); conn.close()


def insert_grade(student_id, teacher_id, mapel, grade_type, score):
    conn = get_conn()
    conn.execute(
        "INSERT INTO Grades (student_id,teacher_id,mapel,grade_type,score,date) VALUES (?,?,?,?,?,?)",
        (student_id, teacher_id, mapel, grade_type, score, date.today().isoformat())
    )
    conn.commit(); conn.close()


def insert_homeroom_note(student_id, teacher_id, note_text):
    conn = get_conn()
    conn.execute(
        "INSERT INTO Homeroom_Notes (date,student_id,teacher_id,note_text) VALUES (?,?,?,?)",
        (date.today().isoformat(), student_id, teacher_id, note_text)
    )
    conn.commit(); conn.close()


def upsert_user(username, password, role, name, assigned_class=None):
    conn = get_conn()
    existing = conn.execute("SELECT id FROM Users WHERE username=?", (username,)).fetchone()
    if existing:
        conn.execute(
            "UPDATE Users SET password=?,role=?,name=?,assigned_class=? WHERE username=?",
            (hash_password(password), role, name, assigned_class, username)
        )
    else:
        conn.execute(
            "INSERT INTO Users (username,password,role,name,assigned_class) VALUES (?,?,?,?,?)",
            (username, hash_password(password), role, name, assigned_class)
        )
    conn.commit(); conn.close()


def delete_user(user_id: int):
    conn = get_conn()
    conn.execute("DELETE FROM Users WHERE id=?", (user_id,))
    conn.commit(); conn.close()


def upsert_student(nis, name, cls, status):
    conn = get_conn()
    existing = conn.execute("SELECT id FROM Students WHERE NIS=?", (nis,)).fetchone()
    if existing:
        conn.execute(
            "UPDATE Students SET name=?,class=?,status=? WHERE NIS=?",
            (name, cls, status, nis)
        )
    else:
        conn.execute(
            "INSERT INTO Students (NIS,name,class,status,total_juz_achieved) VALUES (?,?,?,?,0)",
            (nis, name, cls, status)
        )
    conn.commit(); conn.close()


def delete_student(student_id: int):
    conn = get_conn()
    conn.execute("DELETE FROM Students WHERE id=?", (student_id,))
    conn.commit(); conn.close()


def delete_announcement(ann_id: int):
    conn = get_conn()
    conn.execute("DELETE FROM Announcements WHERE id=?", (ann_id,))
    conn.commit(); conn.close()


def get_all_table_as_df(table_name: str):
    """For Admin export."""
    import pandas as pd
    conn = get_conn()
    df = pd.read_sql_query(f"SELECT * FROM {table_name}", conn)
    conn.close()
    return df
