"""
Based upon:
https://sonarcloud.io/api/rules/search?facets=languages%2CimpactSoftwareQualities%2Cstatuses%2Ctags%2Cactive_impactSeverities&organization=acor-uk&ps=1&s=name&activation=true&impactSoftwareQualities=MAINTAINABILITY&languages=py&qprofile=AaEIJhyFTbi2tNkwravd&statuses=READY

"""

import os
import requests
import constants as c
import math
import psycopg as pg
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
    "component": "acor-uk_pytorch-image-models",
    "q":".py",
    "ps":page_size,
    "p":page
}

for project in project_keys:
    project_params['component'] = project
    print(project)
    input("Press Any Key Continue")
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
            print(component)
        
        page += 1
        input("Press Key To Continue")