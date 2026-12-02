import os
import requests
import constants as c
from dotenv import load_dotenv
import pandas as pd

load_dotenv("../.env")
SQ_KEY = os.getenv("SQ_KEY")
# V1 URL required
V1_URL = "https://sonarcloud.io/api/"
PROJECTS_BLK_DEL_ENDPOINT = "projects/bulk_delete" #V1

headers = {
    'Accept': 'application/json',
    'Authorization': 'Bearer ' + SQ_KEY
}

params = {
    'organization': 'acor-uk',
    'projects': ""
}


dataframe = pd.read_csv('projects.csv')

for i, row in dataframe.iterrows():
    if(row['status'] == "failure" and row["forked"] == "forked"):
        params['projects'] += f"{row["sq_project_key"]},"
        print(row["sq_project_key"])


params['projects'] = params['projects'].rstrip(',')
#print(params['projects'])
#pay attention to the use of data here as it is a POST not GET
response = requests.get(V1_URL + PROJECTS_BLK_DEL_ENDPOINT, headers=headers, data=params)

print(response.status_code)
print(response.text)