import pandas as pd
import psycopg2



"""
    SELECT * FROM ir_property WHERE value_reference LIKE 'account.fiscal.position,%';

"""
df = pd.read_csv("./property.csv")  #  output of above query


conn = psycopg2.connect(
    database="plant_research",
    user="odoo",
    password="root",
    host="localhost",  # use ip of docker instance if postgres is in docker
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
    if NEW_ID and OLD_ID:
        for index, row in df.iterrows():
            value_reference = row["value_reference"]
            ID = row["id"]
            if not pd.isna(value_reference):
                _ , POSITION_ID = value_reference.split(',')
                if POSITION_ID == OLD_ID:
                    new_value_reference = 'account.fiscal.position,' + NEW_ID
                    cur.execute("UPDATE ir_property SET value_reference=%s WHERE id=%s", (new_value_reference,ID))

conn.commit()
conn.close()


