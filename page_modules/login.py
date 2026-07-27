import streamlit as st
from src.auth import verify_login, init_db


def show():
    try:
        init_db()
    except RuntimeError as e:
        st.error(f"Gagal terhubung ke database: {e}")
        st.stop()

    st.markdown(
        """
        <style>
        /* ===== FULL PAGE BACKGROUND ===== */
        [data-testid="stAppViewContainer"] {
            background: linear-gradient(135deg, #0f172a 0%, #1e3a5f 50%, #0f172a 100%);
            min-height: 100vh;
        }
        [data-testid="stHeader"] {
            background: transparent;
        }

        /* ===== HIDE SIDEBAR PADA LOGIN ===== */
        [data-testid="stSidebar"] {
            display: none;
        }
        [data-testid="collapsedControl"] {
            display: none;
        }

        /* ===== CARD WRAPPER ===== */
        .login-outer {
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            padding: 3rem 1rem;
        }

        /* ===== LOGO BLOCK ===== */
        .login-logo-block {
            width: 64px;
            height: 64px;
            background: linear-gradient(135deg, #3b82f6, #6366f1);
            border-radius: 18px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 2rem;
            margin: 0 auto 1.25rem auto;
            box-shadow: 0 8px 24px rgba(99,102,241,0.4);
        }

        .login-title {
            font-size: 1.75rem;
            font-weight: 800;
            color: #f8fafc;
            text-align: center;
            margin-bottom: 0.3rem;
            letter-spacing: -0.02em;
        }

        .login-subtitle {
            font-size: 0.9rem;
            color: #94a3b8;
            text-align: center;
            margin-bottom: 2.5rem;
        }

        /* ===== STYLE FORM STREAMLIT ===== */
        [data-testid="stForm"] {
            background: rgba(255, 255, 255, 0.05) !important;
            border: 1px solid rgba(255, 255, 255, 0.12) !important;
            border-radius: 20px !important;
            padding: 2rem 2rem 1.5rem 2rem !important;
            backdrop-filter: blur(16px);
            box-shadow: 0 8px 32px rgba(0,0,0,0.3);
        }

        /* Label input */
        [data-testid="stForm"] label p {
            color: #cbd5e1 !important;
            font-weight: 600 !important;
            font-size: 0.85rem !important;
        }

        /* Input field */
        [data-testid="stForm"] input {
            background: #ffffff !important;
            border: 1.5px solid #e2e8f0 !important;
            border-radius: 10px !important;
            color: #0f172a !important;
            font-size: 0.95rem !important;
        }
        [data-testid="stForm"] input::placeholder {
            color: #94a3b8 !important;
        }
        [data-testid="stForm"] input:focus {
            border-color: #3b82f6 !important;
            box-shadow: 0 0 0 3px rgba(59,130,246,0.2) !important;
            background: #ffffff !important;
        }
        [data-testid="stForm"] [data-baseweb="input"] {
            background: #ffffff !important;
            border-radius: 10px !important;
        }
        [data-testid="stForm"] [data-baseweb="base-input"] {
            background: #ffffff !important;
        }

        /* Tombol Masuk */
        [data-testid="stForm"] button[kind="primaryFormSubmit"] {
            background: linear-gradient(135deg, #3b82f6, #6366f1) !important;
            border: none !important;
            border-radius: 12px !important;
            color: white !important;
            font-weight: 700 !important;
            font-size: 0.95rem !important;
            padding: 0.65rem 1.5rem !important;
            margin-top: 0.5rem !important;
            box-shadow: 0 4px 16px rgba(99,102,241,0.4) !important;
            transition: opacity 0.2s ease, transform 0.1s ease !important;
        }
        [data-testid="stForm"] button[kind="primaryFormSubmit"]:hover {
            opacity: 0.92 !important;
            transform: translateY(-1px) !important;
        }

        /* Password eye icon */
        [data-testid="stForm"] [data-testid="InputInstructions"] {
            color: #64748b !important;
        }
        [data-testid="stForm"] button[data-testid="baseButton-minimal"] svg {
            color: #94a3b8 !important;
        }

        /* ===== PAKSA WARNA NOTIFIKASI JELAS ===== */
        /* Error - merah */
        [data-testid="stAlert"][kind="error"],
        div[data-testid="stAlert"] > div[role="alert"] {
            background-color: #fee2e2 !important;
            border: 2px solid #ef4444 !important;
            border-radius: 10px !important;
        }
        [data-testid="stAlert"][kind="error"] p,
        [data-testid="stAlert"][kind="error"] span {
            color: #991b1b !important;
            font-weight: 600 !important;
        }

        /* Warning - kuning */
        [data-testid="stAlert"][kind="warning"] {
            background-color: #fef9c3 !important;
            border: 2px solid #eab308 !important;
            border-radius: 10px !important;
        }
        [data-testid="stAlert"][kind="warning"] p,
        [data-testid="stAlert"][kind="warning"] span {
            color: #713f12 !important;
            font-weight: 600 !important;
        }

        /* Success - hijau */
        [data-testid="stAlert"][kind="success"] {
            background-color: #dcfce7 !important;
            border: 2px solid #22c55e !important;
            border-radius: 10px !important;
        }
        [data-testid="stAlert"][kind="success"] p,
        [data-testid="stAlert"][kind="success"] span {
            color: #14532d !important;
            font-weight: 600 !important;
        }

        /* Notif box custom */
        .notif-error {
            background-color: #fee2e2;
            border: 2px solid #ef4444;
            border-radius: 10px;
            padding: 0.75rem 1rem;
            color: #991b1b;
            font-weight: 600;
            font-size: 0.9rem;
            margin-top: 0.5rem;
            text-align: center;
        }
        .notif-success {
            background-color: #dcfce7;
            border: 2px solid #22c55e;
            border-radius: 10px;
            padding: 0.75rem 1rem;
            color: #14532d;
            font-weight: 600;
            font-size: 0.9rem;
            margin-top: 0.5rem;
            text-align: center;
        }
        .notif-warning {
            background-color: #fef9c3;
            border: 2px solid #eab308;
            border-radius: 10px;
            padding: 0.75rem 1rem;
            color: #713f12;
            font-weight: 600;
            font-size: 0.9rem;
            margin-top: 0.5rem;
            text-align: center;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

    col_left, col_center, col_right = st.columns([1, 1.4, 1])
    with col_center:
        st.markdown(
            """
            <div class="login-outer">
                <div class="login-logo-block">&#128202;</div>
                <div class="login-title">BI Analisis Pelanggan</div>
                <div class="login-subtitle">Masuk untuk mengakses dashboard analisis</div>
            </div>
            """,
            unsafe_allow_html=True
        )

        with st.form("form_login", clear_on_submit=False):
            username = st.text_input("Username", placeholder="Masukkan username Anda")
            password = st.text_input("Password", type="password", placeholder="Masukkan password Anda")
            submitted = st.form_submit_button("Masuk ke Dashboard", width="stretch")

        # Placeholder notifikasi pakai HTML langsung - dijamin kelihatan
        notif_area = st.empty()

        if submitted:
            if not username or not password:
                notif_area.markdown(
                    '<div class="notif-warning">⚠️ Username dan password tidak boleh kosong.</div>',
                    unsafe_allow_html=True
                )
            else:
                try:
                    success, full_name = verify_login(username, password)
                    if success:
                        notif_area.markdown(
                            '<div class="notif-success">✅ Login berhasil! Mengalihkan ke dashboard...</div>',
                            unsafe_allow_html=True
                        )
                        st.session_state["logged_in"] = True
                        st.session_state["username"] = username
                        st.session_state["full_name"] = full_name or username
                        st.rerun()
                    else:
                        notif_area.markdown(
                            '<div class="notif-error">❌ Username atau password salah. Periksa kembali dan coba lagi.</div>',
                            unsafe_allow_html=True
                        )
                except RuntimeError as e:
                    notif_area.markdown(
                        f'<div class="notif-error">⚠️ {str(e)}</div>',
                        unsafe_allow_html=True
                    )