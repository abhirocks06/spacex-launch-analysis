import sqlite3
import pandas as pd

# Table formatting
pd.set_option("display.max_columns", None)
pd.set_option("display.width", None)

conn = sqlite3.connect("launches.db")


df = pd.read_sql_query ( """
   
    
    SELECT MIN(date), MAX(date) 
    FROM launches

    """, conn

)
print(df)
