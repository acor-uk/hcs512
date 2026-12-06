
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
#TARGET_REPOS_DATAFILE = "repos_by_measures.json"
TARGET_REPOS_DATAFILE = "forked_repos.csv"
OUTPUT_FILE = "projects.csv"
GIT_KEY = os.getenv("GIT_KEY")
# using an access token
auth = Auth.Token(GIT_KEY)

# Public Web Github
g = Github(auth=auth)

input_dataframe = pd.read_csv(TARGET_REPOS_DATAFILE)
output_dataframe = pd.read_csv(OUTPUT_FILE)

for i, row in input_dataframe.iterrows():
    name = row["name"]
    target_repo = row["gh_slug"]
    print(f"id: {id} repository: {target_repo}")


    try:
        repo_response = g.get_repo(target_repo)
        print(repo_response.archived)
        default = repo_response.default_branch
        branch = repo_response.get_branch(default)
        commit = branch.commit
        repo_commit_hash = commit.sha
        repo_last_commit = commit.commit.committer.date
        repo_id =  repo_response.id
        repo_name =  repo_response.name
        repo_slug = repo_response.full_name
        repo_created =  repo_response.created_at

        if repo_response.archived == True:
            repo_archive_status = "archived"  
        else: 
            repo_archive_status = "active"

        if repo_response.private == True:
            repo_privacy = "private"  
        else:
            repo_privacy = "public"
    
        if repo_archive_status == "archived":
            repo_status = "excluded"
            repo_exclusion_reason = "Repository archived"
        else:
            repo_status = "identified"
            repo_exclusion_reason= ""
    
        if repo_privacy == "private":
            repo_archive_status = "excluded"
            repo_exclusion_reason = "Repository is private"
    
        output_dataframe.loc[len(output_dataframe)] = {
            "exclusion_reason": repo_exclusion_reason,
            "archived": repo_archive_status,
            "privacy": repo_privacy,
            "status": repo_status,
            "created": repo_created,
            "name":repo_name,
            "gh_repo_id":repo_id,
            "gh_slug":repo_slug,
            "default_branch":default,
            "commit_hash":repo_commit_hash,
            "last_commit":repo_last_commit
        }
    # print(repo_request.raw_data)
    except GithubException as e:
        print(f'status: {e.status} {e.data.get("message")}')
        continue

    

# To close connections after use
g.close()

print(output_dataframe.to_string())

try:
    output_dataframe.to_csv(OUTPUT_FILE, index=False)
    print("Projects Output File Saved")
except Exception as e:
    print(f"Error saving rules list to CSV: {e}")