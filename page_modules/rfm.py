import streamlit as st
import altair as alt
from src.ui import page_header, metric_card, section_title, insight_box
from src.utils import format_rupiah, format_number


def shorten_text(text, max_length=28):
    text = str(text)
    if len(text) <= max_length:
        return text
    return text[:max_length] + "..."


def show(df_rfm, r_range, f_range, m_range_display):

    page_header(
        "Analisis RFM",
        "Analisis perilaku pelanggan berdasarkan waktu transaksi terakhir, jumlah transaksi, dan total nilai pembelian."
    )

    avg_recency = df_rfm["Recency"].mean()
    avg_frequency = df_rfm["Frequency"].mean()
    avg_monetary = df_rfm["Monetary"].mean()
    best_recency = df_rfm["Recency"].min()
    max_frequency = df_rfm["Frequency"].max()
    max_monetary = df_rfm["Monetary"].max()

    # =========================
    # Ringkasan RFM
    # =========================
    section_title(
        "Ringkasan RFM",
        "RFM digunakan untuk menilai pelanggan berdasarkan kapan terakhir transaksi, seberapa sering transaksi, dan total nilai pembelian."
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        metric_card("Rata-rata Recency", f"{avg_recency:.1f} hari", f"Terbaik: {best_recency:.0f} hari")
    with col2:
        metric_card("Rata-rata Frequency", f"{avg_frequency:.1f} transaksi", f"Tertinggi: {max_frequency:.0f} transaksi")
    with col3:
        metric_card("Rata-rata Monetary", format_rupiah(avg_monetary), f"Tertinggi: {format_rupiah(max_monetary)}")

    insight_box(
        "Interpretasi utama RFM: <b>Recency semakin kecil semakin baik</b>, sedangkan "
        "<b>Frequency dan Monetary semakin besar semakin baik</b>. Kombinasi ketiganya digunakan "
        "untuk membentuk skor dan segmentasi pelanggan.",
        "info"
    )

    st.divider()

    # =========================
    # Landasan Skor RFM
    # =========================
    section_title(
        "Landasan Skor RFM",
        "Skor RFM dibentuk menggunakan pembagian quintile, yaitu membagi pelanggan ke dalam 5 kelompok berdasarkan nilai masing-masing variabel."
    )

    col_r, col_f, col_m = st.columns(3)

    with col_r:
        st.markdown(
            """
            <div class="section-card">
                <div class="section-title">Recency</div>
                <div class="section-desc">Mengukur jarak hari sejak transaksi terakhir pelanggan. Nilai lebih kecil berarti pelanggan lebih baru bertransaksi.</div>
                <span class="badge badge-green">Lebih kecil lebih baik</span>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col_f:
        st.markdown(
            """
            <div class="section-card">
                <div class="section-title">Frequency</div>
                <div class="section-desc">Mengukur jumlah transaksi yang dilakukan pelanggan. Nilai lebih besar menunjukkan pelanggan lebih aktif.</div>
                <span class="badge badge-blue">Lebih besar lebih baik</span>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col_m:
        st.markdown(
            """
            <div class="section-card">
                <div class="section-title">Monetary</div>
                <div class="section-desc">Mengukur total nilai pembelian pelanggan. Nilai lebih besar menunjukkan kontribusi revenue lebih tinggi.</div>
                <span class="badge badge-yellow">Lebih besar lebih baik</span>
            </div>
            """,
            unsafe_allow_html=True
        )

    with st.expander("Lihat Detail Batas Skor RFM"):
        tab1, tab2, tab3 = st.tabs(["Recency", "Frequency", "Monetary"])
        with tab1:
            st.dataframe(r_range, width="stretch")
        with tab2:
            st.dataframe(f_range, width="stretch")
        with tab3:
            st.dataframe(m_range_display, width="stretch")

    st.divider()

    # =========================
    # Distribusi Segmentasi RFM
    # =========================
    section_title(
        "Distribusi Segmentasi RFM",
        "Jumlah pelanggan pada setiap segment berdasarkan hasil scoring RFM."
    )

    segment_count_df = (
        df_rfm["RFM_Segment"]
        .value_counts()
        .reset_index()
    )
    segment_count_df.columns = ["Segment", "Jumlah Customer"]

    chart_segment = (
    alt.Chart(segment_count_df)
    .mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6)
    .encode(
        x=alt.X("Segment:N", sort="-y", title=None, axis=alt.Axis(labelAngle=0)),
        y=alt.Y("Jumlah Customer:Q", title="Jumlah Customer"),
        color=alt.Color(
            "Segment:N",
            scale=alt.Scale(
                domain=["High Value Customer", "Potential Customer", "Regular Customer", "Low Value Customer"],
                range=["#22c55e", "#3b82f6", "#f59e0b", "#ef4444"]
            ),
            legend=alt.Legend(title="Segment RFM")
        ),
        tooltip=[
            alt.Tooltip("Segment:N", title="Segment"),
            alt.Tooltip("Jumlah Customer:Q", title="Jumlah Customer")
        ]
    )
    .properties(height=360)
)

    st.altair_chart(chart_segment, width="stretch")

    dominant_segment = segment_count_df.iloc[0]["Segment"]
    dominant_count = segment_count_df.iloc[0]["Jumlah Customer"]

    insight_box(
        f"Segment pelanggan terbanyak berdasarkan RFM adalah <b>{dominant_segment}</b> "
        f"dengan jumlah <b>{dominant_count} pelanggan</b>.",
        "success"
    )

    st.divider()

    # =========================
    # Top 10 Customer Monetary
    # =========================
    section_title(
        "Top 10 Customer Berdasarkan Monetary",
        "Daftar pelanggan dengan kontribusi nilai pembelian terbesar."
    )

    top_monetary_raw = (
        df_rfm.sort_values("Monetary", ascending=False)
        .head(10)
        .copy()
    )

    top_monetary_chart_df = top_monetary_raw[
        ["Nama Pelanggan", "Monetary", "Frequency", "Recency", "RFM_Segment"]
    ].copy()

    top_monetary_chart_df["Nama Singkat"] = top_monetary_chart_df["Nama Pelanggan"].apply(shorten_text)

    chart_top_monetary = (
        alt.Chart(top_monetary_chart_df)
        .mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6)
        .encode(
            x=alt.X("Nama Singkat:N", sort="-y", title=None, axis=alt.Axis(labelAngle=0)),
            y=alt.Y("Monetary:Q", title="Monetary", axis=alt.Axis(format=",.0f")),
            tooltip=[
                alt.Tooltip("Nama Pelanggan:N", title="Customer"),
                alt.Tooltip("Monetary:Q", title="Monetary", format=",.0f"),
                alt.Tooltip("Frequency:Q", title="Frequency"),
                alt.Tooltip("Recency:Q", title="Recency"),
                alt.Tooltip("RFM_Segment:N", title="Segment")
            ]
        )
        .properties(height=360)
    )

    st.altair_chart(chart_top_monetary, width="stretch")

    top_monetary_table = top_monetary_raw[
        ["Kode Pel.", "Nama Pelanggan", "Recency", "Frequency", "Monetary", "RFM_Segment"]
    ].copy()
    top_monetary_table["Monetary"] = top_monetary_table["Monetary"].apply(format_rupiah)

    with st.expander("Lihat Tabel Top 10 Customer"):
        st.dataframe(top_monetary_table, width="stretch")

    insight_box(
        f"Pelanggan dengan nilai Monetary tertinggi adalah <b>{top_monetary_raw.iloc[0]['Nama Pelanggan']}</b> "
        f"dengan total pembelian <b>{format_rupiah(top_monetary_raw.iloc[0]['Monetary'])}</b>.",
        "info"
    )

    st.divider()

    # =========================
    # Detail RFM Customer
    # =========================
    section_title(
        "Detail RFM Customer",
        "Tabel detail nilai RFM, skor RFM, dan segmentasi setiap pelanggan."
    )

    detail_rfm = df_rfm[[
        "Kode Pel.", "Nama Pelanggan", "Recency", "Frequency", "Monetary",
        "R_Score", "F_Score", "M_Score", "RFM_Score", "RFM_Total", "RFM_Segment"
    ]].copy()
    detail_rfm["Monetary"] = detail_rfm["Monetary"].apply(format_rupiah)

    with st.expander("Lihat Detail Seluruh Customer"):
        st.dataframe(detail_rfm, width="stretch")

    st.divider()

    # =========================
    # Visualisasi Distribusi RFM
    # =========================
    section_title(
        "Visualisasi Distribusi RFM",
        "Distribusi nilai Recency, Frequency, dan Monetary untuk melihat pola perilaku pelanggan."
    )

    tab_recency, tab_frequency, tab_monetary = st.tabs(
        ["Distribusi Recency", "Distribusi Frequency", "Top Monetary"]
    )

    with tab_recency:
        recency_dist = (
            df_rfm["Recency"].value_counts().sort_index().reset_index()
        )
        recency_dist.columns = ["Recency", "Jumlah Customer"]
        chart_recency = (
            alt.Chart(recency_dist)
            .mark_bar()
            .encode(
                x=alt.X("Recency:Q", title="Recency (hari)"),
                y=alt.Y("Jumlah Customer:Q", title="Jumlah Customer"),
                tooltip=[
                    alt.Tooltip("Recency:Q", title="Recency"),
                    alt.Tooltip("Jumlah Customer:Q", title="Jumlah Customer")
                ]
            )
            .properties(height=320)
        )
        st.altair_chart(chart_recency, width="stretch")

    with tab_frequency:
        frequency_dist = (
            df_rfm["Frequency"].value_counts().sort_index().reset_index()
        )
        frequency_dist.columns = ["Frequency", "Jumlah Customer"]
        chart_frequency = (
            alt.Chart(frequency_dist)
            .mark_bar()
            .encode(
                x=alt.X("Frequency:Q", title="Frequency"),
                y=alt.Y("Jumlah Customer:Q", title="Jumlah Customer"),
                tooltip=[
                    alt.Tooltip("Frequency:Q", title="Frequency"),
                    alt.Tooltip("Jumlah Customer:Q", title="Jumlah Customer")
                ]
            )
            .properties(height=320)
        )
        st.altair_chart(chart_frequency, width="stretch")

    with tab_monetary:
        st.altair_chart(chart_top_monetary, width="stretch")

    st.divider()

    # =========================
    # Export Data RFM
    # =========================
    section_title(
        "Export Data RFM",
        "Download hasil analisis RFM seluruh pelanggan dalam format Excel."
    )

    import io
    export_rfm = df_rfm[[
        "Kode Pel.", "Nama Pelanggan", "Recency", "Frequency", "Monetary",
        "R_Score", "F_Score", "M_Score", "RFM_Score", "RFM_Total", "RFM_Segment"
    ]].copy()

    output = io.BytesIO()
    with __import__("pandas").ExcelWriter(output, engine="xlsxwriter") as writer:
        export_rfm.to_excel(writer, index=False, sheet_name="Analisis RFM")
    output.seek(0)

    st.download_button(
        label="⬇️ Download Excel Analisis RFM",
        data=output,
        file_name="analisis_rfm_pelanggan.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        width="stretch"
    )
