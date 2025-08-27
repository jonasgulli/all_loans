import pandas as pd
from dotenv import load_dotenv

from beregninger.rente import del_og_beregn_rente
from datainnhenting.hent_data import hent_loans, hent_orders, hent_users, hent_transactions
from datainnhenting.koble_data import merge_loans_orders_users, merge_with_transactions
from datainnhenting.refinansiering import lag_refinansieringsgrupper

from analyse.visning import sorter_lån_for_bruker
from analyse.formatering import vis_bruker_lån_clean

from analyse.statistikk import vis_statistikk_for_bruker, vis_investering_og_avkastning
from beregninger.effektiv import legg_til_beregnet_rente_per_ordrenivå

# 1. Last inn miljøvariabler
load_dotenv()

# 2. Hent data og beregn renter
df_loans = hent_loans()
df_loans_calc = del_og_beregn_rente(df_loans)

df_orders = hent_orders()
df_orders = lag_refinansieringsgrupper(df_orders)

df_users = hent_users()

# 2.1 Hent transaksjoner
df_transactions = hent_transactions()

# 3. Slå sammen alt til df_full
df_full = merge_loans_orders_users(df_loans_calc, df_orders, df_users)

# 3.2 Slå inn transaksjoner (på ordernivå)
df_full = merge_with_transactions(df_full, df_transactions)

# 3.1 Legg til beregnet rente per ordrenivå
df_full = legg_til_beregnet_rente_per_ordrenivå(df_full)

# ————————————————————————————————————————————
# 4. Spør etter bruker-ID
try:
    user_filter = int(input("Tast inn bruker-ID du vil analysere: ").strip())
except ValueError:
    print("Ugyldig input — bruker-ID må være et tall. Avslutter.")
    exit()

# Sjekk om denne brukeren finnes i dataene
if df_full[df_full["userId"] == user_filter].empty:
    print(f"Ingen data funnet for bruker-ID {user_filter}. Avslutter.")
    exit()

# 5. Filtrer og sorter brukerdata
df_user_sorted = sorter_lån_for_bruker(df_full, user_filter)

# 🔧 Sørg for at alle lån vises i terminal
pd.set_option("display.max_rows", None)
pd.set_option("display.max_columns", None)
pd.set_option("display.width", None)

# 6. Vis formatert lån-oversikt for brukeren
vis_bruker_lån_clean(df_user_sorted)

# 7. Vis statistikk for brukeren
vis_statistikk_for_bruker(df_full, user_filter)

# 8. Vis graf: investeringsvolum vs avkastning per måned
vis_investering_og_avkastning(df_user_sorted, user_filter)
