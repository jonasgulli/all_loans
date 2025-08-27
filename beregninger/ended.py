import pandas as pd
from dateutil.relativedelta import relativedelta

def beregn_rente(row):
    try:
        # Konverter enkeltverdier til Timestamp og normaliser hvis gyldig
        payout_ts = pd.to_datetime(row.get("payoutdate"), errors="coerce")
        payout = payout_ts.normalize() if pd.notnull(payout_ts) else None

        end_ts = pd.to_datetime(row.get("enddate"), errors="coerce")
        end = end_ts.normalize() if pd.notnull(end_ts) else None

        payback_ts = pd.to_datetime(row.get("paidbackdate"), dayfirst=True, errors="coerce")
        payback = payback_ts.normalize() if pd.notnull(payback_ts) else None

        ext_date_raw = row.get("dateextension")
        ext_date_ts = pd.to_datetime(ext_date_raw, errors="coerce") if pd.notnull(ext_date_raw) else None
        ext_date = ext_date_ts.normalize() if pd.notnull(ext_date_ts) else None

        amount = row.get("amount", 0)
        interest = (row.get("interest", 0) / 100) if pd.notnull(row.get("interest")) else 0
        ext_interest = (row.get("extensioninterest", 0) / 100) if pd.notnull(row.get("extensioninterest")) else 0
        ppp = int(row.get("ppp")) if pd.notnull(row.get("ppp")) and row.get("ppp") != '' else 0

        # 🔧 Riktig sluttidspunkt for renteberegning
        if pd.notnull(payback):
            rente_slutt = payback
        else:
            rente_slutt = end

        # 🎯 Rentebeløpet (inkl. PPP og evt. forlengelse)
        rentedager = max(0, (rente_slutt - payout).days + 1) if (rente_slutt is not None and payout is not None) else 0
        rente_ordinær = (interest / 365) * rentedager * amount

        rente_forrengelse = 0
        ekstra_dager = 0
        if ext_date is not None and end is not None and ext_interest > 0 and ext_date > end:
            ekstra_dager = (ext_date - end).days + 1
            grunnlag = amount + rente_ordinær
            rente_forrengelse = (ext_interest / 365) * ekstra_dager * grunnlag

        # ✅ Dager til faktisk tilbakebetaling (eller end hvis ikke betalt)
        if pd.notnull(payback) and payout is not None:
            rentedager_total = max(0, (payback - payout).days + 1)
        elif pd.notnull(end) and payout is not None:
            rentedager_total = max(0, (end - payout).days + 1)
        else:
            rentedager_total = 0

        return pd.Series({
            "beregn_rente": rente_ordinær + rente_forrengelse,
            "total_rentedager": rentedager_total + ekstra_dager
        })

    except Exception as e:
        print(f"⚠️ Feil i rad {row.get('id', 'ukjent')}: {e}")
        return pd.Series({"beregn_rente": None, "total_rentedager": None})
