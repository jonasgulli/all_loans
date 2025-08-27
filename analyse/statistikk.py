import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import numpy as np



def vis_statistikk_for_bruker(df_full, bruker_id):
    df_user_orders = df_full[df_full["userId"] == bruker_id].copy()

    df_user_orders["eff_int"] = (
    df_user_orders["effektiv_avkastning"]
    .astype(str)
    .str.replace("%", "")
    .str.strip()
    .astype(float) * 100  # 👈 legg til dette
)


    # Sørg for at amount_y er numerisk
    df_user_orders["amount_y"] = df_user_orders["amount_y"].astype(float)

    # Beregn estimert rente
    df_user_orders["beregnet_rente"] = df_user_orders["amount_y"] * df_user_orders["eff_int"] / 100

    # Filtrer realiserte lån
    df_ended_only = df_user_orders[df_user_orders["loan_status"] == "ended"]

    # 📊 Beregninger
    antall_orders = len(df_user_orders)
    antall_lan = df_user_orders["loanId"].nunique()
    aktive_lan = len(df_user_orders[df_user_orders["loan_status"] == "active"])
    gjennomsnitt_avkastning = df_user_orders["eff_int"].mean()
    gjennomsnitt_ended_avkastning = df_ended_only["eff_int"].mean()
    sum_renter = df_user_orders["beregnet_rente"].sum()
    sum_amount = df_user_orders["amount_y"].sum()

    # 🖨️ Print statistikk
    print(f"\n📈 Statistikk for bruker {bruker_id}:\n")
    print(f"🧾 Antall ordre: {antall_orders}")
    print(f"🔁 Antall unike lån: {antall_lan}")
    print(f"🟢 Aktive lån: {aktive_lan}")
    print(f"📊 Gj.snitt effektiv avkastning: {gjennomsnitt_avkastning:.2f} %")
    print(f"📉 Realisert avkastning (ended): {gjennomsnitt_ended_avkastning:.2f} %")
    print(f"💰 Sum renter: {sum_renter:,.2f} kr")
    print(f"💵 Sum investert beløp: {sum_amount:,.2f} kr")



# 📊 Investeringsvolum per måned og effektiv avkastning
def vis_investering_og_avkastning(df_user_orders, bruker_id):
    df = df_user_orders.copy()

    df["payoutdate"] = pd.to_datetime(df["payoutdate"], errors="coerce")
    df = df.dropna(subset=["payoutdate"])
    df["måned"] = df["payoutdate"].dt.to_period("M").astype(str)

    df["eff_int"] = (
        df["effektiv_avkastning"]
        .astype(str)
        .str.replace("%", "", regex=False)
        .str.strip()
        .astype(float)
        * 100
    )

    volum_per_mnd = df.groupby("måned")["amount_y"].sum()
    avkastning_per_mnd = df.groupby("måned")["eff_int"].mean().fillna(0)
    avkastning_vis = avkastning_per_mnd * 0.9  # løfter ned linjen litt

    fig, ax1 = plt.subplots(figsize=(11, 6))

    # Profesjonell farge og stil
    bar_color = "#4A6FA5"       # Gråblå
    line_color = "#D4A017"      # Gulltonet oransje

    # Stolpediagram
    ax1.bar(volum_per_mnd.index, volum_per_mnd.values, color=bar_color)
    ax1.set_xlabel("Måned", fontsize=11)
    ax1.set_ylabel("Investeringsvolum (kr)", color=bar_color, fontsize=11)
    ax1.tick_params(axis="y", labelcolor=bar_color)
    ax1.tick_params(axis="x", rotation=45, labelsize=9)

    # Linjediagram
    ax2 = ax1.twinx()
    ax2.plot(
        avkastning_vis.index,
        avkastning_vis.values,
        color=line_color,
        marker="o",
        markersize=4,
        linewidth=2,
    )
    ax2.set_ylabel("Effektiv avkastning (%)", color=line_color, fontsize=11)
    ax2.tick_params(axis="y", labelcolor=line_color)

    # Y-akse intervaller for prosent
    start_pct = 7.5
    max_pct = max(avkastning_vis.max(), start_pct)
    upper_pct = (int((max_pct + 2.5) / 2.5)) * 2.5
    yticks = np.arange(start_pct, upper_pct + 0.1, 2.5)
    ax2.set_ylim(start_pct, upper_pct)
    ax2.set_yticks(yticks)
    ax2.yaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f"{x:.1f} %"))

    plt.title(
        f"Investeringsvolum & avkastning per måned – bruker {bruker_id}",
        fontsize=13,
        weight="bold"
    )
    fig.tight_layout()
    plt.show()
