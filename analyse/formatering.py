import pandas as pd
from IPython.display import display

def vis_bruker_lån_clean(df_user_sorted):
    kolonner = [
        "loanId", "order_id", "userId", "borrower", "amount_y",
        "total_rentedager", "beregn_rente_bruker", "effektiv_avkastning",
        "loan_status", "refinansieringsgruppe"
    ]

    df_visning = df_user_sorted[kolonner].copy()

    # Formatering
    df_visning["loanId"] = df_visning["loanId"].astype("Int64")
    df_visning["amount_y"] = df_visning["amount_y"].apply(lambda x: f"{int(x):,}".replace(",", " "))
    df_visning["beregn_rente_bruker"] = df_visning["beregn_rente_bruker"].apply(lambda x: f"{int(round(x)):,}".replace(",", " "))
    df_visning["total_rentedager"] = df_visning["total_rentedager"].astype("Int64")
    df_visning["effektiv_avkastning"] = df_visning["effektiv_avkastning"].apply(lambda x: f"{x*100:.2f} %")

    print("\n📊 Sortert oversikt for bruker:\n")
    pd.set_option("display.width", None)
    pd.set_option("display.max_columns", None)

    # Vis som tabell i notebook hvis vi er i Jupyter
    try:
        display(df_visning)
    except NameError:
        print(df_visning.to_string(index=False))  # fallback for CLI

    return df_visning
