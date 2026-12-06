import os
import requests
import constants as c
import psycopg
from dotenv import load_dotenv

load_dotenv("../.env")
SQ_KEY = os.getenv("SQ_KEY")

url = 'https://sonarcloud.io/api/issues/search'

PG_USER = os.getenv("PYSCOPG_USER")
PG_PASS = os.getenv("PYSCOPG_PASS")
DB = "hcs_512"

#DB Connect Pattern

with psycopg.connect(f"dbname={DB} user={PG_USER} password={PG_PASS}") as conn:

    with conn.cursor() as cur:
        cur.execute(
            "SELECT sq_project_key FROM projects WHERE status = 'scanned' "
        )

        project_keys = cur.fetchall()

my_headers = {
    'Accept': 'application/json',
    'Authorization': 'Bearer ' + SQ_KEY
}

my_params = {
    'organization': 'acor-uk',
    'languages':'py',
    'ps': 500,
    'p': 2
}

response = requests.get(url, headers=my_headers, params=my_params)

print(response.status_code)
#print(response.json())

issues = response.json().get('issues', [])

for issue in issues:
    print(f"{issue}\n")