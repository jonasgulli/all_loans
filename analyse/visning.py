def sorter_lån_for_bruker(df_full, bruker_id):
    df_user = df_full[df_full["userId"] == bruker_id].copy()
    df_user["er_refinansiert"] = df_user["refinansieringsgruppe"] > 0
    df_user_sorted = df_user.sort_values(
        by=["er_refinansiert", "refinansieringsgruppe", "payoutdate"],
        ascending=[False, True, True],
        na_position="last"
    ).reset_index(drop=True)
    return df_user_sorted
