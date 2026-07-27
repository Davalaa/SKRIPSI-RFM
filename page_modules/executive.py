import streamlit as st
import altair as alt
from src.ui import page_header, metric_card, section_title, insight_box
from src.utils import format_rupiah, format_number
from src.association import generate_association_rules


def show(df, df_transaksi, df_rfm, df_segmented, cluster_summary, feature_importance):

    page_header(
        "Ringkasan Eksekutif",
        "Ringkasan utama hasil analisis Business Intelligence berdasarkan data transaksi, segmentasi pelanggan, prediksi segmen, dan rekomendasi produk."
    )

    total_transaksi = df_transaksi["No Transaksi"].nunique()
    total_revenue = df_transaksi["Total Akhir"].sum()
    total_customer = df_transaksi["Kode Pel."].nunique()
    total_item = df["Nama Item"].nunique()

    periode_awal = df_transaksi["Tanggal"].min().strftime("%d %b %Y")
    periode_akhir = df_transaksi["Tanggal"].max().strftime("%d %b %Y")

    dominant_segment = (
        df_segmented["Segment_KMeans"]
        .value_counts()
        .idxmax()
    )

    dominant_segment_count = (
        df_segmented["Segment_KMeans"]
        .value_counts()
        .max()
    )

    top_customer = (
        df_segmented.sort_values("Monetary", ascending=False)
        .iloc[0]
    )

    summary_rules, summary_itemsets = generate_association_rules(
        df,
        min_support=0.02,
        min_confidence=0.30
    )

    # =========================
    # Ringkasan Utama
    # =========================
    section_title(
        "Ringkasan Utama",
        "Indikator utama yang menggambarkan kondisi data transaksi dan hasil analisis pelanggan."
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        metric_card("Total Revenue", format_rupiah(total_revenue), "Akumulasi penjualan")
    with col2:
        metric_card("Total Transaksi", format_number(total_transaksi), "Jumlah transaksi unik")
    with col3:
        metric_card("Total Customer", format_number(total_customer), "Jumlah pelanggan unik")
    with col4:
        metric_card("Produk Unik", format_number(total_item), "Jumlah item tercatat")

    insight_box(
        f"Data yang dianalisis mencakup periode <b>{periode_awal}</b> sampai <b>{periode_akhir}</b>. "
        f"Sistem BI ini digunakan untuk menganalisis pelanggan melalui RFM, segmentasi KMeans, "
        f"prediksi segment menggunakan Decision Tree, dan rekomendasi produk menggunakan Association Rules.",
        "info"
    )

    st.divider()

    # =========================
    # Temuan Bisnis Utama
    # =========================
    section_title(
        "Temuan Bisnis Utama",
        "Ringkasan hasil analisis yang dapat digunakan sebagai dasar pengambilan keputusan bisnis."
    )

    col_find1, col_find2 = st.columns(2)

    with col_find1:
        st.markdown(
            f"""
            <div class="section-card">
                <div class="section-title">Segment Dominan</div>
                <div class="section-desc">Segment pelanggan dengan jumlah terbanyak adalah:</div>
                <span class="badge badge-blue" style="font-size: 0.9rem;">{dominant_segment}</span>
                <div style="margin-top: 1rem; color: #334155;">
                    Jumlah pelanggan pada segment ini adalah <b>{dominant_segment_count}</b> customer.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col_find2:
        st.markdown(
            f"""
            <div class="section-card">
                <div class="section-title">Customer Bernilai Tertinggi</div>
                <div class="section-desc">Pelanggan dengan nilai pembelian tertinggi adalah:</div>
                <span class="badge badge-green" style="font-size: 0.9rem;">{top_customer["Nama Pelanggan"]}</span>
                <div style="margin-top: 1rem; color: #334155;">
                    Total Monetary: <b>{format_rupiah(top_customer["Monetary"])}</b>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.divider()

    # =========================
    # Ringkasan Segmentasi
    # =========================
    section_title(
        "Ringkasan Segmentasi Pelanggan",
        "Profil singkat segment pelanggan berdasarkan hasil KMeans Clustering."
    )

    segment_summary = cluster_summary.copy()
    segment_summary["Avg_Recency"] = segment_summary["Avg_Recency"].round(1)
    segment_summary["Avg_Frequency"] = segment_summary["Avg_Frequency"].round(1)
    segment_summary["Avg_Monetary_Display"] = segment_summary["Avg_Monetary"].apply(format_rupiah)

    for _, row in segment_summary.iterrows():
        segment = row["Segment_KMeans"]

        if segment == "High Value Customer":
            color = "green"
            desc = "Pelanggan prioritas dengan kontribusi nilai pembelian tertinggi."
        elif segment == "Potential Customer":
            color = "blue"
            desc = "Pelanggan yang masih berpotensi ditingkatkan nilainya."
        elif segment == "Regular Customer":
            color = "yellow"
            desc = "Pelanggan dengan aktivitas transaksi cukup stabil."
        else:
            color = "red"
            desc = "Pelanggan yang membutuhkan strategi reaktivasi."

        st.markdown(
            f"""
            <div class="section-card">
                <div class="section-title">{segment}</div>
                <div class="section-desc">{desc}</div>
                <span class="badge badge-{color}">Customer: {row['Jumlah_Customer']}</span>
                <span class="badge badge-{color}">Avg Recency: {row['Avg_Recency']} hari</span>
                <span class="badge badge-{color}">Avg Frequency: {row['Avg_Frequency']} transaksi</span>
                <span class="badge badge-{color}">Avg Monetary: {row['Avg_Monetary_Display']}</span>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.divider()

    # =========================
    # Ringkasan Rekomendasi Produk
    # =========================
    section_title(
        "Ringkasan Rekomendasi Produk",
        "Aturan asosiasi utama yang dapat digunakan untuk rekomendasi produk atau strategi cross-selling."
    )

    if summary_rules.empty:
        insight_box(
            "Belum ditemukan aturan asosiasi pada parameter default. "
            "Gunakan halaman Rekomendasi Produk untuk menyesuaikan parameter.",
            "warning"
        )
    else:
        summary_rules_display = summary_rules.copy()

        def format_itemset(x):
            if isinstance(x, str):
                return x
            return ", ".join(list(x))

        summary_rules_display["antecedents"] = summary_rules_display["antecedents"].apply(format_itemset)
        summary_rules_display["consequents"] = summary_rules_display["consequents"].apply(format_itemset)
        summary_rules_display["support"] = summary_rules_display["support"].round(4)
        summary_rules_display["confidence"] = summary_rules_display["confidence"].round(4)
        summary_rules_display["lift"] = summary_rules_display["lift"].round(4)

        for _, row in summary_rules_display.head(3).iterrows():
            st.markdown(
                f"""
                <div class="section-card">
                    <div class="section-title">Rekomendasi Produk</div>
                    <div class="section-desc">
                        Jika customer membeli <b>{row['antecedents']}</b>, maka sistem merekomendasikan
                        produk <b>{row['consequents']}</b>.
                    </div>
                    <span class="badge badge-blue">Support: {row['support']}</span>
                    <span class="badge badge-green">Confidence: {row['confidence']}</span>
                    <span class="badge badge-yellow">Lift: {row['lift']}</span>
                </div>
                """,
                unsafe_allow_html=True
            )

        insight_box(
            "Ringkasan ini hanya menampilkan aturan utama. "
            "Detail lengkap tersedia pada halaman Rekomendasi Produk.",
            "info"
        )

    st.divider()

    # =========================
    # Arahan Strategis
    # =========================
    section_title(
        "Arahan Strategis",
        "Rekomendasi tindakan yang dapat dilakukan berdasarkan hasil analisis BI."
    )

    col_action1, col_action2, col_action3 = st.columns(3)

    with col_action1:
        st.markdown(
            """
            <div class="section-card">
                <div class="section-title">Retensi Customer Bernilai Tinggi</div>
                <div class="section-desc">
                    Fokus mempertahankan High Value Customer melalui pelayanan prioritas,
                    penawaran khusus, dan relasi bisnis yang lebih personal.
                </div>
                <span class="badge badge-green">Retention</span>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col_action2:
        st.markdown(
            """
            <div class="section-card">
                <div class="section-title">Peningkatan Potential Customer</div>
                <div class="section-desc">
                    Dorong Potential Customer agar naik menjadi pelanggan bernilai tinggi
                    melalui promosi terarah dan rekomendasi produk yang relevan.
                </div>
                <span class="badge badge-blue">Growth</span>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col_action3:
        st.markdown(
            """
            <div class="section-card">
                <div class="section-title">Cross-Selling Produk</div>
                <div class="section-desc">
                    Gunakan association rules untuk membuat bundling produk,
                    rekomendasi pembelian, dan strategi penjualan tambahan.
                </div>
                <span class="badge badge-yellow">Recommendation</span>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.divider()

    # =========================
    # Export Ringkasan Eksekutif
    # =========================
    section_title(
        "Export Ringkasan Eksekutif",
        "Download laporan ringkasan eksekutif lengkap dalam satu file Excel multi-sheet."
    )

    import io

    segment_summary_export = segment_summary[[
        "Segment_KMeans", "Jumlah_Customer", "Avg_Recency", "Avg_Frequency", "Avg_Monetary_Display"
    ]].copy()
    segment_summary_export.columns = ["Segment", "Jumlah Customer", "Avg Recency (hari)", "Avg Frequency", "Avg Monetary"]

    kpi_data = {
        "Indikator": ["Total Revenue", "Total Transaksi", "Total Customer", "Produk Unik", "Periode Awal", "Periode Akhir"],
        "Nilai": [
            format_rupiah(total_revenue),
            format_number(total_transaksi),
            format_number(total_customer),
            format_number(total_item),
            periode_awal,
            periode_akhir
        ]
    }
    kpi_df = __import__("pandas").DataFrame(kpi_data)

    output = io.BytesIO()
    with __import__("pandas").ExcelWriter(output, engine="xlsxwriter") as writer:
        kpi_df.to_excel(writer, index=False, sheet_name="KPI Utama")
        segment_summary_export.to_excel(writer, index=False, sheet_name="Segmentasi Pelanggan")
        if not summary_rules.empty:
            rules_export = summary_rules_display[["antecedents", "consequents", "support", "confidence", "lift"]].copy()
            rules_export.to_excel(writer, index=False, sheet_name="Rekomendasi Produk")
    output.seek(0)

    st.download_button(
        label="⬇️ Download Excel Ringkasan Eksekutif",
        data=output,
        file_name="ringkasan_eksekutif_bi.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        width="stretch"
    )
