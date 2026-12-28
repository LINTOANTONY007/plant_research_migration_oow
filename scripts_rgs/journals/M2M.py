import pandas as pd
import psycopg2

"""
select *
from ir_model_fields imf
where (imf.relation = 'account.journal' or imf.model = 'account.journal')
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

account_journal_ids_dict = {
    '1':'14',
    '2':'15',
    '3':'16',
    '4':'17',
    # '11':'-----',
    # '12':'-----',
    # '7':'-----',
    # '10':'-----',
    # '6':'6', # As given by requirement it is mapped to itself
    '9':'20',
    # '5':'------', # No mapping needed
    '8':'22',
} # <-- given by Plant Research team

for OLD_ID, NEW_ID in account_journal_ids_dict.items():
    if NEW_ID and OLD_ID and OLD_ID != NEW_ID:
        for index, row in df.iterrows():
            model = row["model"]
            relation_table = row["relation_table"]
            column1 = row["column1"]
            column2 = row["column2"]
            if not pd.isna(relation_table) and not pd.isna(column1) and not pd.isna(column2):
                journal_col = column1 if model == 'account.journal' else column2
                other_col = column2 if model == 'account.journal' else column1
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
