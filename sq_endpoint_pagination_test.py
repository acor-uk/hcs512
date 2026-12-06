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
    "component": "521xueweihan_HelloGitHub:script/make_content/make_content.py",
    "ps":page_size,
    "languages":"py",
    "p":page
}


while page <= pages:
    project_params["p"] = page
    component_response = requests.get(
        c.V1_URL + c.COMPONENT_SHOW_ENDPOINT,
        headers=HEADERS,
        params=project_params
    )

    if page == 1:
        total = component_response.json().get("paging").get("total")
        pages = math.ceil(total / page_size)
        print(total, page_size, pages)

    print(component_response.json())
    page += 1
    input("Press Key To Continue")