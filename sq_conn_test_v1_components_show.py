import os
import requests
import pandas as pd
from bs4 import BeautifulSoup
from dotenv import load_dotenv

# Get the environment keys
load_dotenv("../.env")

# Get the SonarQube PAT for API
SQ_KEY = os.getenv("SQ_KEY")

# V1 URL required
V1_URL = "https://sonarcloud.io/api/"

# V2 URL might also be required
V2_URL = "https://api.sonarcloud.io/"

SEARCH_ISSUES_ENDPOINT = "issues/search"
PROJECTS_ENDPOINT = "projects/projects"
SHOW_SOURCES_ENDPOINT = "sources/show"
COMPONENT_SEARCH_ENDPOINT = "components/search"
COMPONENT_SHOW_ENDPOINT = "components/show"

HEADERS = {
    "Accept": "application/json",
    "Authorization": "Bearer " + SQ_KEY
}

component_show_params= {
    "component": ""
}

components_search_params= {
    "organization": "acor-uk",
    'ps':500
}
component_search_response = requests.get(
    V1_URL + COMPONENT_SEARCH_ENDPOINT,
    headers=HEADERS,
    params=components_search_params
)

components_temp = component_search_response.json().get("components", [])
components = {}

for component in components_temp:
    key = component['key']
    name = component['name']
    components[name] = key


TARGET_REPOS_DATAFILE = "projects.csv"
dataframe = pd.read_csv(TARGET_REPOS_DATAFILE)

for i, row in dataframe.iterrows():

    if(row['status'] == "scanned" or row["status"] == "queued" ):
        try:
            name = row['name']
            component_show_params['component'] = components[name]
            print(components[name])
            
            component_show_response = requests.get(
                V1_URL + COMPONENT_SHOW_ENDPOINT,
                headers=HEADERS,
                params=component_show_params
            )

            data = component_show_response.json()
            print(data)
            analysisDate = data.get("component",{}).get("analysisDate")
            if (analysisDate):
                    analysed = True
                    print(f"{name} - Scanned {analysisDate}")
            else:
                    analysed = False 

            component_show_response.raise_for_status()
            

        except requests.RequestException as e:
                print(component_show_response.status_code, e)
                continue

        if (analysed == True):
            print("Analysed!") 
            dataframe.at[i, "status"] = "scanned"
        
        print(component_show_response.status_code)

print(dataframe)
#dataframe.to_csv(TARGET_REPOS_DATAFILE, index=False)