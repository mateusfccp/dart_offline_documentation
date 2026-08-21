"""
Repository management utilities for cloning and syncing documentation assets.
"""

import shutil
import subprocess
from pathlib import Path


def clone_or_update_repo(
    repo_dir: Path, repo_url: str = "https://github.com/dart-lang/site-www.git"
):
    """Clone or pull latest site-www repository."""
    if repo_dir.exists() and (repo_dir / ".git").exists():
        print(f"Updating existing repository at {repo_dir}...")
        try:
            subprocess.run(["git", "pull", "--ff-only"], cwd=repo_dir, check=True)
        except subprocess.CalledProcessError:
            print("Git pull failed, continuing with cached version.")
    else:
        print(f"Cloning {repo_url} into {repo_dir}...")
        repo_dir.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            ["git", "clone", "--depth", "1", repo_url, str(repo_dir)], check=True
        )


def sync_includes(repo_dir: Path, script_dir: Path):
    """Sync _includes directory to local cache directory to avoid permissions issues with hidden folders."""
    cache_includes = repo_dir / "src/_includes"
    local_includes = script_dir / ".cache" / "src_includes"
    if cache_includes.exists():
        try:
            shutil.copytree(cache_includes, local_includes, dirs_exist_ok=True)
        except (shutil.Error, OSError):
            pass


def sync_assets(repo_dir: Path, script_dir: Path):
    """Sync web assets directory to local cache directory to avoid permissions issues with hidden folders."""
    cache_assets = repo_dir / "site/web/assets"
    local_assets = script_dir / ".cache" / "src_assets"
    if cache_assets.exists():
        try:
            shutil.copytree(cache_assets, local_assets, dirs_exist_ok=True)
        except (shutil.Error, OSError):
            pass
