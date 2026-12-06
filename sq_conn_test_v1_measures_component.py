import os
import requests
import constants as c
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

MEASURES_COMPONENT_ENDPOINT = "measures/component"

HEADERS = {
    "Accept": "application/json",
    "Authorization": "Bearer " + SQ_KEY
}

project_params= {
    "component": "521xueweihan_HelloGitHub:script/make_content/make_content.py",
    "metricKeys": "ncloc,ncloc_language_distribution,bugs,vulnerabilities,code_smells,classes,cognitive_complexity,complexity,sqale_index,duplicated_blocks,duplicated_lines_density,maintainability_issues,reliability_issues,quality_profiles,false_positive_issues"
}


component_response = requests.get(
    V1_URL + MEASURES_COMPONENT_ENDPOINT,
    headers=HEADERS,
    params=project_params
)

print(component_response.status_code)

component = component_response.json().get("component", {})
measures = component["measures"]

print(measures[0]["metric"],measures[0]["value"])

for measure in measures:
    # set to null if doesn't exist
    metric = measure["metric"]
    value = measure["value"]
    print(f"{metric} : ({type(value)}) {value}")
