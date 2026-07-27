import streamlit as st
import altair as alt
from src.ui import page_header, metric_card, section_title, insight_box
from src.utils import format_rupiah
from src.clustering import evaluate_kmeans_clusters


def show(df_rfm, df_segmented, cluster_summary):

    df_cluster = df_segmented

    page_header(
        "Segmentasi Pelanggan",
        "Pengelompokan pelanggan menggunakan KMeans berdasarkan nilai Recency, Frequency, dan Monetary agar pelanggan dengan karakteristik serupa dapat dianalisis bersama."
    )

    # =========================
    # Konsep Segmentasi
    # =========================
    section_title(
        "Konsep Segmentasi",
        "KMeans digunakan untuk mengelompokkan pelanggan berdasarkan kemiripan nilai RFM setelah data distandarisasi."
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(
            """
            <div class="section-card">
                <div class="section-title">Input</div>
                <div class="section-desc">Data pelanggan berupa nilai Recency, Frequency, dan Monetary.</div>
                <span class="badge badge-blue">RFM Features</span>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:
        st.markdown(
            """
            <div class="section-card">
                <div class="section-title">Process</div>
                <div class="section-desc">Data distandarisasi menggunakan StandardScaler, lalu diproses menggunakan KMeans.</div>
                <span class="badge badge-yellow">KMeans</span>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col3:
        st.markdown(
            """
            <div class="section-card">
                <div class="section-title">Output</div>
                <div class="section-desc">Pelanggan dikelompokkan menjadi 4 segment bisnis yang mudah diinterpretasikan.</div>
                <span class="badge badge-green">Customer Segment</span>
            </div>
            """,
            unsafe_allow_html=True
        )

    insight_box(
        "StandardScaler digunakan karena nilai Monetary jauh lebih besar dibanding Recency dan Frequency. "
        "Tanpa standardisasi, proses clustering dapat terlalu didominasi oleh variabel Monetary.",
        "info"
    )

    st.divider()

    # =========================
    # Evaluasi Cluster
    # =========================
    section_title(
        "Evaluasi Jumlah Cluster",
        "Evaluasi dilakukan menggunakan Elbow Method dan Silhouette Score untuk melihat kualitas pemisahan cluster."
    )

    cluster_evaluation = evaluate_kmeans_clusters(df_rfm).copy()
    cluster_evaluation["Inertia"] = cluster_evaluation["Inertia"].round(4)
    cluster_evaluation["Silhouette_Score"] = cluster_evaluation["Silhouette_Score"].round(4)

    selected_k = 4
    selected_row = cluster_evaluation[cluster_evaluation["Jumlah_Cluster"] == selected_k].iloc[0]
    best_silhouette_row = cluster_evaluation.loc[cluster_evaluation["Silhouette_Score"].idxmax()]

    col_eval1, col_eval2, col_eval3 = st.columns(3)

    with col_eval1:
        metric_card("Cluster Digunakan", f"{selected_k} cluster", "Disesuaikan dengan kebutuhan segmentasi bisnis")
    with col_eval2:
        metric_card("Silhouette Score K=4", f"{selected_row['Silhouette_Score']:.3f}", "Semakin mendekati 1 semakin baik")
    with col_eval3:
        metric_card("Silhouette Tertinggi", f"{best_silhouette_row['Silhouette_Score']:.3f}", f"K = {int(best_silhouette_row['Jumlah_Cluster'])}")

    insight_box(
        "Nilai Silhouette tertinggi menunjukkan kualitas pemisahan cluster secara matematis. "
        "Namun, aplikasi ini menggunakan 4 cluster karena hasilnya lebih mudah diinterpretasikan untuk kebutuhan bisnis, "
        "yaitu High Value Customer, Potential Customer, Regular Customer, dan Low Value Customer.",
        "info"
    )

    chart_elbow = (
        alt.Chart(cluster_evaluation)
        .mark_line(point=True)
        .encode(
            x=alt.X("Jumlah_Cluster:O", title="Jumlah Cluster"),
            y=alt.Y("Inertia:Q", title="Inertia"),
            tooltip=[
                alt.Tooltip("Jumlah_Cluster:O", title="Jumlah Cluster"),
                alt.Tooltip("Inertia:Q", title="Inertia")
            ]
        )
        .properties(height=320)
    )

    chart_silhouette = (
        alt.Chart(cluster_evaluation)
        .mark_line(point=True)
        .encode(
            x=alt.X("Jumlah_Cluster:O", title="Jumlah Cluster"),
            y=alt.Y("Silhouette_Score:Q", title="Silhouette Score"),
            tooltip=[
                alt.Tooltip("Jumlah_Cluster:O", title="Jumlah Cluster"),
                alt.Tooltip("Silhouette_Score:Q", title="Silhouette Score")
            ]
        )
        .properties(height=320)
    )

    tab_elbow, tab_silhouette, tab_eval_table = st.tabs(["Elbow Method", "Silhouette Score", "Tabel Evaluasi"])

    with tab_elbow:
        st.altair_chart(chart_elbow, width="stretch")
    with tab_silhouette:
        st.altair_chart(chart_silhouette, width="stretch")
    with tab_eval_table:
        st.dataframe(cluster_evaluation, width="stretch")

    insight_box(
        f"Pada aplikasi ini digunakan <b>4 cluster</b> agar hasil segmentasi dapat diterjemahkan menjadi "
        f"<b>High Value Customer</b>, <b>Potential Customer</b>, <b>Regular Customer</b>, dan "
        f"<b>Low Value Customer</b>. Nilai Silhouette Score untuk 4 cluster adalah "
        f"<b>{selected_row['Silhouette_Score']:.3f}</b>.",
        "warning"
    )

    st.divider()

    # =========================
    # Profil Segment
    # =========================
    section_title(
        "Profil Segment Pelanggan",
        "Ringkasan karakteristik setiap segment berdasarkan rata-rata Recency, Frequency, Monetary, dan jumlah pelanggan."
    )

    cluster_summary_display = cluster_summary.copy()
    cluster_summary_display["Avg_Recency"] = cluster_summary_display["Avg_Recency"].round(1)
    cluster_summary_display["Avg_Frequency"] = cluster_summary_display["Avg_Frequency"].round(1)
    cluster_summary_display["Avg_Monetary_Raw"] = cluster_summary_display["Avg_Monetary"]
    cluster_summary_display["Avg_Monetary"] = cluster_summary_display["Avg_Monetary"].apply(format_rupiah)
    cluster_summary_display["Rank_Score"] = cluster_summary_display["Rank_Score"].round(1)

    for _, row in cluster_summary_display.iterrows():
        segment = row["Segment_KMeans"]

        if segment == "High Value Customer":
            color = "green"
            desc = "Pelanggan bernilai tertinggi dengan kontribusi pembelian paling kuat."
        elif segment == "Potential Customer":
            color = "blue"
            desc = "Pelanggan potensial yang masih bisa ditingkatkan menjadi pelanggan bernilai tinggi."
        elif segment == "Regular Customer":
            color = "yellow"
            desc = "Pelanggan dengan aktivitas cukup stabil, tetapi kontribusi belum maksimal."
        else:
            color = "red"
            desc = "Pelanggan dengan nilai transaksi atau aktivitas pembelian relatif rendah."

        st.markdown(
            f"""
            <div class="section-card">
                <div class="section-title">{segment}</div>
                <div class="section-desc">{desc}</div>
                <span class="badge badge-{color}">Avg Recency: {row['Avg_Recency']} hari</span>
                <span class="badge badge-{color}">Avg Frequency: {row['Avg_Frequency']} transaksi</span>
                <span class="badge badge-{color}">Avg Monetary: {row['Avg_Monetary']}</span>
                <span class="badge badge-{color}">Customer: {row['Jumlah_Customer']}</span>
            </div>
            """,
            unsafe_allow_html=True
        )

    with st.expander("Lihat Tabel Ringkasan Cluster"):
        display_cols = ["Cluster", "Avg_Recency", "Avg_Frequency", "Avg_Monetary", "Jumlah_Customer", "Rank_Score", "Segment_KMeans"]
        st.dataframe(cluster_summary_display[display_cols], width="stretch")

    st.divider()

    # =========================
    # Distribusi KMeans
    # =========================
    section_title(
        "Distribusi Segmentasi KMeans",
        "Jumlah pelanggan pada setiap segment hasil clustering."
    )

    segment_distribution_df = (
        df_cluster["Segment_KMeans"].value_counts().reset_index()
    )
    segment_distribution_df.columns = ["Segment", "Jumlah Customer"]

    chart_segment_kmeans = (
    alt.Chart(segment_distribution_df)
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
            legend=None
        ),
        tooltip=[
            alt.Tooltip("Segment:N", title="Segment"),
            alt.Tooltip("Jumlah Customer:Q", title="Jumlah Customer")
        ]
    )
    .properties(height=340)
)

    st.altair_chart(chart_segment_kmeans, width="stretch")

    dominant_segment = segment_distribution_df.iloc[0]["Segment"]
    dominant_count = segment_distribution_df.iloc[0]["Jumlah Customer"]

    insight_box(
        f"Segment dengan jumlah customer terbanyak adalah <b>{dominant_segment}</b> "
        f"dengan jumlah <b>{dominant_count} customer</b>.",
        "success"
    )

    st.divider()

    # =========================
    # Perbandingan RFM vs KMeans
    # =========================
    section_title(
        "Perbandingan RFM Segment dan KMeans Segment",
        "Perbandingan ini menunjukkan perbedaan hasil segmentasi berbasis aturan skor RFM dengan hasil clustering berbasis kemiripan pola data."
    )

    comparison = (
        df_cluster.groupby(["RFM_Segment", "Segment_KMeans"])
        .size()
        .reset_index(name="Jumlah_Customer")
    )

    chart_comparison = (
        alt.Chart(comparison)
        .mark_bar()
        .encode(
            x=alt.X("RFM_Segment:N", title="RFM Segment", axis=alt.Axis(labelAngle=0)),
            y=alt.Y("Jumlah_Customer:Q", title="Jumlah Customer"),
            color=alt.Color("Segment_KMeans:N", title="KMeans Segment"),
            tooltip=[
                alt.Tooltip("RFM_Segment:N", title="RFM Segment"),
                alt.Tooltip("Segment_KMeans:N", title="KMeans Segment"),
                alt.Tooltip("Jumlah_Customer:Q", title="Jumlah Customer")
            ]
        )
        .properties(height=360)
    )

    st.altair_chart(chart_comparison, width="stretch")

    with st.expander("Lihat Tabel Perbandingan Segment"):
        st.dataframe(comparison, width="stretch")

    insight_box(
        "Perbedaan antara RFM Segment dan KMeans Segment adalah hal yang wajar. "
        "RFM Segment dibentuk berdasarkan aturan skor, sedangkan KMeans membentuk kelompok berdasarkan kemiripan nilai RFM pada data.",
        "warning"
    )

    st.divider()

    # =========================
    # Rata-rata Monetary per Segment
    # =========================
    section_title(
        "Rata-rata Monetary per Segment",
        "Perbandingan kontribusi nilai pembelian rata-rata pada setiap segment pelanggan."
    )

    monetary_per_segment_df = (
        df_cluster.groupby("Segment_KMeans", as_index=False)["Monetary"]
        .mean()
        .sort_values("Monetary", ascending=False)
    )

    chart_monetary_segment = (
    alt.Chart(monetary_per_segment_df)
    .mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6)
    .encode(
        x=alt.X("Segment_KMeans:N", sort="-y", title=None, axis=alt.Axis(labelAngle=0)),
        y=alt.Y("Monetary:Q", title="Rata-rata Monetary", axis=alt.Axis(format=",.0f")),
        color=alt.Color(
            "Segment_KMeans:N",
            scale=alt.Scale(
                domain=["High Value Customer", "Potential Customer", "Regular Customer", "Low Value Customer"],
                range=["#22c55e", "#3b82f6", "#f59e0b", "#ef4444"]
            ),
            legend=None
        ),
        tooltip=[
            alt.Tooltip("Segment_KMeans:N", title="Segment"),
            alt.Tooltip("Monetary:Q", title="Avg Monetary", format=",.0f")
        ]
    )
    .properties(height=340)
)

    st.altair_chart(chart_monetary_segment, width="stretch")

    st.divider()

    # =========================
    # Detail Customer
    # =========================
    section_title(
        "Detail Customer Hasil Clustering",
        "Tabel detail hasil segmentasi setiap pelanggan berdasarkan metode KMeans."
    )

    detail_cluster = df_cluster[[
        "Kode Pel.", "Nama Pelanggan", "Recency", "Frequency", "Monetary",
        "RFM_Score", "RFM_Total", "RFM_Segment", "Cluster", "Segment_KMeans"
    ]].copy()
    detail_cluster["Monetary"] = detail_cluster["Monetary"].apply(format_rupiah)

    with st.expander("Lihat Detail Seluruh Customer"):
        st.dataframe(detail_cluster, width="stretch")
    
    # =========================
    # Download Hasil Segmentasi
    # =========================
    section_title(
        "Export Hasil Segmentasi",
        "Download data hasil segmentasi pelanggan dalam format CSV untuk keperluan analisis lanjutan atau pelaporan."
    )

    export_df = df_cluster[[
        "Kode Pel.", "Nama Pelanggan", "Recency", "Frequency", "Monetary",
        "RFM_Score", "RFM_Segment", "Cluster", "Segment_KMeans"
    ]].copy()

    csv_data = export_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="⬇️ Download CSV Hasil Segmentasi",
        data=csv_data,
        file_name="hasil_segmentasi_pelanggan.csv",
        mime="text/csv",
        width="stretch"
    )

    insight_box(
        "File CSV berisi data lengkap hasil segmentasi setiap pelanggan termasuk nilai RFM, "
        "skor RFM, segment berbasis scoring, dan segment hasil KMeans Clustering.",
        "info"
    )
