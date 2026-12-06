"""
Based upon:
https://sonarcloud.io/api/rules/search?facets=languages%2CimpactSoftwareQualities%2Cstatuses%2Ctags%2Cactive_impactSeverities&organization=acor-uk&ps=1&s=name&activation=true&impactSoftwareQualities=MAINTAINABILITY&languages=py&qprofile=AaEIJhyFTbi2tNkwravd&statuses=READY

"""

import os
import time
import requests
import constants as c
import math
import psycopg as pg
import pandas as pd
from dotenv import load_dotenv


load_dotenv('../.env')
SQ_KEY = os.getenv('SQ_KEY')
PG_USER = os.getenv("PYSCOPG_USER")
PG_PASS = os.getenv("PYSCOPG_PASS")
DB = "hcs_512"

with pg.connect(f"dbname={DB} user={PG_USER} password={PG_PASS}") as conn:

    with conn.cursor() as cur:
        cur.execute(
            "SELECT sq_project_key FROM projects WHERE status = 'scanned' "
        )

        project_keys = cur.fetchall()



#For API Request Authentication

HEADERS = {
    "Accept": "application/json",
    "Authorization": "Bearer " + SQ_KEY
}

page = 1
pages = 1
page_size = 500

project_params= {
    "component": "521xueweihan_HelloGitHub",
    "q":".py",
    "ps":page_size,
    "p":page
}

for (project_key,) in project_keys:
    page = 1
    project_params['component'] = project_key
    #input(f"{project_key} Press Any Key Continue")

    components_dataframe = pd.DataFrame(columns=[
        "sq_project_key", "component_key", "component_name", "component_path"
    ])

    while page <= pages:
        project_params["p"] = page
        component_response = requests.get(
            c.V1_URL + c.COMPONENT_TREE_ENDPOINT,
            headers=HEADERS,
            params=project_params
        )

        if page == 1:
            total = component_response.json().get("paging").get("total")
            pages = math.ceil(total / page_size)
            print(total, page_size, pages)

        components = component_response.json().get("components", [])
        #print(components)
        for component in components:
            #print(f"key: {component["key"]}, name: {component["name"]}, path: {component["path"]}")
            components_dataframe.loc[len(components_dataframe)] ={ 
                "component_key": component["key"],
                "component_name": component["name"],
                "component_path": component["path"]
        }
        page += 1
        time.sleep(1)

    components_dataframe["sq_project_key"] = project_key
    target_output_filename = f"data/components/{project_key}_components_pyonly.csv"
    file_exists = os.path.isfile(target_output_filename)
    components_dataframe.to_csv(target_output_filename, mode='w', index=False, header=True)
    component_dataframe_sql = "COPY projects_components (sq_project_key, component_key, component_name, component_path) FROM STDIN WITH (FORMAT CSV, HEADER)" #using standard input like this is a new one for me
    
    with pg.connect(f"dbname={DB} user={PG_USER} password={PG_PASS}") as conn:
        with (
            
            conn.cursor() as cur,
            open(target_output_filename, "r", encoding="utf-8") as f,
            cur.copy(component_dataframe_sql) as copy
        ):
            copy.write(f.read())

        conn.commit()

    time.sleep(10)