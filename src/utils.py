import pandas as pd

def format_rupiah(value):
    return f"Rp {value:,.0f}".replace(",", ".")

def format_number(value):
    return f"{value:,.0f}".replace(",", ".")

def format_display_dataframe(df_input):
    df_display = df_input.copy()

    money_cols = ["Harga", "Total Item", "Subtotal", "Pajak", "Total Akhir", "Monetary"]

    for col in money_cols:
        if col in df_display.columns:
            df_display[col] = df_display[col].apply(format_rupiah)

    if "Tanggal" in df_display.columns:
        df_display["Tanggal"] = pd.to_datetime(df_display["Tanggal"]).dt.strftime("%d-%m-%Y")

    return df_display