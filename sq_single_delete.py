import os
import requests
import constants as c
from dotenv import load_dotenv

load_dotenv("../.env")
SQ_KEY = os.getenv("SQ_KEY")

headers = {
    'Accept': 'application/json',
    'Authorization': 'Bearer ' + SQ_KEY,
    'Method':'POST'
}

params = {
    'organization': 'acor-uk',
    'projects': "AUTOMATIC1111/stable-diffusion-webui"
}


#pay attention to the use of data here as it is a POST not GET
response = requests.get(c.V1_URL + c.PROJECTS_DEL_ENDPOINT, headers=headers, data=params)

print(response.status_code)
print(response.text)