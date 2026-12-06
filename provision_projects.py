"""
2409808 Corkett, A. 2026

This script is a test file that uses the SonarCloud API to provision a project in SonarCloud from GitHub.

The DOP repository ID and name are used to create the installation key, which is then used in the request to provision the project.

DOP repositories can be retrieved from the SonarCloud API using the dop-translation/dop-repositories endpoint.

Environment vars are loaded from the .env file in the parent directory. The SQ_KEY is used for authentication.
"""
import os
import requests
from dotenv import load_dotenv
import pandas as pd

load_dotenv("../.env")
SQ_KEY = os.getenv("SQ_KEY")

TARGET_REPOS_DATAFILE = "projects.csv"

dataframe = pd.read_csv(TARGET_REPOS_DATAFILE)

# V1 URL required
V1_URL = "https://sonarcloud.io/api/"

# V2 URL might also be required
V2_URL = "https://api.sonarcloud.io/"        

PROVISION_REPOS_END_POINT = "alm_integration/provision_projects"

headers = {
    'Accept': 'application/json',
    'Authorization': 'Bearer ' + SQ_KEY
}

params = {
    'addAsFavourite':'true',
    'organization': 'acor-uk',
    'installationKeys': '',
    'newCodeDefinitionType': 'previous_version',
    'newCodeDefinitionValue': 'previous_version'
}

for i, row in dataframe.iterrows():
    print(i, row["gh_repo_id"], row["status"])

    if(row['status'] == "identified"):
        try:
            install_key = f'{row["gh_slug"]}|{row["gh_repo_id"]}'
            params['installationKeys'] = install_key
            print(install_key)
            response = requests.post(V1_URL + PROVISION_REPOS_END_POINT, headers=headers, params=params)
            
            response.raise_for_status()

            dataframe.at[i, "status"] = "ingested"

        except requests.RequestException as e:
            status_code = getattr(e.status_code)
            dataframe.at[i, "exclusion_reason"] = "api failure"
            continue

        
        print(response.status_code)

dataframe.to_csv(TARGET_REPOS_DATAFILE, index=False)
#print(response.json())