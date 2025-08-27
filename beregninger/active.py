import pandas as pd
from datetime import datetime

def beregn_rente_active(row):
    try:
        # 1. Konverter datoer og normaliser trygt
        payout_ts = pd.to_datetime(row.get("payoutdate"), errors="coerce")
        payout = payout_ts.normalize() if pd.notnull(payout_ts) else None

        end_ts = pd.to_datetime(row.get("enddate"), errors="coerce")
        end = end_ts.normalize() if pd.notnull(end_ts) else None

        ext_date_raw = row.get("dateextension")
        ext_date_ts = pd.to_datetime(ext_date_raw, errors="coerce") if pd.notnull(ext_date_raw) else None
        ext_date = ext_date_ts.normalize() if pd.notnull(ext_date_ts) else None

        amount = row.get("amount", 0)
        interest = (row.get("interest", 0) / 100) if pd.notnull(row.get("interest")) else 0
        ext_interest = (row.get("extensioninterest", 0) / 100) if pd.notnull(row.get("extensioninterest")) else 0

        today = pd.to_datetime(datetime.today().date())

        # 2. Beregn renteslutt – ikke etter i dag, og ikke etter forlengelse
        if ext_date is not None:
            rente_slutt = min(ext_date, today)
        elif pd.notnull(end):
            rente_slutt = min(end, today)
        else:
            rente_slutt = today

        # 3. Beregn ordinære rentedager og rente
        rentedager = max(0, (rente_slutt - payout).days + 1) if (rente_slutt is not None and payout is not None) else 0
        rente_ordinær = (interest / 365) * rentedager * amount

        # 4. Forlengelsesrente – bare hvis ext_date er i fremtiden
        rente_forrengelse = 0
        ekstra_dager = 0
        if ext_date is not None and pd.notnull(end) and ext_interest > 0 and ext_date > end:
            ext_start = end
            ext_slutt = min(ext_date, today)
            if ext_slutt > ext_start:
                ekstra_dager = (ext_slutt - ext_start).days + 1
                grunnlag = amount + rente_ordinær
                rente_forrengelse = (ext_interest / 365) * ekstra_dager * grunnlag

        return pd.Series({
            "beregn_rente": rente_ordinær + rente_forrengelse,
            "total_rentedager": rentedager + ekstra_dager
        })

    except Exception as e:
        print(f"⚠️ Feil i rad {row.get('id', 'ukjent')}: {e}")
        return pd.Series({"beregn_rente": None, "total_rentedager": None})
