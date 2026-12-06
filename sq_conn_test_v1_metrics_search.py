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

METRICS_SEARCH_ENDPOINT = "metrics/search"

HEADERS = {
    "Accept": "application/json",
    "Authorization": "Bearer " + SQ_KEY
}

project_params= {
    "component": "acor-uk_AC_MSc_CS",
    "ps":200
}


metric_response = requests.get(
    V1_URL + METRICS_SEARCH_ENDPOINT,
    headers=HEADERS,
    params=project_params
)

# print(metric_response.status_code)
# print(metric_response.json())

metrics = metric_response.json().get("metrics", [])
for metric in metrics:
    print(f"{metric['key']}")



