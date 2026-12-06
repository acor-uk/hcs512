
"""
"""

import os
import json # manually exported details from DB as JSON
import pandas as pd # sending back as CSV for now
from github import Github
from github import GithubException
from dotenv import load_dotenv

# Authentication is defined via github.Auth
from github import Auth

load_dotenv("../.env")
TARGET_REPOS_DATAFILE = "repos_by_measures.json"
OUTPUT_FILE = "projects.csv"
GIT_KEY = os.getenv("GIT_KEY")
# using an access token
auth = Auth.Token(GIT_KEY)

# Public Web Github
g = Github(auth=auth)


# Collect details for processing
repo_details = []

with open(TARGET_REPOS_DATAFILE, encoding="utf-8") as file:
    repos = json.load(file)

for repo in repos:
    id = repo.get("repository_id")
    owner = repo.get("owner")
    name = repo.get("name")
    target_repo = f"{owner}/{name}"
    print(f"id: {id} owner: {owner} repository name: {name}")


    try:
        repo_response = g.get_repo(target_repo)

    # print(repo_request.raw_data)
    except GithubException as e:
        print(f'status: {e.status} {e.data.get("message")}')
        continue

    default = repo_response.default_branch
    branch = repo_response.get_branch(default)
    commit = branch.commit
    repo_commit_hash = commit.sha
    repo_commit_date = commit.commit.committer.date
    repo_id = repo_response.id
    repo_name = repo_response.name
    repo_slug = repo_response.full_name
    repo_created = repo_response.created_at
    repo_pushed = repo_response.pushed_at
    
    repo_archive_status = "archived" if repo_response.archived == True else "active"

    if repo_archive_status == "archived":
        project_status = "excluded"
        project_exclusion_reason = "Repository archived"
    else:
        project_status = "identified"
        project_exclusion_reason = ""

    repo_privacy = "private" if repo_response.private == True else "public"

    if repo_privacy == "private":
        project_status = "excluded"
        project_exclusion_reason = "Repository is private"

    repo_details.append([id,repo_id, repo_name,repo_slug,default, repo_commit_hash,repo_created,repo_commit_date,repo_archive_status,repo_privacy, project_status, project_exclusion_reason])

# To close connections after use
g.close()

dataframe = pd.DataFrame(repo_details, columns=[
    "pqd_id",
    "gh_repo_id",
    "name",
    "slug",
    "default_branch",
    "commit_hash",
    "created",
    "last_commit",
    "archived",
    "privacy",
    "status",
    "exclusion_reason"
])

print(dataframe.to_string())

try:
    dataframe.to_csv(OUTPUT_FILE, index=False)
    print("Projects Output File Saved")
except Exception as e:
    print(f"Error saving rules list to CSV: {e}")