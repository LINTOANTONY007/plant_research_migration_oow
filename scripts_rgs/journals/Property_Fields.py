import pandas as pd
import psycopg2



"""
    SELECT * FROM ir_property WHERE value_reference LIKE 'account.journal,%';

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
    if NEW_ID and OLD_ID:
        for index, row in df.iterrows():
            value_reference = row["value_reference"]
            ID = row["id"]
            if not pd.isna(value_reference):
                _ , JOURNAL_ID = value_reference.split(',')
                if JOURNAL_ID == OLD_ID:
                    new_value_reference = 'account.journal,' + NEW_ID
                    cur.execute(f"update ir_property set {value_reference}={new_value_reference} where id = {ID}")

conn.commit()
conn.close()


