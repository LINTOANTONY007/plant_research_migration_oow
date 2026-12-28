import pandas as pd
import psycopg2

"""
select *
from ir_model_fields imf
where (imf.relation = 'account.fiscal.position' or imf.model = 'account.fiscal.position')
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

fiscal_position_ids_dict = {
    '1': '7',
    '2': '11',
    '3': '9',
    '4': '10',
    '5': '12',
}  # <-- given by Plant Research team

for OLD_ID, NEW_ID in fiscal_position_ids_dict.items():
    if NEW_ID and OLD_ID and OLD_ID != NEW_ID:
        for index, row in df.iterrows():
            model = row["model"]
            relation_table = row["relation_table"]
            column1 = row["column1"]
            column2 = row["column2"]
            if not pd.isna(relation_table) and not pd.isna(column1) and not pd.isna(column2):
                fiscal_position_col = column1 if model == 'account.fiscal.position' else column2
                other_col = column2 if model == 'account.fiscal.position' else column1
                try:
                    cur.execute("SAVEPOINT m2m_update_sp")
                    cur.execute(
                        f"UPDATE {relation_table} SET {fiscal_position_col} = %s "
                        f"WHERE {fiscal_position_col} = %s AND {other_col} NOT IN "
                        f"(SELECT {other_col} FROM {relation_table} WHERE {fiscal_position_col} = %s)",
                        (NEW_ID, OLD_ID, NEW_ID)
                    )
                    cur.execute("RELEASE SAVEPOINT m2m_update_sp")
                except Exception as e:
                    cur.execute("ROLLBACK TO SAVEPOINT m2m_update_sp")
                    print(f"Error updating {relation_table} ({fiscal_position_col}): {e}")
conn.commit()
conn.close()
