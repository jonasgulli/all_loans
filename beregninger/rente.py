import pandas as pd
from beregninger.active import beregn_rente_active
from beregninger.ended import beregn_rente
from beregninger.effektiv import beregn_effektiv_avkastning

def del_og_beregn_rente(df_loans):
    """
    📊 Tar inn df_loans og returnerer df_loans_calc med:
    - renteberegning for active og ended
    - loan_status
    - effektiv avkastning
    """
    
    # 🚪 1. Del opp i aktive og ferdige lån
    df_loans_ended = df_loans[df_loans["paidbackdate"].notna()].copy()
    df_loans_active = df_loans[df_loans["paidbackdate"].isna()].copy()

    # 💸 2. Beregn renter
    df_ended_rente = df_loans_ended.apply(beregn_rente, axis=1)
    df_active_rente = df_loans_active.apply(beregn_rente_active, axis=1)

    # 🧱 3. Slå sammen med grunnlagsdata
    df_loans_ended_calc = pd.concat(
        [df_loans_ended.reset_index(drop=True), df_ended_rente.reset_index(drop=True)],
        axis=1
    )
    df_loans_ended_calc["loan_status"] = "ended"

    df_loans_active_calc = pd.concat(
        [df_loans_active.reset_index(drop=True), df_active_rente.reset_index(drop=True)],
        axis=1
    )
    df_loans_active_calc["loan_status"] = "active"

    # 🔗 4. Slå sammen alt
    df_loans_calc = pd.concat([df_loans_ended_calc, df_loans_active_calc], ignore_index=True)

    # 📈 5. Legg til effektiv avkastning
    df_loans_calc["effektiv_avkastning"] = df_loans_calc.apply(beregn_effektiv_avkastning, axis=1)

    return df_loans_calc
