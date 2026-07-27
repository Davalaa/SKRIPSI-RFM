import pandas as pd
from mlxtend.frequent_patterns import apriori, association_rules


def prepare_basket_data(df):
    """
    Membentuk basket transaksi untuk Association Rules Mining.

    Setiap baris merepresentasikan satu transaksi.
    Setiap kolom merepresentasikan satu produk.
    Nilai 1 berarti produk dibeli dalam transaksi tersebut,
    nilai 0 berarti produk tidak dibeli.
    """

    basket = (
        df.groupby(["No Transaksi", "Nama Item"])["Jumlah"]
        .sum()
        .unstack()
        .fillna(0)
    )

    basket = (basket > 0).astype(int)

    return basket


def generate_association_rules(df, min_support=0.02, min_confidence=0.3):
    """
    Membentuk frequent itemsets dan association rules
    berdasarkan data transaksi.
    """

    basket = prepare_basket_data(df)

    frequent_itemsets = apriori(
        basket,
        min_support=min_support,
        use_colnames=True
    )

    if frequent_itemsets.empty:
        return pd.DataFrame(), frequent_itemsets

    rules = association_rules(
        frequent_itemsets,
        metric="confidence",
        min_threshold=min_confidence
    )

    if rules.empty:
        return rules, frequent_itemsets

    rules = rules.sort_values(
        by=["lift", "confidence", "support"],
        ascending=False
    )

    return rules, frequent_itemsets