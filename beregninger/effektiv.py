import pandas as pd

def beregn_effektiv_avkastning(row):
    try:
        amount = row["amount"]
        rente = row["beregn_rente"]
        dager = row["total_rentedager"]

        if amount > 0 and dager > 0:
            return (rente / amount) * (365 / dager)
        else:
            return None

    except Exception as e:
        print(f"Feil i beregn_effektiv_avkastning: {e}")
        return None
    

# Renteberegning for brukerens lån
def legg_til_beregnet_rente_per_ordrenivå(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["andel_av_lånet"] = df["amount_y"] / df["amount_x"]
    df["beregn_rente_bruker"] = df["andel_av_lånet"] * df["beregn_rente"]
    return df
