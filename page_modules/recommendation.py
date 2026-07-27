import streamlit as st
import altair as alt
from src.ui import page_header, metric_card, section_title, insight_box
from src.utils import format_number
from src.association import generate_association_rules


def show(df):

    page_header(
        "Rekomendasi Produk",
        "Rekomendasi produk menggunakan Association Rules Mining untuk menemukan pola produk yang sering dibeli secara bersamaan."
    )

    # =========================
    # Konsep Recommendation
    # =========================
    section_title(
        "Konsep Recommendation",
        "Association Rules Mining digunakan untuk menemukan hubungan antar produk berdasarkan pola transaksi pelanggan."
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(
            """
            <div class="section-card">
                <div class="section-title">Input</div>
                <div class="section-desc">Data transaksi item yang berisi produk-produk yang dibeli dalam setiap transaksi.</div>
                <span class="badge badge-blue">Transaction Items</span>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:
        st.markdown(
            """
            <div class="section-card">
                <div class="section-title">Process</div>
                <div class="section-desc">Algoritma Apriori mencari kombinasi produk yang sering muncul bersama.</div>
                <span class="badge badge-yellow">Apriori</span>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col3:
        st.markdown(
            """
            <div class="section-card">
                <div class="section-title">Output</div>
                <div class="section-desc">Sistem menghasilkan aturan rekomendasi produk berdasarkan nilai support, confidence, dan lift.</div>
                <span class="badge badge-green">Product Rules</span>
            </div>
            """,
            unsafe_allow_html=True
        )

    insight_box(
        "Contoh interpretasi: jika pelanggan membeli produk A, maka pelanggan berpotensi membeli produk B. "
        "Aturan ini dapat digunakan sebagai dasar rekomendasi produk, bundling, atau strategi cross-selling.",
        "info"
    )

    st.divider()

    # =========================
    # Parameter
    # =========================
    section_title(
        "Parameter Association Rules",
        "Atur nilai minimum support dan minimum confidence untuk menentukan seberapa ketat aturan asosiasi yang ingin ditampilkan."
    )

    col_param1, col_param2 = st.columns(2)

    with col_param1:
        min_support = st.slider(
            "Minimum Support", min_value=0.01, max_value=0.50, value=0.02, step=0.01,
            help="Support menunjukkan seberapa sering kombinasi produk muncul dalam seluruh transaksi."
        )

    with col_param2:
        min_confidence = st.slider(
            "Minimum Confidence", min_value=0.10, max_value=1.00, value=0.30, step=0.05,
            help="Confidence menunjukkan peluang produk rekomendasi muncul ketika produk awal dibeli."
        )

    rules, frequent_itemsets = generate_association_rules(df, min_support=min_support, min_confidence=min_confidence)

    total_transactions = df["No Transaksi"].nunique()
    total_products = df["Nama Item"].nunique()

    col_metric1, col_metric2, col_metric3 = st.columns(3)

    with col_metric1:
        metric_card("Total Transaksi", format_number(total_transactions), "Sumber pembentukan basket")
    with col_metric2:
        metric_card("Produk Unik", format_number(total_products), "Jumlah item dalam dataset")
    with col_metric3:
        metric_card("Aturan Ditemukan", format_number(len(rules)) if not rules.empty else "0", "Berdasarkan parameter aktif")

    st.divider()

    # =========================
    # Frequent Itemsets
    # =========================
    section_title(
        "Frequent Itemsets",
        "Kumpulan produk atau kombinasi produk yang sering muncul dalam transaksi."
    )

    if frequent_itemsets.empty:
        insight_box("Tidak ditemukan frequent itemsets dengan parameter saat ini. Coba turunkan nilai minimum support.", "warning")
    else:
        frequent_display = frequent_itemsets.copy()
        frequent_display["itemsets"] = frequent_display["itemsets"].apply(lambda x: ", ".join(list(x)))
        frequent_display["support"] = frequent_display["support"].round(4)

        top_itemsets = frequent_display.sort_values("support", ascending=False).head(5)

        for _, row in top_itemsets.iterrows():
            st.markdown(
                f"""
                <div class="section-card">
                    <div class="section-title">{row['itemsets']}</div>
                    <div class="section-desc">
                        Itemset ini muncul dalam transaksi dengan nilai support sebesar <b>{row['support']}</b>.
                    </div>
                    <span class="badge badge-blue">Support: {row['support']}</span>
                </div>
                """,
                unsafe_allow_html=True
            )

        with st.expander("Lihat Semua Frequent Itemsets"):
            st.dataframe(frequent_display, width="stretch")

        insight_box(
            f"Ditemukan <b>{len(frequent_itemsets)}</b> frequent itemsets dengan minimum support <b>{min_support:.2f}</b>.",
            "success"
        )

    st.divider()

    # =========================
    # Association Rules
    # =========================
    section_title(
        "Association Rules",
        "Aturan hubungan antar produk yang menjadi dasar rekomendasi produk."
    )

    if rules.empty:
        insight_box(
            "Tidak ditemukan association rules dengan parameter saat ini. Coba turunkan minimum support atau minimum confidence.",
            "warning"
        )
    else:
        def format_rule_item(x):
            if isinstance(x, str):
                return x
            return ", ".join(list(x))

        rules_display = rules[["antecedents", "consequents", "support", "confidence", "lift"]].copy()
        rules_display["antecedents"] = rules_display["antecedents"].apply(format_rule_item)
        rules_display["consequents"] = rules_display["consequents"].apply(format_rule_item)
        rules_display["support"] = rules_display["support"].round(4)
        rules_display["confidence"] = rules_display["confidence"].round(4)
        rules_display["lift"] = rules_display["lift"].round(4)

        best_rule = rules_display.iloc[0]
        avg_confidence = rules_display["confidence"].mean()
        max_lift = rules_display["lift"].max()

        col_rule1, col_rule2, col_rule3 = st.columns(3)
        with col_rule1:
            metric_card("Total Rules", format_number(len(rules_display)), "Jumlah aturan asosiasi")
        with col_rule2:
            metric_card("Rata-rata Confidence", f"{avg_confidence:.2f}", "Kekuatan peluang rekomendasi")
        with col_rule3:
            metric_card("Lift Tertinggi", f"{max_lift:.2f}", "Kekuatan asosiasi tertinggi")

        with st.expander("Lihat Tabel Association Rules"):
            st.dataframe(rules_display, width="stretch")

        st.divider()

        # =========================
        # Top 10 Rekomendasi
        # =========================
        section_title(
            "Top 10 Rekomendasi Produk",
            "Rekomendasi produk terbaik berdasarkan kombinasi nilai lift, confidence, dan support."
        )

        for _, row in rules_display.head(10).iterrows():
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

        st.divider()

        # =========================
        # Interpretasi Bisnis
        # =========================
        section_title(
            "Interpretasi Bisnis",
            "Ringkasan aturan terkuat yang dapat digunakan untuk strategi rekomendasi dan cross-selling."
        )

        insight_box(
            f"Aturan terkuat menunjukkan bahwa customer yang membeli <b>{best_rule['antecedents']}</b> "
            f"cenderung membeli <b>{best_rule['consequents']}</b>.",
            "success"
        )

        insight_box(
            "Nilai <b>lift di atas 1</b> menunjukkan bahwa hubungan antar produk lebih kuat dibandingkan "
            "pembelian acak. Semakin tinggi lift, semakin kuat asosiasi antar produk tersebut.",
            "info"
        )

        insight_box(
            "Hasil rekomendasi ini dapat digunakan untuk mendukung strategi bundling produk, promosi silang, "
            "penempatan produk, atau rekomendasi pembelian berikutnya.",
            "warning"
        )

        st.divider()

        # =========================
        # Export Association Rules
        # =========================
        section_title(
            "Export Association Rules",
            "Download tabel aturan asosiasi produk dalam format Excel."
        )

        import io
        output = io.BytesIO()
        with __import__("pandas").ExcelWriter(output, engine="xlsxwriter") as writer:
            rules_display.to_excel(writer, index=False, sheet_name="Association Rules")
        output.seek(0)

        st.download_button(
            label="⬇️ Download Excel Association Rules",
            data=output,
            file_name="association_rules_produk.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            width="stretch"
        )
