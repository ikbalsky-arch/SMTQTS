"""
auth.py — Login page and session management
"""

import streamlit as st
from database import get_user_by_credentials, get_student_by_nis


def login_page():
    # Center layout
    col1, col2, col3 = st.columns([1, 1.6, 1])
    with col2:
        st.markdown("""
        <div class="login-container">
            <div class="login-header">
                <span class="login-logo">🕌</span>
                <div class="login-title">Ma'had Tahfizhul Qur'an<br>Tarbiyah Sunnah</div>
                <div class="login-subtitle">Portal Akademik & Manajemen Ma'had</div>
            </div>
            <div class="login-divider"></div>
        </div>
        """, unsafe_allow_html=True)

        with st.form("login_form", clear_on_submit=False):
            st.markdown("#### 🔐 Masuk ke Sistem")
            username = st.text_input(
                "Username / NIS",
                placeholder="Masukkan username atau NIS santri...",
            )
            password = st.text_input(
                "Password",
                type="password",
                placeholder="Masukkan password...",
            )
            submitted = st.form_submit_button(
                "🚀 Masuk",
                use_container_width=True,
                type="primary",
            )

            if submitted:
                if not username or not password:
                    st.error("Username dan password wajib diisi.")
                    return

                user = get_user_by_credentials(username, password)
                if user:
                    st.session_state.logged_in     = True
                    st.session_state.user_id        = user["id"]
                    st.session_state.username       = user["username"]
                    st.session_state.role           = user["role"]
                    st.session_state.name           = user["name"]
                    st.session_state.assigned_class = user["assigned_class"]

                    # For wali_santri, also store child's student record
                    if user["role"] == "wali_santri":
                        student = get_student_by_nis(user["username"])
                        st.session_state.student_id = student["id"] if student else None
                        st.session_state.student_nis = user["username"]
                    st.rerun()
                else:
                    st.error("❌ Username atau password salah. Silakan coba lagi.")

        st.markdown("---")
        st.markdown(
            "<div style='text-align:center;font-size:.75rem;color:#9ca3af'>"
            "Wali Santri login menggunakan <strong>NIS</strong> sebagai username<br>"
            "Hubungi Admin jika lupa password</div>",
            unsafe_allow_html=True
        )

        # Demo credentials hint
        with st.expander("🔍 Akun Demo (Development Mode)"):
            st.markdown("""
| Role | Username | Password |
|------|----------|----------|
| Super Admin | `admin` | `admin123` |
| Petugas Piket | `piket01` | `piket123` |
| Pengajar Diniyah | `ustadzah_rina` | `rina123` |
| Pengajar Diniyah | `ustadz_hasan` | `hasan123` |
| Halaqah Tahfizh | `ustadz_tahfizh` | `tahfizh123` |
| Wali Kelas 7A | `walikelas_7a` | `wali123` |
| Wali Kelas 7B | `walikelas_7b` | `wali456` |
| Wali Santri | `2024001` | `wali001` |
            """)


def logout():
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    st.rerun()


def render_navbar(subtitle: str = ""):
    """Render the top navigation bar with user info and logout."""
    role_labels = {
        "super_admin": "Super Admin",
        "piket":       "Petugas Piket",
        "pengajar":    "Pengajar Diniyah",
        "tahfizh":     "Pengampu Halaqah Tahfizh",
        "wali_kelas":  "Wali Kelas",
        "wali_santri": "Wali Santri",
    }
    role_label = role_labels.get(st.session_state.role, st.session_state.role)

    col_brand, col_right = st.columns([3, 1])
    with col_brand:
        st.markdown(f"""
        <div class="navbar">
            <div class="navbar-brand">
                <span class="logo">🕌</span>
                <div>
                    <div class="school-name">Ma'had Tahfizhul Qur'an Tarbiyah Sunnah</div>
                    <div class="school-sub">{subtitle or role_label}</div>
                </div>
            </div>
            <div class="navbar-user">
                <strong>{st.session_state.name}</strong>
                {role_label}
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col_right:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🚪 Keluar", use_container_width=True):
            logout()
