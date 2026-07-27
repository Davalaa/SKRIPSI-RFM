import pandas as pd

def calculate_rfm(df_transaksi):
    snapshot_date = df_transaksi["Tanggal"].max() + pd.Timedelta(days=1)

    df_rfm = (
        df_transaksi.groupby(["Kode Pel.", "Nama Pelanggan"])
        .agg(
            Recency=("Tanggal", lambda x: (snapshot_date - x.max()).days),
            Frequency=("No Transaksi", "nunique"),
            Monetary=("Total Akhir", "sum")
        )
        .reset_index()
    )

    df_rfm["R_Score"] = pd.qcut(
        df_rfm["Recency"].rank(method="first"),
        5,
        labels=[5, 4, 3, 2, 1]
    ).astype(int)

    df_rfm["F_Score"] = pd.qcut(
        df_rfm["Frequency"].rank(method="first"),
        5,
        labels=[1, 2, 3, 4, 5]
    ).astype(int)

    df_rfm["M_Score"] = pd.qcut(
        df_rfm["Monetary"].rank(method="first"),
        5,
        labels=[1, 2, 3, 4, 5]
    ).astype(int)

    df_rfm["RFM_Score"] = (
        df_rfm["R_Score"].astype(str)
        + df_rfm["F_Score"].astype(str)
        + df_rfm["M_Score"].astype(str)
    )

    df_rfm["RFM_Total"] = (
        df_rfm["R_Score"]
        + df_rfm["F_Score"]
        + df_rfm["M_Score"]
    )

    df_rfm["RFM_Segment"] = df_rfm["RFM_Total"].apply(segment_customer)

    return df_rfm


def segment_customer(score):
    if score >= 13:
        return "High Value Customer"
    elif score >= 9:
        return "Potential Customer"
    elif score >= 6:
        return "Regular Customer"
    else:
        return "Low Value Customer"


def score_range_table(df, value_col, score_col, label):
    result = (
        df.groupby(score_col)[value_col]
        .agg(Minimum="min", Maksimum="max", Jumlah_Customer="count")
        .reset_index()
        .sort_values(score_col)
    )
    result.insert(0, "Variabel", label)
    return result