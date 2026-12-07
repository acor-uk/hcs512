"""


"""

import os
import psycopg as pg
import pandas as pd
from dotenv import load_dotenv


load_dotenv('../.env')

PG_USER = os.getenv("PYSCOPG_USER")
PG_PASS = os.getenv("PYSCOPG_PASS")
DB = "hcs_512"


target_input_filename = "data/measures/missing_rows_copy.csv"


component_data_sql = "COPY component_measures (sq_project_key,component_key,ncloc,bugs,vulnerabilities,code_smells,classes,cognitive_complexity,complexity,sqale_index,duplicated_blocks,duplicated_lines_density,maintainability_issues,reliability_issues,false_positive_issues,id) FROM STDIN WITH (FORMAT CSV, HEADER)" #using standard input like this is a new one for me

with pg.connect(f"dbname={DB} user={PG_USER} password={PG_PASS}") as conn:
    with (
        
        conn.cursor() as cur,
        open(target_input_filename, "r", encoding="utf-8") as f,
        cur.copy(component_data_sql) as copy
    ):
        copy.write(f.read())

    conn.commit()