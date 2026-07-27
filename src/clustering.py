from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
import pandas as pd
import joblib
import os

def evaluate_kmeans_clusters(df_rfm, min_k=2, max_k=10):
    df_eval = df_rfm.copy()

    features = df_eval[["Recency", "Frequency", "Monetary"]]

    scaler = StandardScaler()
    features_scaled = scaler.fit_transform(features)

    results = []

    max_possible_k = min(max_k, len(df_eval) - 1)

    for k in range(min_k, max_possible_k + 1):
        kmeans = KMeans(
            n_clusters=k,
            random_state=42,
            n_init=10
        )

        labels = kmeans.fit_predict(features_scaled)

        inertia = kmeans.inertia_
        silhouette = silhouette_score(features_scaled, labels)

        results.append({
            "Jumlah_Cluster": k,
            "Inertia": inertia,
            "Silhouette_Score": silhouette
        })

    evaluation_df = pd.DataFrame(results)

    return evaluation_df

def perform_kmeans_segmentation(df_rfm, n_clusters=4, save_model=True):
    # Validasi jumlah cluster
    if n_clusters != 4:
        raise ValueError(
            "Jumlah cluster harus 4 agar sesuai dengan segment bisnis: "
            "High Value, Potential, Regular, dan Low Value Customer."
        )

    df_cluster = df_rfm.copy()

    # Pilih fitur untuk clustering
    features = df_cluster[["Recency", "Frequency", "Monetary"]]

    # Standardisasi data
    scaler = StandardScaler()
    features_scaled = scaler.fit_transform(features)

    # KMeans clustering
    kmeans = KMeans(
        n_clusters=4,
        random_state=42,
        n_init=10
    )

    df_cluster["Cluster"] = kmeans.fit_predict(features_scaled)

    # Ringkasan cluster
    cluster_summary = (
        df_cluster.groupby("Cluster")
        .agg(
            Avg_Recency=("Recency", "mean"),
            Avg_Frequency=("Frequency", "mean"),
            Avg_Monetary=("Monetary", "mean"),
            Jumlah_Customer=("Kode Pel.", "count")
        )
        .reset_index()
    )

    # Ranking cluster:
    # Monetary tinggi = bagus
    # Frequency tinggi = bagus
    # Recency rendah = bagus
    cluster_summary["Rank_Score"] = (
        cluster_summary["Avg_Monetary"].rank(ascending=False)
        + cluster_summary["Avg_Frequency"].rank(ascending=False)
        + cluster_summary["Avg_Recency"].rank(ascending=True)
    )

    cluster_summary = cluster_summary.sort_values("Rank_Score").reset_index(drop=True)

    # Label segment berdasarkan ranking performa cluster
    labels = [
        "High Value Customer",
        "Potential Customer",
        "Regular Customer",
        "Low Value Customer"
    ]

    cluster_summary["Segment_KMeans"] = labels

    # Mapping cluster asli ke label segment
    mapping = dict(
        zip(cluster_summary["Cluster"], cluster_summary["Segment_KMeans"])
    )

    df_cluster["Segment_KMeans"] = df_cluster["Cluster"].map(mapping)

    # Simpan model
    if save_model:
        os.makedirs("model", exist_ok=True)
        joblib.dump(kmeans, "model/kmeans_model.pkl")
        joblib.dump(scaler, "model/kmeans_scaler.pkl")
        joblib.dump(mapping, "model/cluster_mapping.pkl")

    return df_cluster, cluster_summary