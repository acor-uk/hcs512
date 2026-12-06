import os
import requests
from dotenv import load_dotenv

load_dotenv('../.env')
SQ_KEY = os.getenv('SQ_KEY')

#For API Request Authentication
HEADERS = {
    'Accept': 'application/json',
    'Authorization': 'Bearer ' + SQ_KEY
}

# V1 URL required
V1_URL = 'https://sonarcloud.io/api/'

# V2 URL might also be required
V2_URL = 'https://api.sonarcloud.io/'

SEARCH_ISSUES_ENDPOINT = 'issues/search' #V2
PROJECTS_ENDPOINT = 'projects/projects' #V2
DOP_REPOS_ENDPOINT = 'dop-translation/dop-repositories'#V2
SHOW_SOURCES_ENDPOINT = 'sources/show' #V1
PROVISION_PROJECTS_ENDPOINT = 'alm_integration/provision_projects' #V1

def list_repos(url = V2_URL + DOP_REPOS_ENDPOINT, headers = HEADERS):
    repos_params = {
        'organizationId': 'AaEIJhRSTbi2tNkwratl'
    }
    repos_list = []
    repos_response = requests.get(url, headers=headers, params=repos_params)
    repos_json = repos_response.json()
    repos = repos_json.get('repositories')
    print(repos)
    count = 0
    for repo in repos:
        if repo.get('private'):
            continue
        if repo.get('importedInCurrentOrg'):
            continue
        count+= 1
        repo_id = repo.get('id')
        repo_name = repo.get('name')
        repo_slug = repo.get('slug')
        repos_list.append({
            'id':repo_id, 
            'name':repo_name, 
            'slug':repo_slug
        })
        print(f'Project {count} - Name: {repo_name}, ID: {repo_id}, slug: {repo_slug}')
    return repos_list

#the repo details comes from dop repositories request

def provision_project(repo):
    repo_id = repo['id']
    repo_slug = repo['slug']

    install_key = f'{repo_slug}|{repo_id}'
    print(install_key)
    params = {
        'addAsFavourite':'true',
        'organization': 'acor-uk',
        'installationKeys': install_key,
        'newCodeDefinitionType': 'previous_version',
        'newCodeDefinitionValue': 'previous_version'
    }

    try:
        confirm = input("Confirm Y/N: ")

        if(confirm.lower() == "y"):
            provision_response = requests.post(V1_URL + PROVISION_PROJECTS_ENDPOINT, headers=headers, params=params)
            provision_response.raise_for_status()
            return True


    
    except requests.exceptions.HTTPError as e:
        print(f"{e.response.status_code}: {e.response.text}")
        return False
    
    except requests.RequestException as e:
        print(e)
        return False



repos = list_repos()
#print(repos)

while True:
    try:
        selected_repository = int(input("Select Repo by Index or Enter 0 to Return: "))

        if (selected_repository >= 1 and selected_repository < len(repos)+1):
            print(f"Selected: {repos[selected_repository - 1]['id']}")
            success = provision_project(repos[selected_repository - 1])

            if(success):
                print("Repository Provision Complete")
            break
        else:
            print(f"Selection ({selected_repository}) Out of Range!")

    except ValueError:
        print("Selection not an integer")
        continue