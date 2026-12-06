import os
import pandas as pd
from github import Github
from github import GithubException
from dotenv import load_dotenv

# Authentication is defined via github.Auth
from github import Auth

load_dotenv("../.env")

GIT_KEY = os.getenv("GIT_KEY")
# using an access token
auth = Auth.Token(GIT_KEY)

# Public Web Github
g = Github(auth=auth)

target_repo = input("Enter a repository to try e.g. myOrg/myrepo: \n")
try:
    repo_response = g.get_repo(target_repo)
    default = repo_response.default_branch
    branch = repo_response.get_branch(default)
    commit = branch.commit
    repo_commit_hash = commit.sha
    repo_commit_date = commit.commit.committer.date
    print(repo_commit_date)
    repo_id = repo_response.id
    repo_name = repo_response.name
    repo_slug = repo_response.full_name
    repo_created = repo_response.created_at
    repo_pushed = repo_response.pushed_at
    repo_archive_status = "archived" if repo_response.archived == True else "active"
    repo_privacy = "private" if repo_response.private == True else "public"
    
    repo_details = [[repo_id, repo_name,repo_slug,default, repo_commit_hash,repo_created,repo_commit_date,repo_archive_status,repo_privacy]]

    dataframe = pd.DataFrame(repo_details, columns=[
        "gh_repo_id",
        "name",
        "slug",
        "default_branch",
        "commit_hash",
        "created_at",
        "committed_at",
        "archived",
        "privacy"
    ])

    print(dataframe.to_string())

    # print(repo_request.raw_data)
except GithubException as e:
    print(f'status: {e.status} {e.data.get("message")}')

# To close connections after use
g.close()