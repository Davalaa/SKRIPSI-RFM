import streamlit as st
import altair as alt
from src.ui import page_header, metric_card, section_title, insight_box
from src.utils import format_rupiah
from src.classification import predict_segment, get_tree_rules


def show(df_segmented, cluster_summary, model, feature_importance):

    page_header(
        "Prediksi Segmen Pelanggan",
        "Prediksi segmen pelanggan menggunakan Decision Tree berdasarkan nilai Recency, Frequency, dan Monetary."
    )

    # =========================
    # Konsep Prediksi
    # =========================
    section_title(
        "Konsep Prediksi",
        "Decision Tree digunakan untuk memprediksi segmen pelanggan berdasarkan nilai Recency, Frequency, dan Monetary."
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(
            """
            <div class="section-card">
                <div class="section-title">Input</div>
                <div class="section-desc">Nilai Recency, Frequency, dan Monetary dari pelanggan.</div>
                <span class="badge badge-blue">RFM Values</span>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:
        st.markdown(
            """
            <div class="section-card">
                <div class="section-title">Model</div>
                <div class="section-desc">Decision Tree mempelajari pola segmen dari hasil clustering KMeans.</div>
                <span class="badge badge-yellow">Decision Tree</span>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col3:
        st.markdown(
            """
            <div class="section-card">
                <div class="section-title">Output</div>
                <div class="section-desc">Sistem menghasilkan prediksi segmen pelanggan dan interpretasi bisnis.</div>
                <span class="badge badge-green">Predicted Segment</span>
            </div>
            """,
            unsafe_allow_html=True
        )

    insight_box(
        "Pengguna dapat memilih pelanggan dari data yang tersedia atau memasukkan nilai RFM secara manual. "
        "Sistem kemudian menampilkan prediksi segmen berdasarkan model Decision Tree yang dibentuk dari hasil segmentasi.",
        "info"
    )

    st.divider()

    # =========================
    # Input Prediksi
    # =========================
    section_title(
        "Prediksi Segmen Pelanggan",
        "Pilih pelanggan dari data atau masukkan nilai RFM secara manual untuk melihat segmen yang diprediksi."
    )

    prediction_mode = st.radio(
        "Pilih Mode Prediksi",
        ["Pilih Pelanggan dari Data", "Input Manual Nilai RFM"],
        horizontal=True
    )

    input_recency = None
    input_frequency = None
    input_monetary = None
    predict_clicked = False
    selected_customer = None

    if prediction_mode == "Pilih Pelanggan dari Data":
        customer_options = df_segmented["Nama Pelanggan"].sort_values().unique()
        selected_customer = st.selectbox("Pilih Pelanggan", customer_options)

        selected_row = df_segmented[df_segmented["Nama Pelanggan"] == selected_customer].iloc[0]

        input_recency = int(selected_row["Recency"])
        input_frequency = int(selected_row["Frequency"])
        input_monetary = int(selected_row["Monetary"])

        st.markdown(
            """<div class="section-desc" style="margin-bottom: 1rem;">
                Nilai RFM berikut diambil otomatis dari data pelanggan yang dipilih.
            </div>""",
            unsafe_allow_html=True
        )

        col_rfm1, col_rfm2, col_rfm3 = st.columns(3)
        with col_rfm1:
            metric_card("Recency", f"{input_recency} hari", "Hari sejak transaksi terakhir")
        with col_rfm2:
            metric_card("Frequency", f"{input_frequency} transaksi", "Jumlah transaksi pelanggan")
        with col_rfm3:
            metric_card("Monetary", format_rupiah(input_monetary), "Total nilai pembelian")

        predict_clicked = st.button("Prediksi Segmen Pelanggan")

    elif prediction_mode == "Input Manual Nilai RFM":
        col_input1, col_input2, col_input3 = st.columns(3)

        with col_input1:
            input_recency = st.number_input(
                "Recency (hari)", min_value=0, value=None, step=1,
                placeholder="Masukkan recency",
                help="Jumlah hari sejak transaksi terakhir pelanggan."
            )
        with col_input2:
            input_frequency = st.number_input(
                "Frequency (jumlah transaksi)", min_value=1, value=None, step=1,
                placeholder="Masukkan frequency",
                help="Jumlah transaksi pelanggan."
            )
        with col_input3:
            input_monetary = st.number_input(
                "Monetary (total pembelian)", min_value=0, value=None, step=100000,
                placeholder="Masukkan monetary",
                help="Total nilai pembelian pelanggan."
            )

        predict_clicked = st.button("Prediksi Segmen")

    if predict_clicked:
        if input_recency is None or input_frequency is None or input_monetary is None:
            insight_box(
                "Mohon isi nilai Recency, Frequency, dan Monetary terlebih dahulu.",
                "warning"
            )
        else:
            prediction_result = predict_segment(model, input_recency, input_frequency, input_monetary)

            if prediction_result == "High Value Customer":
                color = "green"
                recommendation_text = (
                    "Pertahankan hubungan dengan pelanggan ini melalui prioritas layanan, "
                    "program loyalitas, dan penawaran eksklusif."
                )
            elif prediction_result == "Potential Customer":
                color = "blue"
                recommendation_text = (
                    "Pelanggan ini berpotensi ditingkatkan melalui promosi terarah, follow-up, "
                    "atau penawaran bundling produk."
                )
            elif prediction_result == "Regular Customer":
                color = "yellow"
                recommendation_text = (
                    "Pelanggan ini memiliki aktivitas cukup stabil. Strategi yang cocok adalah "
                    "menjaga retensi dan mendorong peningkatan nilai transaksi."
                )
            else:
                color = "red"
                recommendation_text = (
                    "Pelanggan ini membutuhkan strategi reaktivasi, seperti reminder, promo khusus, "
                    "atau pendekatan ulang agar kembali bertransaksi."
                )

            customer_info_text = f"Pelanggan yang dianalisis: <b>{selected_customer}</b><br>" if selected_customer else ""

            st.markdown(
                f'<div class="section-card">'
                f'<div class="section-title">Hasil Prediksi Segmen</div>'
                f'<div class="section-desc">{customer_info_text}'
                f'Berdasarkan nilai RFM yang dianalisis, pelanggan diprediksi masuk ke segmen:</div>'
                f'<span class="badge badge-{color}" style="font-size: 0.95rem;">{prediction_result}</span>'
                f'<div style="margin-top: 1rem; color: #334155; line-height: 1.6;">'
                f'<b>Rekomendasi tindakan bisnis:</b><br>{recommendation_text}'
                f'</div>'
                f'</div>',
                unsafe_allow_html=True
            )

    st.divider()

    # =========================
    # Feature Importance
    # =========================
    section_title(
        "Kontribusi Fitur terhadap Prediksi Segmen",
        "Feature Importance menunjukkan seberapa besar peran masing-masing variabel RFM dalam menentukan segmen pelanggan."
    )

    fi_df = feature_importance.copy()
    fi_df["Importance_Pct"] = (fi_df["Importance"] * 100).round(2)

    chart_fi = (
        alt.Chart(fi_df)
        .mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6)
        .encode(
            x=alt.X("Feature:N", sort="-y", title=None, axis=alt.Axis(labelAngle=0)),
            y=alt.Y("Importance_Pct:Q", title="Kontribusi (%)", scale=alt.Scale(domain=[0, 100])),
            color=alt.Color(
                "Feature:N",
                scale=alt.Scale(
                    domain=["Recency", "Frequency", "Monetary"],
                    range=["#3b82f6", "#10b981", "#f59e0b"]
                ),
                legend=None
            ),
            tooltip=[
                alt.Tooltip("Feature:N", title="Fitur"),
                alt.Tooltip("Importance_Pct:Q", title="Kontribusi (%)", format=".2f")
            ]
        )
        .properties(height=320)
    )

    st.altair_chart(chart_fi, width="stretch")

    top_feature = fi_df.iloc[0]
    second_feature = fi_df.iloc[1]

    insight_box(
        f"Fitur paling dominan adalah <b>{top_feature['Feature']}</b> "
        f"dengan kontribusi <b>{top_feature['Importance_Pct']}%</b>, diikuti "
        f"<b>{second_feature['Feature']}</b> sebesar <b>{second_feature['Importance_Pct']}%</b>.",
        "info"
    )

    st.divider()

    # =========================
    # Export Hasil Prediksi Batch
    # =========================
    section_title(
        "Export Prediksi Segmen Seluruh Pelanggan",
        "Download hasil prediksi segmen untuk semua pelanggan dalam dataset menggunakan model Decision Tree."
    )

    import io

    batch_df = df_segmented[["Kode Pel.", "Nama Pelanggan", "Recency", "Frequency", "Monetary"]].copy()
    batch_df["Prediksi Segmen"] = batch_df.apply(
        lambda row: predict_segment(model, row["Recency"], row["Frequency"], row["Monetary"]),
        axis=1
    )

    output = io.BytesIO()
    with __import__("pandas").ExcelWriter(output, engine="xlsxwriter") as writer:
        batch_df.to_excel(writer, index=False, sheet_name="Prediksi Segmen")
    output.seek(0)

    st.download_button(
        label="⬇️ Download Excel Prediksi Segmen",
        data=output,
        file_name="prediksi_segmen_pelanggan.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        width="stretch"
    )

    st.divider()

    # =========================
    # Referensi Profil Segmen
    # =========================
    section_title(
        "Referensi Profil Segmen",
        "Ringkasan profil segmen digunakan untuk membantu membaca hasil prediksi."
    )

    reference_summary = cluster_summary.copy()
    reference_summary["Avg_Recency"] = reference_summary["Avg_Recency"].round(1)
    reference_summary["Avg_Frequency"] = reference_summary["Avg_Frequency"].round(1)
    reference_summary["Avg_Monetary_Display"] = reference_summary["Avg_Monetary"].apply(format_rupiah)

    for _, row in reference_summary.iterrows():
        segment = row["Segment_KMeans"]

        if segment == "High Value Customer":
            color = "green"
            desc = "Pelanggan bernilai tinggi dengan kontribusi pendapatan paling besar."
        elif segment == "Potential Customer":
            color = "blue"
            desc = "Pelanggan dengan potensi untuk ditingkatkan menjadi pelanggan bernilai tinggi."
        elif segment == "Regular Customer":
            color = "yellow"
            desc = "Pelanggan dengan pola transaksi cukup stabil namun belum dominan."
        else:
            color = "red"
            desc = "Pelanggan dengan aktivitas dan nilai transaksi relatif rendah."

        st.markdown(
            f"""
            <div class="section-card">
                <div class="section-title">{segment}</div>
                <div class="section-desc">{desc}</div>
                <span class="badge badge-{color}">Avg Recency: {row['Avg_Recency']} hari</span>
                <span class="badge badge-{color}">Avg Frequency: {row['Avg_Frequency']} transaksi</span>
                <span class="badge badge-{color}">Avg Monetary: {row['Avg_Monetary_Display']}</span>
                <span class="badge badge-{color}">Jumlah Pelanggan: {row['Jumlah_Customer']}</span>
            </div>
            """,
            unsafe_allow_html=True
        )
