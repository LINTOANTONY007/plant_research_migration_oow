import pandas as pd
import psycopg2



"""
    SELECT * FROM ir_property WHERE value_reference LIKE 'account.tax,%';

"""
df = pd.read_csv("./property.csv")  #  output of above query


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
    if NEW_ID and OLD_ID:
        for index, row in df.iterrows():
            value_reference = row["value_reference"]
            ID = row["id"]
            if not pd.isna(value_reference):
                _ , POSITION_ID = value_reference.split(',')
                if POSITION_ID == OLD_ID:
                    new_value_reference = 'account.tax,' + NEW_ID
                    cur.execute(f"update ir_property set {value_reference}={new_value_reference} where id = {ID}")

conn.commit()
conn.close()


