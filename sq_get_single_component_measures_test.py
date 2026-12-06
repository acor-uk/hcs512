"""
Based upon:
https://sonarcloud.io/api/rules/search?facets=languages%2CimpactSoftwareQualities%2Cstatuses%2Ctags%2Cactive_impactSeverities&organization=acor-uk&ps=1&s=name&activation=true&impactSoftwareQualities=MAINTAINABILITY&languages=py&qprofile=AaEIJhyFTbi2tNkwravd&statuses=READY

"""

import os
import requests
import constants as c
import math
from dotenv import load_dotenv


load_dotenv('../.env')
SQ_KEY = os.getenv('SQ_KEY')


#For API Request Authentication

HEADERS = {
    "Accept": "application/json",
    "Authorization": "Bearer " + SQ_KEY
}

page = 1
pages = 1
page_size = 500

project_params= {
    "component": "acor-uk_django-rest-framework:rest_framework/authtoken/migrations/0002_auto_20160226_1747.py",
    "metricKeys": "ncloc,ncloc_language_distribution,bugs,vulnerabilities,code_smells,classes,cognitive_complexity,complexity,sqale_index,duplicated_blocks,duplicated_lines_density,maintainability_issues,reliability_issues,quality_profiles,false_positive_issues"
}



project_params["p"] = page
component_response = requests.get(
    c.V1_URL + c.MEASURES_COMPONENT_ENDPOINT,
    headers=HEADERS,
    params=project_params
)

print(component_response.json())
input("Press Key To Continue")