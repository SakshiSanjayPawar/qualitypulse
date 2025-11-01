import git
import shutil
import os
from pathlib import Path

def clonerepository(repository: str, branch: str, commitsha: str):
    clonepath = Path(f"tmp/qualitypulse_repos/{repository.replace('/', '_')}_{branch}_{commitsha}")
    clonepath.mkdir(parents=True, exist_ok=True)
    repourl = f"https://github.com/{repository}.git"
    try:
        repo = git.Repo.clone_from(repourl, str(clonepath), branch=branch)
        repo.git.checkout(commitsha)
        return str(clonepath)
    except Exception as e:
        print(f"Failed to clone repository: {e}")
        raise

def getchangedfiles(repopath: str, basecommit: str, headcommit: str):
    try:
        repo = git.Repo(repopath)
        diff = repo.git.diff(basecommit, headcommit, name_only=True)
        return diff.split() if diff else []
    except Exception as e:
        print(f"Failed to get changed files: {e}")
        return []

def cleanuprepository(repopath: str):
    try:
        if os.path.exists(repopath):
            shutil.rmtree(repopath)
    except Exception as e:
        print(f"Failed to cleanup repository: {e}")
