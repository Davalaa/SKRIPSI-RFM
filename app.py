import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st

from src.preprocessing import load_data, create_transaction_data
from src.rfm import calculate_rfm, score_range_table
from src.clustering import perform_kmeans_segmentation, evaluate_kmeans_clusters
from src.classification import train_decision_tree, predict_segment
from src.utils import format_rupiah, format_number, format_display_dataframe
from src.association import generate_association_rules
from src.ui import load_css, page_header, metric_card, section_title, insight_box, badge

from page_modules import executive, dashboard, rfm, segmentation, prediction, recommendation
from page_modules import login

st.set_page_config(
    page_title="BI Analisis Pelanggan",
    layout="wide"
)

load_css()

# =========================
# Auth Gate
# =========================
if not st.session_state.get("logged_in", False):
    st.markdown(
        """
        <style>
        [data-testid="stSidebar"] { display: none !important; }
        [data-testid="collapsedControl"] { display: none !important; }
        section[data-testid="stSidebarNav"] { display: none !important; }
        </style>
        """,
        unsafe_allow_html=True
    )
    login.show()
    st.stop()

# =========================
# Sidebar
# =========================
st.sidebar.markdown(
    """
    <div class="sidebar-title">BI Analisis Pelanggan</div>
    <div class="sidebar-subtitle">
        Analisis transaksi untuk memahami pelanggan, membentuk segmentasi, memprediksi segmen, dan memberikan rekomendasi produk.
    </div>
    """,
    unsafe_allow_html=True
)

full_name = st.session_state.get("full_name", "User")
st.sidebar.markdown(
    f"""
    <div style="
        background: #1e293b;
        border: 1px solid #334155;
        border-radius: 10px;
        padding: 0.6rem 0.85rem;
        margin-bottom: 0.75rem;
        font-size: 0.82rem;
        color: #94a3b8 !important;
    ">
        Masuk sebagai<br>
        <span style="color: #f1f5f9 !important; font-weight: 700;">{full_name}</span>
    </div>
    """,
    unsafe_allow_html=True
)

if st.sidebar.button("Keluar", use_container_width=True):
    st.session_state.clear()
    st.rerun()

st.sidebar.markdown("---")
st.sidebar.markdown("### Sumber Data")

data_source = st.sidebar.radio(
    "Pilih sumber data:",
    ["Data Default", "Upload Excel"]
)

uploaded_file = None

if data_source == "Upload Excel":
    uploaded_file = st.sidebar.file_uploader(
        "Upload file Excel transaksi",
        type=["xlsx", "xls"]
    )

st.sidebar.markdown("---")

with st.sidebar.expander("Panduan Singkat"):
    st.markdown(
        """
        **Alur penggunaan aplikasi:**
        1. Pilih sumber data.
        2. Buka Ringkasan Eksekutif untuk melihat hasil utama.
        3. Gunakan Dashboard Utama untuk melihat kondisi transaksi.
        4. Gunakan Analisis RFM untuk memahami perilaku pelanggan.
        5. Gunakan Segmentasi Pelanggan untuk melihat kelompok pelanggan.
        6. Gunakan Prediksi Segmen untuk memprediksi kategori pelanggan.
        7. Gunakan Rekomendasi Produk untuk melihat pola pembelian produk.
        """
    )

with st.sidebar.expander("Penjelasan Metode"):
    st.markdown(
        """
        **RFM** digunakan untuk menilai pelanggan berdasarkan:
        - Recency: seberapa baru pelanggan bertransaksi.
        - Frequency: seberapa sering pelanggan bertransaksi.
        - Monetary: seberapa besar nilai pembelian pelanggan.

        **KMeans** digunakan untuk mengelompokkan pelanggan.
        **Decision Tree** digunakan untuk memprediksi segmen pelanggan.
        **Association Rules** digunakan untuk menemukan produk yang sering dibeli bersamaan.
        """
    )

menu = st.sidebar.selectbox(
    "Pilih Halaman",
    [
        "Ringkasan Eksekutif",
        "Dashboard Utama",
        "Analisis RFM",
        "Segmentasi Pelanggan",
        "Prediksi Segmen",
        "Rekomendasi Produk"
    ]
)

# =========================
# Load Data
# =========================
@st.cache_data
def get_data(data_source, uploaded_file):
    if data_source == "Upload Excel":
        df = load_data(uploaded_file)
    else:
        df = load_data("data/raw/Dataset Rekap.xlsx")
    df_transaksi = create_transaction_data(df)
    df_rfm = calculate_rfm(df_transaksi)
    return df, df_transaksi, df_rfm

try:
    if data_source == "Upload Excel" and uploaded_file is None:
        st.warning("Silakan upload file Excel terlebih dahulu.")
        st.stop()

    df, df_transaksi, df_rfm = get_data(data_source, uploaded_file)

    if data_source == "Upload Excel":
        st.sidebar.success("File Excel berhasil dimuat.")
    else:
        st.sidebar.info("Menggunakan data default.")

except Exception as e:
    st.error(f"Terjadi kesalahan saat membaca data: {e}")
    st.stop()

@st.cache_data
def get_segmentation_result(df_rfm):
    df_segmented, cluster_summary = perform_kmeans_segmentation(
        df_rfm, n_clusters=4, save_model=False
    )
    return df_segmented, cluster_summary

@st.cache_data
def get_prediction_model(df_segmented):
    model, accuracy, report, cm, labels, feature_importance = train_decision_tree(
        df_segmented, save_model=False
    )
    return model, accuracy, report, cm, labels, feature_importance

df_segmented, cluster_summary = get_segmentation_result(df_rfm)
model, accuracy, report, cm, labels, feature_importance = get_prediction_model(df_segmented)

df_transaksi_display = format_display_dataframe(df_transaksi)
df_item_display = format_display_dataframe(df)

r_range = score_range_table(df_rfm, "Recency", "R_Score", "Recency")
f_range = score_range_table(df_rfm, "Frequency", "F_Score", "Frequency")
m_range = score_range_table(df_rfm, "Monetary", "M_Score", "Monetary")

m_range_display = m_range.copy()
m_range_display["Minimum"] = m_range_display["Minimum"].apply(format_rupiah)
m_range_display["Maksimum"] = m_range_display["Maksimum"].apply(format_rupiah)

# =========================
# Routing
# =========================
if menu == "Ringkasan Eksekutif":
    executive.show(df, df_transaksi, df_rfm, df_segmented, cluster_summary, feature_importance)

elif menu == "Dashboard Utama":
    dashboard.show(df, df_transaksi, df_item_display, df_transaksi_display)

elif menu == "Analisis RFM":
    rfm.show(df_rfm, r_range, f_range, m_range_display)

elif menu == "Segmentasi Pelanggan":
    segmentation.show(df_rfm, df_segmented, cluster_summary)

elif menu == "Prediksi Segmen":
    prediction.show(df_segmented, cluster_summary, model, feature_importance)

elif menu == "Rekomendasi Produk":
    recommendation.show(df)
