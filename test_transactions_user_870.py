from dotenv import load_dotenv
from datainnhenting.hent_data import hent_loans, hent_orders, hent_users, hent_transactions
from datainnhenting.koble_data import merge_loans_orders_users, merge_with_transactions
from beregninger.rente import del_og_beregn_rente

load_dotenv()

# hent og bygg df_full
loans = hent_loans()
loans_calc = del_og_beregn_rente(loans)
orders = hent_orders()
users = hent_users()
transactions = hent_transactions()

df_full = merge_loans_orders_users(loans_calc, orders, users)
df_full = merge_with_transactions(df_full, transactions)

# vis kun ordene for bruker 870
user_filter = 870
print(df_full[df_full['userId'] == user_filter][['order_id', 'transactions_amount', 'transactions_comment']].head(50))
