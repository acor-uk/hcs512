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
    'autoEnable': 'true'
}

projects_params = {
    'organizationIds': '616bd196-efc5-4225-ba19-7ca88167e4e0',
    'pageSize':500
}

projects_response = requests.get(V2_URL + PROJECTS_SEARCH_ENDPOINT , headers=HEADERS, params=projects_params)

projects = {}

for project in projects_response.json().get('projects', []):
    sq_project_key = project.get('key')
    sq_project_name = project.get('name')
    sq_project_vis = project.get('visibility')
    print(f"Project Key: {sq_project_key}, Name: {sq_project_name}, Visibility: {sq_project_vis}")
    projects[sq_project_name] = sq_project_key

TARGET_REPOS_DATAFILE = "projects.csv"
dataframe = pd.read_csv(TARGET_REPOS_DATAFILE)

#enable if column doesn't exist
#dataframe["sq_project_key"] = None

for i, row in dataframe.iterrows():
    
    if(row['status'] == "ingested" ):
        print(i, row["status"])
        try: 
            name = row['name']
            eligibility_params['projectKey'] = projects[name]
            dataframe.at[i, "sq_project_key"] = projects[name]
            
            eligibility_response = requests.get(V1_URL + AUTOSCAN_ELIGIBILITY_ENDPOINT,headers=HEADERS, params=eligibility_params)

            eligibility_response.raise_for_status()
            

        except requests.RequestException as e:
                print(eligibility_response.status_code, e)
                dataframe.at[i, "status"] = "failed"
                dataframe.at[i, "exclusion_reason"] = "api failure"
                continue
        
        dataframe.at[i, "status"] = "queued"
        print(eligibility_response.status_code)
    

dataframe.to_csv(TARGET_REPOS_DATAFILE, index=False)