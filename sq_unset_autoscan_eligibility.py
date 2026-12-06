import os
import pandas as pd
import requests
from dotenv import load_dotenv

load_dotenv('../.env') # env file located outside the root
SQ_KEY = os.getenv('SQ_KEY')

# V1 URL required
V1_URL = 'https://sonarcloud.io/api/'

# V2 URL might also be required
V2_URL = 'https://api.sonarcloud.io/'

AUTOSCAN_ELIGIBILITY_ENDPOINT = 'autoscan/eligibility'
AUTOSCAN_ACTIVATION_ENDPOINT = 'autoscan/activation'
PROJECTS_SEARCH_ENDPOINT = 'projects/projects'

#For API Request Authentication
HEADERS = {
    'Accept': 'application/json',
    'Authorization': 'Bearer ' + SQ_KEY
}

eligibility_params = {
    'projectKey': '',
    'autoEnable': 'false'
}

projects_params = {
    'organizationIds': '616bd196-efc5-4225-ba19-7ca88167e4e0',
    'pageSize':100
}

projects_response = requests.get(V2_URL + PROJECTS_SEARCH_ENDPOINT , headers=HEADERS, params=projects_params)


TARGET_REPOS_DATAFILE = "projects.csv"
dataframe = pd.read_csv(TARGET_REPOS_DATAFILE)


for i, row in dataframe.iterrows():
    print(i, row["sq_project_key"], row["status"])
    if(row['status'] == "scanned"):
        try:
            name = row['name']
            eligibility_params['projectKey'] = row['sq_project_key']
            
            eligibility_response = requests.get(V1_URL + AUTOSCAN_ELIGIBILITY_ENDPOINT,headers=HEADERS, params=eligibility_params)

            eligibility_response.raise_for_status()
            

        except requests.RequestException as e:
                print(eligibility_response.status_code, e)
                dataframe.at[i, "status"] = "failed"
                dataframe.at[i, "exclusion_reason"] = "api failure"
                continue
        
        #dataframe.at[i, "status"] = "queued"
        print(eligibility_response.status_code)
    

#dataframe.to_csv(TARGET_REPOS_DATAFILE, index=False)