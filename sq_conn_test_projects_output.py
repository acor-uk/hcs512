import os
import requests
from dotenv import load_dotenv

load_dotenv("../.env")
SQ_KEY = os.getenv("SQ_KEY")

url = 'https://api.sonarcloud.io/projects/projects'

headers = {
    'Accept': 'application/json',
    'Authorization': 'Bearer ' + SQ_KEY
}

params = {
    'organizationIds': '616bd196-efc5-4225-ba19-7ca88167e4e0',
    'pageSize':100
}

response = requests.get(url, headers=headers, params=params)

projects = {}

for project in response.json().get('projects', []):
    sq_project_key = project.get('key')
    sq_project_name = project.get('name')
    sq_project_vis = project.get('visibility')
    print(f"Project Key: {sq_project_key}, Name: {sq_project_name}, Visibility: {sq_project_vis}")
    projects[sq_project_name] = sq_project_key