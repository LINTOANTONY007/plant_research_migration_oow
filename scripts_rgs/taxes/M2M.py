import pandas as pd
import psycopg2

"""
select *
from ir_model_fields imf
where (imf.relation = 'account.tax' or imf.model = 'account.tax')
  and imf.ttype = 'many2many'
  and imf.store = true;

"""
df = pd.read_csv("./m2m.csv")  # output of above query

conn = psycopg2.connect(
    database="plant_research",
    user="odoo",
    password="root",
    host="localhost", # use ip of docker instance if postgres is in docker
    port="5432"
)

cur = conn.cursor()

account_tax_ids_dict = {
    '4':'132', # doubt
    '15':'137',
    '79':'125',
    '1':'130',
    '12':'135',
    '62':'141', # doubt
    '33':'145',
    '52':'149',
    '64':'143',
    '65':'144',
    '66':'151',
    '72':'147',
    '73':'148',
} # <-- given by Plant Research team

for OLD_ID, NEW_ID in account_tax_ids_dict.items():
    if NEW_ID and OLD_ID and OLD_ID != NEW_ID:
        for index, row in df.iterrows():
            model = row["model"]
            relation_table = row["relation_table"]
            column1 = row["column1"]
            column2 = row["column2"]
            if not pd.isna(relation_table) and not pd.isna(column1) and not pd.isna(column2):
                journal_col = column1 if model == 'account.tax' else column2
                other_col = column2 if model == 'account.tax' else column1
                try:
                    cur.execute("SAVEPOINT m2m_update_sp")
                    cur.execute(
                        f"UPDATE {relation_table} SET {journal_col} = %s "
                        f"WHERE {journal_col} = %s AND {other_col} NOT IN "
                        f"(SELECT {other_col} FROM {relation_table} WHERE {journal_col} = %s)",
                        (NEW_ID, OLD_ID, NEW_ID)
                    )
                    cur.execute("RELEASE SAVEPOINT m2m_update_sp")
                except Exception as e:
                    cur.execute("ROLLBACK TO SAVEPOINT m2m_update_sp")
                    print(f"Error updating {relation_table} ({journal_col}): {e}")
conn.commit()
conn.close()
