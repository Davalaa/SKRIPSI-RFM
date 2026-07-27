import pandas as pd


REQUIRED_COLUMNS = [
    "Tanggal",
    "No Transaksi",
    "Kode Pel.",
    "Nama Pelanggan",
    "Nama Item",
    "Jumlah",
    "Total Akhir"
]


def load_data(file):
    """
    Membaca data Excel dari path file default atau file upload Streamlit.
    Format Excel diasumsikan sama seperti Dataset Rekap.xlsx.
    """

    df = pd.read_excel(file, skiprows=3)

    # Rapikan nama kolom
    df.columns = df.columns.astype(str).str.strip()

    # Hapus baris kosong total
    df = df.dropna(how="all")

    # Validasi kolom wajib
    missing_columns = [col for col in REQUIRED_COLUMNS if col not in df.columns]

    if missing_columns:
        raise ValueError(
            f"Kolom wajib tidak ditemukan: {missing_columns}. "
            f"Pastikan format Excel sama seperti dataset asli."
        )

    # Konversi tanggal
    df["Tanggal"] = pd.to_datetime(df["Tanggal"], errors="coerce")

    # Hapus data tanpa tanggal atau nomor transaksi
    df = df.dropna(subset=["Tanggal", "No Transaksi"])

    return df


def create_transaction_data(df):
    """
    Membuat data transaksi unik berdasarkan No Transaksi.
    """

    df_transaksi = df.drop_duplicates(subset=["No Transaksi"]).copy()

    return df_transaksi