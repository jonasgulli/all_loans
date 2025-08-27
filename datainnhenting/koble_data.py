import pandas as pd
import json

def merge_loans_orders_users(df_loans, df_orders, df_users):
    # 🧼 Gi tydelige kolonnenavn til bruk i hele datasettet
    df_orders = df_orders.rename(columns={"id": "order_id"})
    df_users = df_users.rename(columns={"id": "user_id"})

    # 🔗 Koble loans og orders (via loanId)
    df_loans_orders = pd.merge(
        df_loans,
        df_orders,
        left_on="id",         # loans.id
        right_on="loanId",    # orders.loanId
        how="inner"
    )

    # 🔗 Koble loans+orders med users (via userId)
    df_full = pd.merge(
        df_loans_orders,
        df_users,
        left_on="userId",     # orders.userId
        right_on="user_id",   # users.user_id
        how="left"
    )

    return df_full


def merge_with_transactions(df_full, df_transactions):
    """Slår sammen transaksjoner på ordre-nivå inn i `df_full`.

    Forutsetninger:
    - `df_transactions` har kolonnen `orders` som matcher `order_id` i `df_full`.
    - `df_full` har tidligere blitt opprettet av `merge_loans_orders_users`.

    Returnerer en DataFrame der transaksjoner er slått sammen (left join).
    """
    # Finn kolonne som representerer ordre-ID i transactions
    cols = list(df_transactions.columns)
    candidate = None
    for c in cols:
        low = c.lower()
        # Sjekk både engelsk og norsk ('order' og 'ordre') og varianter med 'id'
        if ("order" in low or "ordre" in low) and ("id" in low or "nr" in low):
            candidate = c
            break

    # Hvis ikke funnet, sjekk for kolonner som inneholder 'order' eller 'ordre'
    if candidate is None:
        for c in cols:
            low = c.lower()
            if "order" in low or "ordre" in low:
                candidate = c
                break

    # Fallback: bruk kolonne nr 17 (index 16) hvis brukeren oppgir at den finnes der
    if candidate is None:
        if len(cols) >= 17:
            candidate = cols[16]
            print(f"⚠️ Varsel: fant ingen tydelig ordre-kolonne, bruker kolonne 17 ('{candidate}') som fallback")
        else:
            raise ValueError(
                f"transactions-data mangler kolonne for ordre-id. Tilgjengelige kolonner: {cols}"
            )

    # Rename til standard `order_id`
    if candidate != "order_id":
        print(f"Bruker kolonne '{candidate}' fra transactions som order_id for join")
        df_transactions = df_transactions.rename(columns={candidate: "order_id"})

    # Hvis order_id-kolonnen er JSON/struktur (f.eks. 'orders' JSON), eksploder den til rader
    if "order_id" in df_transactions.columns:
        sample = df_transactions["order_id"].dropna()
        # Sjekk om innholdet ser ut som JSON/list/dict
        needs_explode = False
        if not sample.empty:
            first = sample.iloc[0]
            if isinstance(first, (list, dict)) or (isinstance(first, str) and (first.strip().startswith("[") or first.strip().startswith("{"))):
                needs_explode = True

        if needs_explode:
            exploded_rows = []
            for _, tx in df_transactions.iterrows():
                orders_field = tx.get("order_id")
                order_ids = []
                # Håndter None/NaN/tomme lister/arrayer/strenger
                if orders_field is None:
                    continue
                if isinstance(orders_field, (list, tuple)) and len(orders_field) == 0:
                    continue
                if isinstance(orders_field, str) and orders_field.strip() == "":
                    continue
                try:
                    parsed = None
                    if isinstance(orders_field, str):
                        parsed = json.loads(orders_field)
                    else:
                        parsed = orders_field

                    if isinstance(parsed, list):
                        for item in parsed:
                            if isinstance(item, dict):
                                for key in ("orderId", "id", "order_id", "order"):
                                    if key in item:
                                        order_ids.append(item[key])
                                        break
                            else:
                                order_ids.append(item)
                    elif isinstance(parsed, dict):
                        for key in ("orderId", "id", "order_id", "order"):
                            if key in parsed:
                                order_ids.append(parsed[key])
                                break
                    else:
                        order_ids.append(parsed)
                except Exception:
                    # Hvis parsing feiler, skip denne raden
                    continue

                # choose a timestamp field for ordering comments
                time_field = None
                for tf in ("sortTime", "timeCreated", "externalTime", "timeUpdated"):
                    if tf in tx.index:
                        time_field = tx.get(tf)
                        break

                if order_ids:
                    for oid in order_ids:
                        exploded_rows.append({
                            "order_id": oid,
                            "amount": tx.get("amount"),
                            "comment": tx.get("comment"),
                            "txn_time": time_field
                        })
            if exploded_rows:
                df_transactions = pd.DataFrame(exploded_rows)

    # Slå sammen (hold alle rader i df_full)
    # Aggregér transaksjoner per ordre: sum(amount) og siste kommentar basert på txn_time
    agg = None
    amount_df = None
    comment_df = None
    if "amount" in df_transactions.columns:
        # sørg for numeric
        df_transactions["amount"] = pd.to_numeric(df_transactions["amount"], errors="coerce")
        amount_df = df_transactions.groupby("order_id", as_index=False)["amount"].sum().rename(columns={"amount": "transactions_amount"})

    if "comment" in df_transactions.columns:
        # parse txn_time til datetime hvis mulig
        if "txn_time" in df_transactions.columns:
            df_transactions["txn_time_parsed"] = pd.to_datetime(df_transactions["txn_time"], errors="coerce")
            sort_cols = ["order_id", "txn_time_parsed"]
        else:
            sort_cols = ["order_id"]

        # ta siste kommentar per ordre (basert på txn_time hvis tilgjengelig)
        df_comments_sorted = df_transactions.sort_values(by=sort_cols)
        comment_df = df_comments_sorted.dropna(subset=["comment"]).groupby("order_id", as_index=False).last()[["order_id", "comment"]].rename(columns={"comment": "transactions_comment"})

    if amount_df is not None and comment_df is not None:
        agg = pd.merge(amount_df, comment_df, on="order_id", how="outer")
    elif amount_df is not None:
        agg = amount_df
    elif comment_df is not None:
        agg = comment_df

    # Hvis vi har aggregert data, merge agg inn; ellers merge hele df_transactions
    left_dtype = df_full["order_id"].dtype if "order_id" in df_full.columns else None
    right_dtype = agg["order_id"].dtype if agg is not None else df_transactions["order_id"].dtype

    def _do_merge(left, right, on_col, how="left"):
        # hjelpemetode for merge med suffixer
        return pd.merge(left, right, on=on_col, how=how, suffixes=("", "_txn"))

    if left_dtype is not None and left_dtype != right_dtype:
        print(f"⚠️ Forskjellig dtype for 'order_id' (left={left_dtype}, right={right_dtype}) — merge på str-kopi")
        df_full = df_full.copy()
        if agg is not None:
            agg = agg.copy()
            df_full["_order_id_merge"] = df_full["order_id"].astype(str)
            agg["_order_id_merge"] = agg["order_id"].astype(str)
            df_merged = _do_merge(df_full, agg, "_order_id_merge")
            df_merged = df_merged.drop(columns=[c for c in ("_order_id_merge",) if c in df_merged.columns])
        else:
            df_transactions = df_transactions.copy()
            df_full["_order_id_merge"] = df_full["order_id"].astype(str)
            df_transactions["_order_id_merge"] = df_transactions["order_id"].astype(str)
            df_merged = _do_merge(df_full, df_transactions, "_order_id_merge")
            df_merged = df_merged.drop(columns=[c for c in ("_order_id_merge",) if c in df_merged.columns])
    else:
        if agg is not None:
            df_merged = _do_merge(df_full, agg, "order_id")
        else:
            df_merged = _do_merge(df_full, df_transactions, "order_id")

    return df_merged
