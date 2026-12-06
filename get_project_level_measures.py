import os
import requests
import constants as c
import pandas as pd
from bs4 import BeautifulSoup
from dotenv import load_dotenv

# Get the environment keys
load_dotenv("../.env")

TARGET_REPOS_DATAFILE = "projects.csv"
TARGET_OUTPUT_FILE = "project_measures.csv"

projects_df = pd.read_csv(TARGET_REPOS_DATAFILE)
measures_df = pd.DataFrame(columns=[
    "ncloc","ncloc_language_distribution","bugs","vulnerabilities","code_smells","classes","cognitive_complexity","complexity","sqale_index","duplicated_blocks","duplicated_lines_density","maintainability_issues","reliability_issues","quality_profiles","false_positive_issues"
])

# Get the SonarQube PAT for API
SQ_KEY = os.getenv("SQ_KEY")


HEADERS = {
    "Accept": "application/json",
    "Authorization": "Bearer " + SQ_KEY
}

project_params= {
    "component": "",
    "metricKeys": "ncloc,ncloc_language_distribution,bugs,vulnerabilities,code_smells,classes,cognitive_complexity,complexity,sqale_index,duplicated_blocks,duplicated_lines_density,maintainability_issues,reliability_issues,quality_profiles,false_positive_issues"
}

for i, row in projects_df.iterrows():

    if(row["status"] == "scanned" and row["sq_project_key"] != None):
        project_params["component"] = row["sq_project_key"]
        component_response = requests.get(
            c.V1_URL + c.MEASURES_COMPONENT_ENDPOINT,
            headers=HEADERS,
            params=project_params
        )

        

        component = component_response.json().get("component", {})
        measures = component["measures"]

        name = component["name"]
        print(f"{name} - response status: {component_response.status_code}")

        for measure in measures:
            metric = measure["metric"]
            value = measure["value"]
            print(f"{metric} : {value}")

# sort the df for output and include project_key as identifier