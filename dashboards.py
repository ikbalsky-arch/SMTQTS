"""
dashboards.py — One dashboard function per role
"""

import streamlit as st
import pandas as pd
from datetime import date, datetime
from io import BytesIO

from auth import render_navbar, logout
from database import (
    get_announcements, get_all_students, get_all_users,
    get_diniyah_journal, get_student_attendance, get_tahfizh_records,
    get_grades, get_homeroom_notes, get_piket_log, get_absent_teacher_tasks,
    insert_announcement, insert_diniyah_journal, insert_student_attendance,
    insert_piket_log, insert_tahfizh_record, insert_grade, insert_homeroom_note,
    upsert_user, delete_user, upsert_student, delete_student,
    delete_announcement, get_all_table_as_df, get_student_by_nis,
    get_conn, hash_password,
)
from components import (
    metric_card, badge, attendance_badge, section_header,
    announcement_cards, progress_juz, score_chips,
    attendance_summary_chart, grades_table,
)


# ─────────────────────────────────────────────────────────────────────────────
# ROLE A — SUPER ADMIN
# ─────────────────────────────────────────────────────────────────────────────
def super_admin_dashboard():
    render_navbar("Dashboard Super Admin")

    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "🏠 Beranda", "👥 Pengguna", "🎓 Santri",
        "📢 Pengumuman", "📊 Laporan", "⚙️ Ekspor Data"
    ])

    # ── TAB 1: HOME ──────────────────────────────────────────────────────────
    with tab1:
        section_header("📊", "Ringkasan Sistem")
        students = get_all_students()
        users    = get_all_users()
        anns     = get_announcements(5)

        c1, c2, c3, c4 = st.columns(4)
        with c1: metric_card("🎓", str(len(students)), "Total Santri")
        with c2: metric_card("👨‍🏫", str(len([u for u in users if u["role"] == "pengajar"])), "Pengajar Diniyah")
        with c3: metric_card("📖", str(len([s for s in students if s["status"] == "Tahfizh"])), "Santri Tahfizh")
        with c4: metric_card("📝", str(len([s for s in students if s["status"] == "Tahsin"])), "Santri Tahsin")

        st.markdown("<br>", unsafe_allow_html=True)
        section_header("📢", "Pengumuman Terbaru")
        announcement_cards(anns)

    # ── TAB 2: USER MANAGEMENT ───────────────────────────────────────────────
    with tab2:
        section_header("👥", "Manajemen Pengguna")
        users = get_all_users()
        df_users = pd.DataFrame([dict(u) for u in users]).drop(columns=["password"], errors="ignore")
        st.dataframe(df_users, use_container_width=True, hide_index=True)

        st.markdown("---")
        col_add, col_del = st.columns(2)

        with col_add:
            with st.expander("➕ Tambah / Edit Pengguna"):
                with st.form("form_add_user"):
                    u_name  = st.text_input("Username")
                    u_pass  = st.text_input("Password", type="password")
                    u_role  = st.selectbox("Role", [
                        "super_admin","piket","pengajar","tahfizh","wali_kelas","wali_santri"
                    ])
                    u_display = st.text_input("Nama Tampil")
                    u_class = st.text_input("Kelas (Wali Kelas saja)")
                    if st.form_submit_button("Simpan", type="primary"):
                        if u_name and u_pass and u_display:
                            upsert_user(u_name, u_pass, u_role, u_display, u_class or None)
                            st.success(f"✅ Pengguna '{u_name}' berhasil disimpan.")
                            st.rerun()
                        else:
                            st.error("Isi semua kolom wajib.")

        with col_del:
            with st.expander("🗑️ Hapus Pengguna"):
                user_opts = {f"{u['name']} ({u['username']})": u["id"] for u in users}
                chosen = st.selectbox("Pilih Pengguna", list(user_opts.keys()))
                if st.button("🗑️ Hapus", type="primary"):
                    delete_user(user_opts[chosen])
                    st.success("Pengguna dihapus.")
                    st.rerun()

    # ── TAB 3: STUDENT MANAGEMENT ────────────────────────────────────────────
    with tab3:
        section_header("🎓", "Manajemen Santri")
        students = get_all_students()
        df_std = pd.DataFrame([dict(s) for s in students])
        st.dataframe(df_std, use_container_width=True, hide_index=True)

        st.markdown("---")
        col_a, col_b = st.columns(2)
        with col_a:
            with st.expander("➕ Tambah / Edit Santri"):
                with st.form("form_add_student"):
                    s_nis    = st.text_input("NIS")
                    s_name   = st.text_input("Nama Lengkap")
                    s_class  = st.selectbox("Kelas", ["7A", "7B", "8A", "8B", "9A", "9B"])
                    s_status = st.selectbox("Status", ["Tahsin", "Tahfizh"])
                    if st.form_submit_button("Simpan", type="primary"):
                        if s_nis and s_name:
                            upsert_student(s_nis, s_name, s_class, s_status)
                            st.success(f"✅ Santri '{s_name}' berhasil disimpan.")
                            st.rerun()
                        else:
                            st.error("NIS dan Nama wajib diisi.")

        with col_b:
            with st.expander("🗑️ Hapus Santri"):
                s_opts = {f"{s['name']} ({s['NIS']})": s["id"] for s in students}
                chosen_s = st.selectbox("Pilih Santri", list(s_opts.keys()))
                if st.button("🗑️ Hapus Santri", type="primary"):
                    delete_student(s_opts[chosen_s])
                    st.success("Santri dihapus.")
                    st.rerun()

    # ── TAB 4: ANNOUNCEMENTS ─────────────────────────────────────────────────
    with tab4:
        section_header("📢", "Kelola Pengumuman")
        with st.expander("✍️ Buat Pengumuman Baru", expanded=True):
            with st.form("form_ann"):
                ann_title   = st.text_input("Judul Pengumuman")
                ann_content = st.text_area("Isi Pengumuman", height=120)
                if st.form_submit_button("📤 Kirim Pengumuman", type="primary"):
                    if ann_title and ann_content:
                        insert_announcement(ann_title, ann_content, st.session_state.user_id)
                        st.success("✅ Pengumuman berhasil dikirim.")
                        st.rerun()
                    else:
                        st.error("Judul dan isi wajib diisi.")

        st.markdown("---")
        anns = get_announcements(20)
        for ann in anns:
            with st.expander(f"📌 {ann['title']} — {ann['date']}"):
                st.write(ann["content"])
                if st.button(f"🗑️ Hapus", key=f"del_ann_{ann['id']}"):
                    delete_announcement(ann["id"])
                    st.rerun()

    # ── TAB 5: REPORTS ───────────────────────────────────────────────────────
    with tab5:
        section_header("📊", "Laporan Harian")
        rpt_date = st.date_input("Tanggal Laporan", value=date.today())
        rpt_date_str = rpt_date.isoformat()

        col_r1, col_r2 = st.columns(2)
        with col_r1:
            st.markdown("#### 📖 Jurnal Diniyah")
            journals = get_diniyah_journal(date_filter=rpt_date_str)
            if journals:
                df_j = pd.DataFrame([dict(j) for j in journals])
                st.dataframe(df_j[["teacher_name","mapel","class","status","check_in","check_out","journal_text"]], 
                             use_container_width=True, hide_index=True)
            else:
                st.info("Tidak ada data untuk tanggal ini.")

        with col_r2:
            st.markdown("#### 🏫 Log Piket")
            logs = get_piket_log(date_filter=rpt_date_str)
            if logs:
                df_l = pd.DataFrame([dict(l) for l in logs])
                st.dataframe(df_l[["teacher_name","status","reason"]], 
                             use_container_width=True, hide_index=True)
            else:
                st.info("Tidak ada data piket.")

    # ── TAB 6: EXPORT ────────────────────────────────────────────────────────
    with tab6:
        section_header("📥", "Ekspor Data")
        tables = ["Users","Students","Diniyah_Journal","Attendance_Student",
                  "Piket_Log","Tahfizh_Record","Grades","Homeroom_Notes","Announcements"]

        selected_table = st.selectbox("Pilih Tabel", tables)
        df_export = get_all_table_as_df(selected_table)
        st.dataframe(df_export, use_container_width=True, hide_index=True)

        # CSV download
        csv_data = df_export.to_csv(index=False).encode("utf-8")
        st.download_button(
            f"📥 Unduh {selected_table} (CSV)",
            data=csv_data,
            file_name=f"{selected_table}_{date.today().isoformat()}.csv",
            mime="text/csv",
            type="primary",
        )

        # Excel download
        output = BytesIO()
        with pd.ExcelWriter(output, engine="openpyxl") as writer:
            df_export.to_excel(writer, index=False, sheet_name=selected_table)
        excel_data = output.getvalue()
        st.download_button(
            f"📊 Unduh {selected_table} (Excel)",
            data=excel_data,
            file_name=f"{selected_table}_{date.today().isoformat()}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )


# ─────────────────────────────────────────────────────────────────────────────
# ROLE B — PETUGAS PIKET
# ─────────────────────────────────────────────────────────────────────────────
def piket_dashboard():
    render_navbar("Dashboard Petugas Piket")

    tab1, tab2, tab3 = st.tabs([
        "📋 Verifikasi Kehadiran Guru", "📝 Absensi Santri (Backup)", "📢 Tugas dari Guru Absen"
    ])

    today_str = date.today().isoformat()

    with tab1:
        section_header("📋", f"Verifikasi Kehadiran Guru — {today_str}")

        teachers = get_all_users(role="pengajar")
        if not teachers:
            st.info("Tidak ada data pengajar.")
        else:
            for t in teachers:
                with st.expander(f"👨‍🏫 {t['name']}", expanded=True):
                    # Check if already logged today
                    existing = get_piket_log(date_filter=today_str)
                    already  = next((l for l in existing if l["teacher_id"] == t["id"]), None)

                    if already:
                        st.markdown(
                            f"Status hari ini: {attendance_badge(already['status'])}",
                            unsafe_allow_html=True
                        )
                        if already["reason"]:
                            st.caption(f"Alasan: {already['reason']}")
                    else:
                        col_s, col_r = st.columns([2, 3])
                        with col_s:
                            status = st.selectbox(
                                "Status",
                                ["On-Time", "Late", "Absent-Reason", "Absent-NoReason"],
                                key=f"piket_status_{t['id']}"
                            )
                        with col_r:
                            reason = ""
                            if status in ("Late", "Absent-Reason"):
                                reason = st.text_input("Alasan", key=f"piket_reason_{t['id']}")

                        if st.button(f"✅ Simpan Kehadiran {t['name']}", key=f"piket_save_{t['id']}", type="primary"):
                            insert_piket_log(t["id"], status, reason or None, st.session_state.user_id)
                            st.success(f"Status '{t['name']}' dicatat.")
                            st.rerun()

    with tab2:
        section_header("📝", "Absensi Santri — Backup Guru Absen")

        # Get absent teachers today
        logs = get_piket_log(date_filter=today_str)
        absent_teachers = [l for l in logs if l["status"] in ("Absent-Reason", "Absent-NoReason")]

        if not absent_teachers:
            st.info("✅ Tidak ada guru yang absen hari ini. Fitur backup tidak diperlukan.")
        else:
            st.warning(f"⚠️ {len(absent_teachers)} guru absen hari ini. Silakan input kehadiran santri di kelas mereka.")

            for absent_t in absent_teachers:
                with st.expander(f"🔴 Kelas: {absent_t['teacher_name']} (Absen)"):
                    # Find which class this teacher teaches
                    journals = get_diniyah_journal(date_filter=today_str, teacher_id=absent_t["teacher_id"])
                    class_list = list({j["class"] for j in journals}) if journals else []

                    if not class_list:
                        st.info("Tidak ada jadwal kelas ditemukan untuk guru ini hari ini.")
                        continue

                    cls = st.selectbox("Kelas", class_list, key=f"backup_class_{absent_t['teacher_id']}")
                    students = get_all_students(class_filter=cls)

                    st.markdown("**Input Kehadiran Santri:**")
                    with st.form(f"backup_att_{absent_t['teacher_id']}"):
                        att_inputs = {}
                        for s in students:
                            att_inputs[s["id"]] = st.selectbox(
                                s["name"],
                                ["Hadir", "Sakit", "Izin", "Alfa"],
                                key=f"backup_att_s_{s['id']}_{absent_t['teacher_id']}"
                            )
                        if st.form_submit_button("💾 Simpan Absensi", type="primary"):
                            for sid, status_val in att_inputs.items():
                                insert_student_attendance(sid, status_val, st.session_state.user_id)
                            st.success("✅ Kehadiran santri berhasil dicatat.")
                            st.rerun()

    with tab3:
        section_header("📝", "Tugas dari Guru Absen")

        tasks = get_absent_teacher_tasks(today_str)
        if not tasks:
            st.info("Tidak ada tugas dari guru absen hari ini.")
        else:
            for t in tasks:
                st.markdown(f"""
                <div class="announcement-card">
                    <div class="ann-date">👨‍🏫 {t['teacher_name']} · {t['mapel']} · Kelas {t['class']}</div>
                    <div class="ann-title">📋 Tugas untuk Santri</div>
                    <div class="ann-content">{t['assignment_task']}</div>
                </div>
                """, unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# ROLE C — PENGAJAR DINIYAH
# ─────────────────────────────────────────────────────────────────────────────
def pengajar_dashboard():
    render_navbar("Dashboard Pengajar Diniyah")

    today_str = date.today().isoformat()
    teacher_id = st.session_state.user_id

    # Check if teacher already logged today
    existing_journals = get_diniyah_journal(date_filter=today_str, teacher_id=teacher_id)

    # ── Kehadiran prompt ────────────────────────────────────────────────────
    if not existing_journals:
        st.markdown("""
        <div class="card" style="max-width:560px;margin:2rem auto;text-align:center">
            <h3 style="color:var(--emerald-dark)">🌅 Selamat Pagi, {name}!</h3>
            <p style="color:#6b7280">Silakan pilih status kehadiran Anda hari ini:</p>
        </div>
        """.format(name=st.session_state.name), unsafe_allow_html=True)

        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            hadir_btn = st.button("✅ HADIR — Masuk Kelas", use_container_width=True, type="primary")
            st.markdown("<div style='height:.6rem'></div>", unsafe_allow_html=True)
            absen_btn = st.button("❌ ABSEN — Tidak Dapat Hadir", use_container_width=True)

        if hadir_btn:
            st.session_state["teacher_status"] = "Hadir"
            st.rerun()
        if absen_btn:
            st.session_state["teacher_status"] = "Absen"
            st.rerun()

        if "teacher_status" not in st.session_state:
            return

    teacher_status = st.session_state.get("teacher_status", "Hadir")

    # ── IF ABSEN ────────────────────────────────────────────────────────────
    if teacher_status == "Absen" and not existing_journals:
        st.markdown("### ❌ Form Ketidakhadiran")
        st.warning("Harap isi alasan ketidakhadiran dan tugas untuk santri.")

        mapel_opts = ["Fiqih", "Aqidah", "Nahwu", "Shorof", "Hadits", "Bahasa Arab", "Tafsir", "Akhlaq"]
        class_opts = ["7A", "7B", "8A", "8B", "9A", "9B"]

        with st.form("form_absen"):
            mapel  = st.selectbox("Mata Pelajaran", mapel_opts)
            cls    = st.selectbox("Kelas", class_opts)
            reason = st.text_area("Alasan Ketidakhadiran *", height=80)
            task   = st.text_area("Tugas untuk Santri * (akan dibaca oleh Piket & Wali Santri)", height=100)
            if st.form_submit_button("📤 Kirim Laporan Ketidakhadiran", type="primary"):
                if reason and task:
                    insert_diniyah_journal(
                        teacher_id, mapel, cls, "Absen",
                        absence_reason=reason, assignment_task=task
                    )
                    st.session_state.pop("teacher_status", None)
                    st.success("✅ Laporan ketidakhadiran terkirim.")
                    st.rerun()
                else:
                    st.error("Alasan dan tugas wajib diisi.")
        return

    # ── IF HADIR ────────────────────────────────────────────────────────────
    tab1, tab2, tab3, tab4 = st.tabs([
        "📖 Jurnal Mengajar", "📋 Absensi Santri", "📊 Input Nilai", "📅 Riwayat"
    ])

    with tab1:
        section_header("📖", "Jurnal Mengajar Hari Ini")
        now_time = datetime.now().strftime("%H:%M")

        mapel_opts = ["Fiqih", "Aqidah", "Nahwu", "Shorof", "Hadits", "Bahasa Arab", "Tafsir", "Akhlaq"]
        class_opts = ["7A", "7B", "8A", "8B", "9A", "9B"]

        if existing_journals:
            st.success(f"✅ Anda telah mengisi jurnal hari ini untuk {len(existing_journals)} kelas.")
            for j in existing_journals:
                st.markdown(f"""
                <div class="announcement-card">
                    <div class="ann-date">{j['mapel']} · Kelas {j['class']} · {j['check_in']} – {j['check_out']}</div>
                    <div class="ann-content">{j['journal_text'] or '-'}</div>
                </div>
                """, unsafe_allow_html=True)

        with st.expander("➕ Tambah Jurnal Kelas Lain", expanded=not existing_journals):
            with st.form("form_journal"):
                col_m, col_c = st.columns(2)
                with col_m: mapel = st.selectbox("Mata Pelajaran", mapel_opts)
                with col_c: cls   = st.selectbox("Kelas", class_opts)
                col_ci, col_co = st.columns(2)
                with col_ci: check_in  = st.text_input("Check-In", value=now_time)
                with col_co: check_out = st.text_input("Check-Out", value="")
                journal = st.text_area("Jurnal Pembelajaran", height=120,
                                       placeholder="Deskripsikan materi, metode, dan kondisi kelas hari ini...")
                if st.form_submit_button("💾 Simpan Jurnal", type="primary"):
                    if journal:
                        insert_diniyah_journal(
                            teacher_id, mapel, cls, "Hadir",
                            check_in=check_in, check_out=check_out or now_time,
                            journal_text=journal
                        )
                        st.success("✅ Jurnal tersimpan.")
                        st.rerun()
                    else:
                        st.error("Jurnal wajib diisi.")

    with tab2:
        section_header("📋", "Input Absensi Santri")

        # Determine class from today's journals
        cls_opts = list({j["class"] for j in existing_journals}) if existing_journals else ["7A"]
        sel_class = st.selectbox("Pilih Kelas", cls_opts)
        students  = get_all_students(class_filter=sel_class)

        if not students:
            st.info("Tidak ada santri di kelas ini.")
        else:
            # Check if already submitted for this class today
            existing_att = get_student_attendance()
            today_att_ids = {a["student_id"] for a in existing_att if a["date"] == today_str}

            with st.form("form_attendance"):
                st.markdown(f"**Kelas {sel_class} — {date.today().strftime('%A, %d %B %Y')}**")
                att_inputs = {}
                for s in students:
                    default = "Hadir"
                    att_inputs[s["id"]] = st.selectbox(
                        f"{s['name']} ({s['NIS']})",
                        ["Hadir", "Sakit", "Izin", "Alfa"],
                        index=0,
                        key=f"att_{s['id']}"
                    )
                if st.form_submit_button("💾 Simpan Absensi", type="primary"):
                    for sid, status_val in att_inputs.items():
                        insert_student_attendance(sid, status_val, teacher_id)
                    st.success(f"✅ Absensi {len(att_inputs)} santri tersimpan.")
                    st.rerun()

    with tab3:
        section_header("📊", "Input Nilai Santri")
        cls_opts2    = list({j["class"] for j in existing_journals}) if existing_journals else ["7A"]
        sel_class2   = st.selectbox("Pilih Kelas", cls_opts2, key="grade_class")
        students2    = get_all_students(class_filter=sel_class2)
        mapel_grade  = st.selectbox("Mata Pelajaran", mapel_opts, key="grade_mapel")
        grade_type   = st.selectbox("Jenis Nilai", ["Tugas", "PTS", "PAS", "PAT"])

        if students2:
            with st.form("form_grades"):
                grade_inputs = {}
                for s in students2:
                    grade_inputs[s["id"]] = st.number_input(
                        s["name"], min_value=0.0, max_value=100.0, value=75.0, step=0.5,
                        key=f"grade_{s['id']}"
                    )
                if st.form_submit_button("💾 Simpan Nilai", type="primary"):
                    for sid, sc in grade_inputs.items():
                        insert_grade(sid, teacher_id, mapel_grade, grade_type, sc)
                    st.success("✅ Nilai tersimpan.")
                    st.rerun()

    with tab4:
        section_header("📅", "Riwayat Jurnal")
        past_journals = get_diniyah_journal(teacher_id=teacher_id)
        if past_journals:
            df_j = pd.DataFrame([dict(j) for j in past_journals])
            st.dataframe(
                df_j[["date","mapel","class","status","check_in","check_out","journal_text","absence_reason"]],
                use_container_width=True, hide_index=True
            )
        else:
            st.info("Belum ada riwayat jurnal.")


# ─────────────────────────────────────────────────────────────────────────────
# ROLE D — PENGAMPU HALAQAH TAHFIZH
# ─────────────────────────────────────────────────────────────────────────────
def tahfizh_dashboard():
    render_navbar("Dashboard Halaqah Tahfizh")

    tab1, tab2 = st.tabs(["📝 Input Nilai Tahfizh", "📊 Riwayat & Progress"])

    with tab1:
        section_header("📝", "Input Evaluasi Tahfizh / Tahsin")

        all_students = get_all_students()
        student_opts = {f"{s['name']} — {s['class']} ({s['status']})": s for s in all_students}

        sel_key = st.selectbox("Pilih Santri", list(student_opts.keys()))
        student = student_opts[sel_key]

        # Show current status
        col_info1, col_info2, col_info3 = st.columns(3)
        with col_info1:
            st.metric("Status Track", student["status"])
        with col_info2:
            st.metric("Total Juz Dicapai", f"{student['total_juz_achieved']:.1f}")
        with col_info3:
            st.metric("Kelas", student["class"])

        st.markdown("---")

        is_tahfizh = student["status"] == "Tahfizh"
        exam_type  = st.selectbox("Jenis Evaluasi", ["Bulanan", "Tengah Semester"])

        if is_tahfizh:
            st.markdown("#### 📖 Evaluasi Tahfizh")
            with st.form("form_tahfizh"):
                current_juz = st.number_input(
                    "Juz yang Telah Dihafal (Total Saat Ini)",
                    min_value=0.0, max_value=30.0,
                    value=float(student["total_juz_achieved"]),
                    step=0.5
                )
                col_t, col_h = st.columns(2)
                with col_t:
                    tajwid_score  = st.number_input("Nilai Tajwid (0–100)", 0.0, 100.0, 80.0, 1.0)
                with col_h:
                    hafalan_score = st.number_input("Nilai Kelancaran Hafalan (0–100)", 0.0, 100.0, 80.0, 1.0)
                nasihat = st.text_area("Nasihat Ustadz / Catatan", height=100,
                                       placeholder="Tulis nasihat atau catatan perkembangan...")

                # Delta calculation preview
                delta = round(current_juz - student["total_juz_achieved"], 1)
                if delta > 0:
                    st.success(f"📈 Tambah Hafalan Bulan Ini: +{delta} Juz")
                elif delta < 0:
                    st.warning(f"📉 Catatan: Juz berkurang {abs(delta)}")
                else:
                    st.info("Tidak ada perubahan juz.")

                if st.form_submit_button("💾 Simpan Evaluasi Tahfizh", type="primary"):
                    if nasihat:
                        insert_tahfizh_record(
                            student["id"], st.session_state.user_id, exam_type,
                            current_juz, tajwid_score, hafalan_score, None, nasihat
                        )
                        st.success("✅ Evaluasi tahfizh tersimpan.")
                        st.rerun()
                    else:
                        st.error("Nasihat ustadz wajib diisi.")

        else:  # Tahsin track
            st.info("🔵 Santri ini dalam jalur **Tahsin** — penilaian kualitatif saja.")
            with st.form("form_tahsin"):
                qual_status = st.text_area(
                    "Catatan Perkembangan Kualitatif",
                    height=120,
                    placeholder="Contoh: Perlu perbaikan Makhorijul Huruf pada ع dan غ. Makhraj Halq sudah membaik..."
                )
                nasihat = st.text_area("Nasihat Ustadz", height=80,
                                       placeholder="Tulis nasihat atau motivasi...")
                if st.form_submit_button("💾 Simpan Evaluasi Tahsin", type="primary"):
                    if qual_status:
                        insert_tahfizh_record(
                            student["id"], st.session_state.user_id, exam_type,
                            0, 0, 0, qual_status, nasihat or None
                        )
                        st.success("✅ Evaluasi tahsin tersimpan.")
                        st.rerun()
                    else:
                        st.error("Catatan perkembangan wajib diisi.")

    with tab2:
        section_header("📊", "Riwayat Progress Santri")

        all_students2 = get_all_students()
        s_opts2 = {f"{s['name']} — {s['class']}": s for s in all_students2}
        sel2    = st.selectbox("Pilih Santri", list(s_opts2.keys()), key="tahfizh_hist")
        student2 = s_opts2[sel2]

        records = get_tahfizh_records(student2["id"])

        if not records:
            st.info("Belum ada catatan tahfizh.")
        else:
            if student2["status"] == "Tahfizh":
                # Progress visualization
                section_header("📈", "Perkembangan Hafalan")
                progress_juz(student2["total_juz_achieved"])

                df_recs = pd.DataFrame([dict(r) for r in records])
                cols_show = [c for c in ["date","exam_type","current_juz","tajwid_score","hafalan_score","nasihat_ustadz"] if c in df_recs.columns]
                st.dataframe(df_recs[cols_show], use_container_width=True, hide_index=True)
            else:
                df_recs = pd.DataFrame([dict(r) for r in records])
                cols_show = [c for c in ["date","exam_type","qualitative_status","nasihat_ustadz"] if c in df_recs.columns]
                st.dataframe(df_recs[cols_show], use_container_width=True, hide_index=True)


# ─────────────────────────────────────────────────────────────────────────────
# ROLE E — WALI KELAS
# ─────────────────────────────────────────────────────────────────────────────
def wali_kelas_dashboard():
    render_navbar("Dashboard Wali Kelas")

    assigned_class = st.session_state.assigned_class
    if not assigned_class:
        st.error("❌ Kelas belum dikonfigurasi. Hubungi Admin.")
        return

    tab1, tab2, tab3 = st.tabs([
        f"📋 Catatan Kelas {assigned_class}", "📊 Nilai & Kehadiran", "📝 Input Catatan Baru"
    ])

    students = get_all_students(class_filter=assigned_class)

    with tab1:
        section_header("📋", f"Catatan Wali Kelas — Kelas {assigned_class}")

        if not students:
            st.info("Tidak ada santri di kelas ini.")
        else:
            for s in students:
                with st.expander(f"👤 {s['name']} ({s['NIS']}) — {s['status']}"):
                    notes = get_homeroom_notes(s["id"])
                    if notes:
                        for n in notes:
                            st.markdown(f"""
                            <div class="announcement-card">
                                <div class="ann-date">📅 {n['date']} · {n['teacher_name']}</div>
                                <div class="ann-content">{n['note_text']}</div>
                            </div>
                            """, unsafe_allow_html=True)
                    else:
                        st.info("Belum ada catatan untuk santri ini.")

    with tab2:
        section_header("📊", "Rekapitulasi Kelas")

        sel_student = st.selectbox(
            "Pilih Santri",
            [f"{s['name']} ({s['NIS']})" for s in students]
        )
        idx = [f"{s['name']} ({s['NIS']})" for s in students].index(sel_student)
        s   = students[idx]

        col_a, col_b = st.columns(2)
        with col_a:
            st.markdown("**📊 Nilai Akademik**")
            grades = get_grades(s["id"])
            grades_table(grades)

        with col_b:
            st.markdown("**📋 Kehadiran 30 Hari Terakhir**")
            att = get_student_attendance(student_id=s["id"])
            attendance_summary_chart(att)

    with tab3:
        section_header("✍️", f"Input Catatan Wali Kelas")

        s_opts = {s["name"]: s["id"] for s in students}
        sel_s  = st.selectbox("Pilih Santri", list(s_opts.keys()))

        with st.form("form_wali_note"):
            note_text = st.text_area(
                "Catatan / Nasihat",
                height=140,
                placeholder="Tulis catatan perkembangan, perilaku, atau nasihat untuk santri..."
            )
            if st.form_submit_button("💾 Simpan Catatan", type="primary"):
                if note_text:
                    insert_homeroom_note(s_opts[sel_s], st.session_state.user_id, note_text)
                    st.success("✅ Catatan berhasil disimpan.")
                    st.rerun()
                else:
                    st.error("Catatan wajib diisi.")


# ─────────────────────────────────────────────────────────────────────────────
# ROLE F — WALI SANTRI (PARENTS)
# ─────────────────────────────────────────────────────────────────────────────
def wali_santri_dashboard():
    render_navbar("Portal Wali Santri")

    # Get student data
    nis = st.session_state.get("student_nis") or st.session_state.username
    student = get_student_by_nis(nis)

    if not student:
        st.error("❌ Data santri tidak ditemukan. Hubungi Admin.")
        return

    s_id   = student["id"]
    s_name = student["name"]

    # ── Hero header ──────────────────────────────────────────────────────────
    col_h1, col_h2 = st.columns([3, 1])
    with col_h1:
        st.markdown(f"""
        <div class="card" style="background:linear-gradient(135deg,var(--emerald-pale),white);border-left:4px solid var(--emerald)">
            <div style="font-size:.8rem;color:var(--muted);text-transform:uppercase;letter-spacing:.07em">Profil Santri</div>
            <h2 style="margin:.3rem 0;color:var(--emerald-dark)">{s_name}</h2>
            <div style="display:flex;gap:1rem;flex-wrap:wrap">
                <span class="badge badge-green">NIS: {student['NIS']}</span>
                <span class="badge badge-blue">Kelas {student['class']}</span>
                <span class="badge badge-{'gold' if student['status']=='Tahfizh' else 'gray'}">{student['status']}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col_h2:
        if st.button("🖨️ Cetak Rapor", use_container_width=True, type="primary"):
            st.session_state["print_rapor"] = True

    # ── Tabs ─────────────────────────────────────────────────────────────────
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "🏠 Beranda", "📖 Tahfizh", "📊 Nilai Akademik",
        "📋 Kehadiran", "✉️ Tugas & Pesan", "📄 Rapor"
    ])

    today_str = date.today().isoformat()

    # ── TAB 1: HOME ──────────────────────────────────────────────────────────
    with tab1:
        c1, c2, c3 = st.columns(3)
        att_records = get_student_attendance(student_id=s_id)
        hadir_count = sum(1 for a in att_records if a["status"] == "Hadir")
        total_days  = len(att_records) or 1
        pct_hadir   = round(hadir_count / total_days * 100)

        with c1: metric_card("✅", f"{pct_hadir}%", "Persentase Kehadiran")
        with c2: metric_card("📖", f"{student['total_juz_achieved']:.1f}", "Juz Dihafal")
        with c3: metric_card("🏫", student["class"], "Kelas")

        st.markdown("<br>", unsafe_allow_html=True)
        section_header("📢", "Pengumuman Ma'had")
        announcement_cards(get_announcements(5))

    # ── TAB 2: TAHFIZH ───────────────────────────────────────────────────────
    with tab2:
        section_header("📖", "Perkembangan Tahfizh / Tahsin")

        records = get_tahfizh_records(s_id, limit=6)
        if records:
            latest = records[0]

            if student["status"] == "Tahfizh":
                progress_juz(student["total_juz_achieved"])
                st.markdown("<br>", unsafe_allow_html=True)

                # Delta progress
                if len(records) >= 2:
                    delta = round(records[0]["current_juz"] - records[1]["current_juz"], 1)
                    if delta > 0:
                        st.success(f"📈 Tambahan Hafalan Terakhir: +{delta} Juz")
                    elif delta == 0:
                        st.info("Hafalan tetap dari evaluasi sebelumnya.")

                col_t, col_h = st.columns(2)
                with col_t:
                    metric_card("🎯", f"{latest['tajwid_score']:.0f}", "Nilai Tajwid")
                with col_h:
                    metric_card("🗣️", f"{latest['hafalan_score']:.0f}", "Nilai Kelancaran")

                st.markdown("<br>", unsafe_allow_html=True)
                st.markdown("**Riwayat Evaluasi:**")
                df_r = pd.DataFrame([dict(r) for r in records])
                cols_show = [c for c in ["date","exam_type","current_juz","tajwid_score","hafalan_score"] if c in df_r.columns]
                st.dataframe(df_r[cols_show], use_container_width=True, hide_index=True)

            else:  # Tahsin
                st.markdown("**🔵 Status: Tahsin (Penyesuaian Tilawah)**")
                for r in records:
                    with st.expander(f"📅 {r['date']} — {r['exam_type']}"):
                        if r["qualitative_status"]:
                            st.markdown(f"**Catatan Perkembangan:** {r['qualitative_status']}")
                        if r["nasihat_ustadz"]:
                            st.markdown(f"**Nasihat Ustadz:** {r['nasihat_ustadz']}")

            # Nasihat from halaqah teacher
            if latest["nasihat_ustadz"]:
                st.markdown(f"""
                <div class="announcement-card" style="margin-top:1rem">
                    <div class="ann-date">💬 Nasihat Ustadz Halaqah — {latest['date']}</div>
                    <div class="ann-content" style="font-style:italic">"{latest['nasihat_ustadz']}"</div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("Belum ada data tahfizh/tahsin.")

    # ── TAB 3: GRADES ────────────────────────────────────────────────────────
    with tab3:
        section_header("📊", "Nilai Akademik")
        grades = get_grades(s_id)
        if grades:
            grades_table(grades)

            # Detailed breakdown
            df_g = pd.DataFrame([dict(g) for g in grades])
            st.markdown("<br>", unsafe_allow_html=True)
            mapel_list = df_g["mapel"].unique().tolist()
            sel_mapel  = st.selectbox("Detail per Mata Pelajaran", mapel_list)
            df_sub     = df_g[df_g["mapel"] == sel_mapel]

            for _, row in df_sub.iterrows():
                color = "#1a6b4a" if row["score"] >= 75 else ("#c9a227" if row["score"] >= 60 else "#b91c1c")
                st.markdown(
                    f'<div style="display:flex;justify-content:space-between;padding:.5rem .8rem;'
                    f'background:#f9fafb;border-radius:8px;margin:.3rem 0;border-left:3px solid {color}">'
                    f'<span>{row["grade_type"]}</span>'
                    f'<strong style="color:{color}">{row["score"]}</strong></div>',
                    unsafe_allow_html=True
                )
        else:
            st.info("Belum ada data nilai.")

    # ── TAB 4: ATTENDANCE ────────────────────────────────────────────────────
    with tab4:
        section_header("📋", "Rekap Kehadiran")
        att_records = get_student_attendance(student_id=s_id, days=30)
        attendance_summary_chart(att_records)

        st.markdown("<br>", unsafe_allow_html=True)
        if att_records:
            df_att = pd.DataFrame([dict(a) for a in att_records])
            st.dataframe(
                df_att[["date","status","notes"]].rename(
                    columns={"date":"Tanggal","status":"Status","notes":"Keterangan"}
                ),
                use_container_width=True, hide_index=True
            )

    # ── TAB 5: TASKS & MESSAGES ───────────────────────────────────────────────
    with tab5:
        section_header("✉️", "Tugas dari Guru & Pesan Penting")

        # Tasks from absent teachers for student's class
        tasks = get_absent_teacher_tasks(today_str, class_filter=student["class"])
        if tasks:
            for t in tasks:
                st.markdown(f"""
                <div class="announcement-card">
                    <div class="ann-date">👨‍🏫 {t['teacher_name']} · {t['mapel']} · {t['date']}</div>
                    <div class="ann-title">📋 Tugas Hari Ini</div>
                    <div class="ann-content">{t['assignment_task']}</div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("Tidak ada tugas dari guru absen hari ini.")

        # Homeroom notes (nasihat)
        st.markdown("<br>", unsafe_allow_html=True)
        section_header("💬", "Nasihat Wali Kelas")
        notes = get_homeroom_notes(s_id)
        if notes:
            for n in notes[:5]:
                st.markdown(f"""
                <div class="announcement-card">
                    <div class="ann-date">📅 {n['date']} · {n['teacher_name']}</div>
                    <div class="ann-content" style="font-style:italic">"{n['note_text']}"</div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("Belum ada catatan dari Wali Kelas.")

    # ── TAB 6: RAPOR ─────────────────────────────────────────────────────────
    with tab6:
        section_header("📄", "Rapor Digital")
        _render_rapor(student, s_id)


def _render_rapor(student, s_id):
    """Render a printable report card layout."""
    today_str = date.today().isoformat()
    grades    = get_grades(s_id)
    att       = get_student_attendance(student_id=s_id)
    tahfizh   = get_tahfizh_records(s_id, limit=1)
    notes     = get_homeroom_notes(s_id)

    # Compute summary
    hadir = sum(1 for a in att if a["status"] == "Hadir")
    sakit = sum(1 for a in att if a["status"] == "Sakit")
    izin  = sum(1 for a in att if a["status"] == "Izin")
    alfa  = sum(1 for a in att if a["status"] == "Alfa")

    df_g = pd.DataFrame([dict(g) for g in grades]) if grades else pd.DataFrame()

    rapor_html = f"""
    <div style="font-family:'DM Sans',sans-serif;max-width:780px;margin:0 auto;
                background:white;border:2px solid #1a6b4a;border-radius:16px;overflow:hidden;
                box-shadow:0 8px 32px rgba(26,107,74,.15)">

      <!-- Header -->
      <div style="background:linear-gradient(135deg,#134d36,#1a6b4a);
                  padding:1.5rem 2rem;display:flex;align-items:center;gap:1rem">
        <span style="font-size:2.5rem">🕌</span>
        <div>
          <div style="font-family:'Playfair Display',serif;font-size:1.2rem;
                      font-weight:700;color:white">Ma'had Tahfizhul Qur'an Tarbiyah Sunnah</div>
          <div style="font-size:.75rem;color:rgba(255,255,255,.8);
                      text-transform:uppercase;letter-spacing:.1em">Laporan Perkembangan Santri</div>
        </div>
      </div>

      <!-- Student Info -->
      <div style="padding:1.5rem 2rem;background:#f7f9f7;border-bottom:1px solid #e2e8f0">
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:.6rem;font-size:.9rem">
          <div><span style="color:#6b7280">Nama Santri</span><br><strong style="color:#134d36">{student['name']}</strong></div>
          <div><span style="color:#6b7280">NIS</span><br><strong>{student['NIS']}</strong></div>
          <div><span style="color:#6b7280">Kelas</span><br><strong>{student['class']}</strong></div>
          <div><span style="color:#6b7280">Status</span><br><strong>{student['status']}</strong></div>
          <div><span style="color:#6b7280">Tanggal Cetak</span><br><strong>{today_str}</strong></div>
          <div><span style="color:#6b7280">Total Juz</span><br><strong>{student['total_juz_achieved']:.1f} Juz</strong></div>
        </div>
      </div>

      <div style="padding:1.5rem 2rem">

        <!-- Attendance -->
        <div style="margin-bottom:1.5rem">
          <h4 style="color:#134d36;margin-bottom:.8rem;border-bottom:2px solid #e8f5ee;padding-bottom:.4rem">
            📋 Rekap Kehadiran</h4>
          <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:.8rem">
            <div style="text-align:center;background:#e8f5ee;border-radius:10px;padding:.8rem">
              <div style="font-size:1.5rem;font-weight:700;color:#1a6b4a">{hadir}</div>
              <div style="font-size:.75rem;color:#6b7280">Hadir</div>
            </div>
            <div style="text-align:center;background:#fef9e7;border-radius:10px;padding:.8rem">
              <div style="font-size:1.5rem;font-weight:700;color:#c9a227">{sakit}</div>
              <div style="font-size:.75rem;color:#6b7280">Sakit</div>
            </div>
            <div style="text-align:center;background:#eff6ff;border-radius:10px;padding:.8rem">
              <div style="font-size:1.5rem;font-weight:700;color:#1d4ed8">{izin}</div>
              <div style="font-size:.75rem;color:#6b7280">Izin</div>
            </div>
            <div style="text-align:center;background:#fef2f2;border-radius:10px;padding:.8rem">
              <div style="font-size:1.5rem;font-weight:700;color:#b91c1c">{alfa}</div>
              <div style="font-size:.75rem;color:#6b7280">Alfa</div>
            </div>
          </div>
        </div>

        <!-- Tahfizh Section -->
        <div style="margin-bottom:1.5rem">
          <h4 style="color:#134d36;margin-bottom:.8rem;border-bottom:2px solid #e8f5ee;padding-bottom:.4rem">
            📖 Perkembangan Tahfizh / Tahsin</h4>
    """

    if tahfizh:
        t = tahfizh[0]
        if student["status"] == "Tahfizh":
            rapor_html += f"""
          <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:.8rem">
            <div style="background:#e8f5ee;border-radius:10px;padding:.8rem;text-align:center">
              <div style="font-size:1.4rem;font-weight:700;color:#1a6b4a">{t['current_juz']:.1f}</div>
              <div style="font-size:.75rem;color:#6b7280">Juz Dihafal</div>
            </div>
            <div style="background:#f0fdf4;border-radius:10px;padding:.8rem;text-align:center">
              <div style="font-size:1.4rem;font-weight:700;color:#1a6b4a">{t['tajwid_score']:.0f}</div>
              <div style="font-size:.75rem;color:#6b7280">Nilai Tajwid</div>
            </div>
            <div style="background:#f0fdf4;border-radius:10px;padding:.8rem;text-align:center">
              <div style="font-size:1.4rem;font-weight:700;color:#1a6b4a">{t['hafalan_score']:.0f}</div>
              <div style="font-size:.75rem;color:#6b7280">Kelancaran</div>
            </div>
          </div>
          <div style="margin-top:.8rem;padding:.8rem;background:#f7f9f7;border-radius:8px;
                      font-style:italic;color:#3a3a3c;font-size:.88rem;border-left:3px solid #1a6b4a">
            💬 Nasihat Ustadz: "{t['nasihat_ustadz'] or '-'}"
          </div>
            """
        else:
            rapor_html += f"""
          <div style="padding:.8rem;background:#eff6ff;border-radius:8px;font-size:.88rem;color:#1d4ed8">
            🔵 Santri dalam jalur <strong>Tahsin</strong>
          </div>
          <div style="margin-top:.8rem;padding:.8rem;background:#f7f9f7;border-radius:8px;font-size:.88rem;border-left:3px solid #1a6b4a">
            {t['qualitative_status'] or '-'}
          </div>
            """
    else:
        rapor_html += "<p style='color:#6b7280'>Belum ada data tahfizh.</p>"

    rapor_html += "</div>"

    # Grades
    rapor_html += """
        <div style="margin-bottom:1.5rem">
          <h4 style="color:#134d36;margin-bottom:.8rem;border-bottom:2px solid #e8f5ee;padding-bottom:.4rem">
            📊 Nilai Akademik</h4>
    """
    if not df_g.empty:
        pivot = df_g.pivot_table(values="score", index="mapel", columns="grade_type", aggfunc="mean").round(1)
        rapor_html += '<table style="width:100%;border-collapse:collapse;font-size:.85rem">'
        rapor_html += '<tr style="background:#1a6b4a;color:white">'
        rapor_html += '<th style="padding:.5rem .8rem;text-align:left">Mata Pelajaran</th>'
        for col in pivot.columns:
            rapor_html += f'<th style="padding:.5rem .8rem">{col}</th>'
        rapor_html += "</tr>"
        for i, (mapel, row) in enumerate(pivot.iterrows()):
            bg = "#f7f9f7" if i % 2 == 0 else "white"
            rapor_html += f'<tr style="background:{bg}">'
            rapor_html += f'<td style="padding:.5rem .8rem;font-weight:500">{mapel}</td>'
            for col in pivot.columns:
                val = row.get(col, "-")
                val_str = f"{val:.1f}" if val != "-" and str(val) != "nan" else "-"
                color = "#1a6b4a" if val != "-" and str(val) != "nan" and val >= 75 else "#b91c1c"
                rapor_html += f'<td style="padding:.5rem .8rem;text-align:center;font-weight:600;color:{color}">{val_str}</td>'
            rapor_html += "</tr>"
        rapor_html += "</table>"
    else:
        rapor_html += "<p style='color:#6b7280'>Belum ada data nilai.</p>"

    rapor_html += "</div>"

    # Homeroom Notes
    rapor_html += """
        <div style="margin-bottom:1rem">
          <h4 style="color:#134d36;margin-bottom:.8rem;border-bottom:2px solid #e8f5ee;padding-bottom:.4rem">
            💬 Catatan Wali Kelas</h4>
    """
    if notes:
        for n in notes[:3]:
            rapor_html += f"""
          <div style="padding:.8rem;background:#f7f9f7;border-radius:8px;margin-bottom:.5rem;
                      border-left:3px solid #1a6b4a;font-size:.87rem;font-style:italic">
            "{n['note_text']}" <span style="color:#6b7280;font-style:normal">— {n['teacher_name']}, {n['date']}</span>
          </div>
            """
    else:
        rapor_html += "<p style='color:#6b7280'>Belum ada catatan.</p>"

    rapor_html += """
        </div>

        <!-- Footer -->
        <div style="text-align:center;padding:1rem;border-top:1px solid #e2e8f0;
                    color:#6b7280;font-size:.78rem;margin-top:1rem">
          Dokumen ini dicetak dari Portal Ma'had Tahfizhul Qur'an Tarbiyah Sunnah<br>
          Bersifat resmi dan dapat digunakan sebagai referensi perkembangan santri
        </div>
      </div>
    </div>
    """

    st.markdown(rapor_html, unsafe_allow_html=True)

    # Print button
    st.markdown("""
    <style>
    @media print { .stButton, .stTabs, .navbar { display:none } }
    </style>
    """, unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("🖨️ Cetak / Simpan sebagai PDF", type="primary", use_container_width=True):
        st.info("Gunakan Ctrl+P (atau Cmd+P) pada browser Anda untuk mencetak atau menyimpan sebagai PDF.")
