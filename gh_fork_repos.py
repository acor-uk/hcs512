"""
2409808 Corkett, A. 2026

gh_fork_repos Creates a fork of any repo that is flagged as queued, use if autoscan will not work and manual start was not available.
"""

import os
import requests
import time
import pandas as pd
import constants as c
from github import Github
from github import GithubException
from dotenv import load_dotenv

# Authentication is defined via github.Auth
from github import Auth

load_dotenv("../.env")

SQ_KEY = os.getenv("SQ_KEY")
GIT_KEY = os.getenv("GIT_KEY")
# using an access token
auth = Auth.Token(GIT_KEY)

# Public Web Github
g = Github(auth=auth)

HEADERS = {
    "Accept": "application/json",
    "Authorization": "Bearer " + SQ_KEY
}

components_search_params= {
    
}

project_params= {
    "organization": "acor-uk",
}


TARGET_REPOS_DATAFILE = "projects.csv"
dataframe = pd.read_csv(TARGET_REPOS_DATAFILE)


for i, row in dataframe.iterrows():

    if(row['status'] == "queued"):     
        try:
            target_repo = g.get_repo(row["gh_slug"])
            print(target_repo.name)

            fork = target_repo.create_fork()

            dataframe.at[i, "status"] = "failed"
            dataframe.at[i, "exclusion_reason"] = "Scan failure, Fork Repo Attempted"
            
            default = fork.default_branch
            branch = fork.get_branch(default)
            commit = branch.commit
            repo_commit_hash = commit.sha
            repo_last_commit = commit.commit.committer.date
            repo_id = fork.id
            repo_name = fork.name
            repo_slug = fork.full_name
            repo_privacy = "private" if fork.private == True else "public"

            repo_created = target_repo.created_at #keep the original details
            repo_pushed = target_repo.pushed_at

            repo_archive_status = "archived" if fork.archived == True else "active"

            if repo_archive_status == "archived":
                repo_status = "excluded"
                repo_exclusion_reason = "Repository archived"
            else:
                repo_status = "identified"
                repo_exclusion_reason = ""

            dataframe.loc[len(dataframe)] = {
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

        except GithubException as e:
            print(f'status: {e.status} {e.data.get("message")}')
            continue

        time.sleep(30)   

print(dataframe.to_string())
dataframe.to_csv(TARGET_REPOS_DATAFILE, index=False)


g.close()