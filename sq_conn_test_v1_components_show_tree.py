import os
import requests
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

COMPONENT_SHOW_ENDPOINT = "components/tree"

HEADERS = {
    "Accept": "application/json",
    "Authorization": "Bearer " + SQ_KEY
}

project_params= {
    "component": "521xueweihan_HelloGitHub"
}


component_response = requests.get(
    V1_URL + COMPONENT_SHOW_ENDPOINT,
    headers=HEADERS,
    params=project_params
)

print(component_response.status_code)
# print(component_response.json())

components = component_response.json().get("components", [])
for component in components:
    print(f"{component['name']}{component}\n")