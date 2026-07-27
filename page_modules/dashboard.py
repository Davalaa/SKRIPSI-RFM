import streamlit as st
import altair as alt
from src.ui import page_header, metric_card, section_title, insight_box
from src.utils import format_rupiah, format_number


def shorten_text(text, max_length=28):
    text = str(text)
    if len(text) <= max_length:
        return text
    return text[:max_length] + "..."


def show(df, df_transaksi, df_item_display, df_transaksi_display):

    page_header(
        "Dashboard Utama",
        "Ringkasan performa bisnis berdasarkan data transaksi, pendapatan pelanggan, tren bulanan, dan kualitas data yang digunakan untuk analisis."
    )

    total_transaksi = df_transaksi["No Transaksi"].nunique()
    total_revenue = df_transaksi["Total Akhir"].sum()
    total_customer = df_transaksi["Kode Pel."].nunique()
    total_item = df["Nama Item"].nunique()
    avg_order_value = total_revenue / total_transaksi if total_transaksi > 0 else 0

    periode_awal = df_transaksi["Tanggal"].min().strftime("%d %b %Y")
    periode_akhir = df_transaksi["Tanggal"].max().strftime("%d %b %Y")

    # =========================
    # Ringkasan Bisnis
    # =========================
    section_title(
        "Ringkasan Bisnis",
        "Indikator utama dari data transaksi yang digunakan dalam aplikasi BI."
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        metric_card("Total Transaksi", format_number(total_transaksi), "Jumlah transaksi unik")
    with col2:
        metric_card("Total Revenue", format_rupiah(total_revenue), "Akumulasi total penjualan")
    with col3:
        metric_card("Total Customer", format_number(total_customer), "Jumlah pelanggan unik")
    with col4:
        metric_card("Avg. Order Value", format_rupiah(avg_order_value), "Rata-rata nilai per transaksi")

    insight_box(
        f"Periode data yang dianalisis adalah <b>{periode_awal}</b> sampai <b>{periode_akhir}</b>, "
        f"dengan <b>{format_number(total_item)}</b> item unik tercatat dalam transaksi.",
        "info"
    )

    st.divider()

    # =========================
    # Top 5 Customer
    # =========================
    section_title(
        "Top 5 Customer Berdasarkan Revenue",
        "Pelanggan dengan kontribusi pendapatan terbesar pada periode data."
    )

    top_customer_df = (
        df_transaksi.groupby("Nama Pelanggan", as_index=False)["Total Akhir"]
        .sum()
        .sort_values("Total Akhir", ascending=False)
        .head(5)
    )

    top_customer_df["Nama Singkat"] = top_customer_df["Nama Pelanggan"].apply(shorten_text)

    chart_top_customer = (
        alt.Chart(top_customer_df)
        .mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6)
        .encode(
            x=alt.X("Nama Singkat:N", sort="-y", title=None, axis=alt.Axis(labelAngle=0)),
            y=alt.Y("Total Akhir:Q", title="Revenue", axis=alt.Axis(format=",.0f")),
            tooltip=[
                alt.Tooltip("Nama Pelanggan:N", title="Customer"),
                alt.Tooltip("Total Akhir:Q", title="Revenue", format=",.0f")
            ]
        )
        .properties(height=360)
    )

    st.altair_chart(chart_top_customer, width="stretch")

    top1 = top_customer_df.iloc[0]["Nama Pelanggan"]
    value1 = top_customer_df.iloc[0]["Total Akhir"]
    top5_total = top_customer_df["Total Akhir"].sum()
    kontribusi_top5 = (top5_total / total_revenue) * 100 if total_revenue > 0 else 0

    col_a, col_b = st.columns(2)

    with col_a:
        insight_box(
            f"Customer dengan kontribusi revenue tertinggi adalah <b>{top1}</b> "
            f"dengan total revenue <b>{format_rupiah(value1)}</b>.",
            "success"
        )

    with col_b:
        insight_box(
            f"Top 5 customer menyumbang <b>{kontribusi_top5:.2f}%</b> dari total revenue. "
            f"Ini menunjukkan tingkat konsentrasi pendapatan bisnis.",
            "warning"
        )

    st.divider()

    # =========================
    # Tren Revenue Bulanan
    # =========================
    section_title(
        "Tren Revenue Bulanan",
        "Pergerakan revenue setiap bulan untuk melihat pola kenaikan dan penurunan penjualan."
    )

    revenue_bulanan_df = (
        df_transaksi
        .groupby(df_transaksi["Tanggal"].dt.to_period("M"))["Total Akhir"]
        .sum()
        .reset_index()
    )
    revenue_bulanan_df["Tanggal"] = revenue_bulanan_df["Tanggal"].astype(str)

    chart_revenue = (
        alt.Chart(revenue_bulanan_df)
        .mark_line(point=True)
        .encode(
            x=alt.X("Tanggal:N", title="Periode", axis=alt.Axis(labelAngle=0)),
            y=alt.Y("Total Akhir:Q", title="Revenue", axis=alt.Axis(format=",.0f")),
            tooltip=[
                alt.Tooltip("Tanggal:N", title="Periode"),
                alt.Tooltip("Total Akhir:Q", title="Revenue", format=",.0f")
            ]
        )
        .properties(height=360)
    )

    st.altair_chart(chart_revenue, width="stretch")

    bulan_tertinggi = revenue_bulanan_df.loc[revenue_bulanan_df["Total Akhir"].idxmax(), "Tanggal"]
    revenue_tertinggi = revenue_bulanan_df["Total Akhir"].max()

    insight_box(
        f"Revenue tertinggi terjadi pada periode <b>{bulan_tertinggi}</b> "
        f"dengan total <b>{format_rupiah(revenue_tertinggi)}</b>.",
        "info"
    )

    st.divider()

    # =========================
    # Preview Dataset
    # =========================
    section_title(
        "Preview Dataset",
        "Data transaksi digunakan untuk analisis revenue dan RFM, sedangkan data item digunakan untuk association rules."
    )

    with st.expander("Lihat Preview Data Transaksi"):
        st.dataframe(df_transaksi_display.head(10), width="stretch")

    with st.expander("Lihat Preview Data Item"):
        st.dataframe(df_item_display.head(10), width="stretch")

    st.divider()

    # =========================
    # Export Data
    # =========================
    section_title(
        "Export Data",
        "Download data transaksi dalam format Excel untuk keperluan pelaporan atau analisis lanjutan."
    )

    import io
    output = io.BytesIO()
    with __import__("pandas").ExcelWriter(output, engine="xlsxwriter") as writer:
        df_transaksi_display.to_excel(writer, index=False, sheet_name="Data Transaksi")
        df_item_display.to_excel(writer, index=False, sheet_name="Data Item")
    output.seek(0)

    st.download_button(
        label="⬇️ Download Excel Data Transaksi",
        data=output,
        file_name="data_transaksi.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        width="stretch"
    )
