import pandas as pd

def lag_refinansieringsgrupper(df_orders):
    """
    Legger til kolonnen 'refinansieringsgruppe' i df_orders basert på
    koblinger i reinvestFrom / reinvestTo-kolonnene.
    """

    df_links = df_orders[["id", "reinvestTo", "reinvestFrom"]].copy()
    df_links.columns = ["order_id", "to", "from"]
    koblinger = {}

    for _, row in df_links.iterrows():
        oid = row["order_id"]
        fra = row["from"]
        til = row["to"]

        if pd.notna(fra):
            koblinger.setdefault(int(fra), set()).add(oid)
            koblinger.setdefault(oid, set()).add(int(fra))
        if pd.notna(til):
            koblinger.setdefault(int(til), set()).add(oid)
            koblinger.setdefault(oid, set()).add(int(til))

    def finn_kjede(start_id, koblinger, visited):
        kjede = set([start_id])
        stack = [start_id]
        while stack:
            cur = stack.pop()
            for neighbor in koblinger.get(cur, []):
                if neighbor not in visited:
                    visited.add(neighbor)
                    kjede.add(neighbor)
                    stack.append(neighbor)
        return kjede

    visited = set()
    groups = {}
    group_id = 1
    for oid in koblinger:
        if oid not in visited:
            kjede = finn_kjede(oid, koblinger, visited)
            for i in kjede:
                groups[i] = group_id
            group_id += 1

    df_orders["refinansieringsgruppe"] = df_orders["id"].map(groups).fillna(0).astype(int)
    return df_orders
