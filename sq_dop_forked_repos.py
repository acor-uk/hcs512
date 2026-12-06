import os
import pandas as pd
import requests
from dotenv import load_dotenv

load_dotenv("../.env")
SQ_KEY = os.getenv("SQ_KEY")

url = 'https://api.sonarcloud.io/dop-translation/dop-repositories'

headers = {
    'Accept': 'application/json',
    'Authorization': 'Bearer ' + SQ_KEY
}

params = {
    'organizationId': 'AaEIJhRSTbi2tNkwratl'
}

response = requests.get(url, headers=headers, params=params)

print(response.status_code)
#print(response.json())
dataframe = pd.DataFrame(columns=["gh_repo_id", "name", "gh_slug", "archived", "privacy"])
repositories = response.json().get("repositories", [])
repos = []

for repo in repositories:
    if(repo["private"] == False):
        dataframe.loc[len(dataframe)] = [repo["id"], repo["name"],repo["slug"],repo["archived"],repo["private"]]

print(dataframe.to_string())
dataframe.to_csv("forked_repos.csv", index=False)