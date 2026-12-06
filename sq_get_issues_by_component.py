import os
import requests
import psycopg
import constants as c
from dotenv import load_dotenv

load_dotenv("../.env")
SQ_KEY = os.getenv("SQ_KEY")
PG_USER = os.getenv("PYSCOPG_USER")
PG_PASS = os.getenv("PYSCOPG_PASS")
DB = "hcs_512"

with psycopg.connect(f"dbname={DB} user={PG_USER} password={PG_PASS}") as conn:

    with conn.cursor() as cur:
        cur.execute(
            "SELECT sq_project_key FROM projects WHERE status = 'scanned' "
        )

        project_keys = cur.fetchall()


url = 'https://sonarcloud.io/api/issues/search'


my_headers = {
    'Accept': 'application/json',
    'Authorization': 'Bearer ' + SQ_KEY
}

issues_params = {
    'organization': 'acor-uk',
    'componentKeys':'',
    'ps': '5',
    'languages':'py',
    'impactSoftwareQualities':'MAINTAINABILITY'
}

for key in project_keys:
    if(key[0] != None):
        print(key[0])
        issues_params["componentKeys"] = key[0]
        
        response = requests.get(c.V1_URL + c.SEARCH_ISSUES_ENDPOINT, headers=my_headers, params=issues_params)

        print(response.status_code)
        #print(response.json())

        issues = response.json().get('issues', [])

        for issue in issues:
            print(f"{issue}\n")

    else:
        continue